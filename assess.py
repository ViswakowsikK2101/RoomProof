"""Paired, dry-source V2 measurements. No pilot files are overwritten."""
import argparse
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from scipy.signal import fftconvolve
from experiment import BASE,MODES,SEEDS,build,criterion
from roomproof import device,root
from roomproof.audio.preprocessing import read,corpus
from roomproof.evaluation.metrics import (decay_time,edr_mae,gaps,leakage,pitch_corr,rir_nmse,si_snr,
                                          stoi,swap_consistency)
from roomproof.evaluation.verify import accessibility,embedding,error,transcribe
from roomproof.models.room_renderer import render,impulse


def conditions(i):
    # Balanced direction within each single-factor contrast.
    a,b = [(.35,.5),(1.4,.5)] if i%2==0 else [(.85,.25),(.85,.65)]
    return torch.tensor([b,a] if (i//2)%2 else [a,b],device=device)


def paired_ci(diffs):
    x=np.asarray(diffs)
    means=np.random.default_rng(910).choice(x,(5000,len(x))).mean(1)
    return [float(x.mean()),*np.quantile(means,[.025,.975]).tolist()]


def select(folder):
    results={}
    # The revision trains only the selected architecture.
    for mode in [m for m in MODES if (folder/f'{m}-{SEEDS[0]}').exists()]:
        rows=[]
        for seed in SEEDS:
            history=json.loads((folder/f'{mode}-{seed}/history.json').read_text())
            rows.append(min([r for r in history if 'mae' in r],key=criterion))
        results[mode]={key:np.mean([r[key] for r in rows],axis=0).tolist()
                       for key in ('mae','baseline','mix_mae','mix_baseline','spread','score') if key in rows[0]}
        results[mode]['seed']=SEEDS[int(np.argsort([criterion(r) for r in rows])[1])]
    (folder/'comparison.json').write_text(json.dumps(results,indent=2))
    eligible=[m for m,r in results.items() if r['mae']<r['baseline'] and r['mix_mae']<r['mix_baseline']]
    if not eligible:
        raise ValueError('No candidate beats both constant baselines')
    mode=min(eligible,key=lambda m:criterion(results[m]))
    seed=results[mode]['seed']
    path=folder/f'{mode}-{seed}/best.pt'
    net=build(mode)
    net.load_state_dict(torch.load(path,map_location=device,weights_only=True)['net'])
    return net.eval(),path


def pairs(count,smoke):
    # Reconstruct the original sampling exclusion even on a clean checkout.
    from trials import pairs as pilot
    used={p.stem for pair in pilot() for p,t in pair}
    items=[(p,t) for p,t in corpus() if p.stem not in used and 24000<=sf.info(p).frames<=64000]
    random.Random(804).shuffle(items)
    # Reserve completely separate rehearsal and final utterances.
    items=items[:230] if smoke else items[230:]
    for _ in range(count):
        a=items.pop()
        b=next(v for v in items if v[0].parent.parent!=a[0].parent.parent)
        items.remove(b)
        yield a,b


def fresh_pairs(count=100):
    """Second final test: utterances that no earlier stage has used."""
    from trials import pairs as pilot
    used={p.stem for stage in (pilot(),pairs(100,True),pairs(100,False)) for pair in stage for p,t in pair}
    # Slightly longer clips than the first test, because too few short ones remain.
    items=[(p,t) for p,t in corpus() if p.stem not in used and 24000<=sf.info(p).frames<=70000]
    random.Random(805).shuffle(items)
    for _ in range(count):
        a=items.pop()
        b=next(v for v in items if v[0].parent.parent!=a[0].parent.parent)
        items.remove(b)
        yield a,b


def real_rirs():
    base=root/'datasets/RIRS_NOISES/real_rirs_isotropic_noises'
    listing=base/'rir_list'
    if listing.exists():
        files=[base/Path(line.split()[-1]).name for line in listing.read_text().splitlines()
               if line.strip() and not line.startswith('#')]
        return sorted(set(p for p in files if p.is_file()))
    return sorted(p for p in base.rglob('*.wav') if 'rir' in p.name.lower())


def response(path):
    h,sr=sf.read(path,always_2d=True)
    if sr!=16000:
        raise ValueError(path)
    h=h[:,0]
    h=h[np.argmax(abs(h)):]
    return h/max(np.linalg.norm(h),1e-8)


def measured_decay(path):
    return decay_time(response(path))


def swap_summary(trials):
    """Mean and paired-bootstrap interval of swap consistency for each intervention."""
    result={}
    rows=[json.loads(p.read_text())['metrics'] for p in sorted(trials.glob('*.json'))]
    for mode in ('control','content','speaker','prosody','room'):
        chosen=[r for pair in rows for r in pair if r['mode']==mode]
        result[mode]={}
        for key in ('swap_consistency','target_moved'):
            values=[float(r[key]) for r in chosen if r[key] is not None]
            result[mode][key]=dict(zip(('mean','low','high'),paired_ci(values)),n=len(values)) if values else None
        result[mode]['sides']={f:float(np.mean(v)) if (v:=[r['factor_sides'][f] for r in chosen
                               if r['factor_sides'][f] is not None]) else None for f in chosen[0]['factor_sides']}
    return result


def measured(x,path):
    h=response(path)
    y=fftconvolve(x.cpu().numpy(),h)[:len(x)]
    return torch.as_tensor(y.copy(),device=device,dtype=x.dtype),decay_time(h)


def closeness(net,y,caption,texts,clean,speakers,rooms,voice):
    """Score one output against source and donor for every factor. Higher is closer."""
    room=net(y[None])[0]
    scale=torch.tensor([1.6,.65],device=device)
    return dict(content=[-error(t,caption) for t in texts],
                speaker=[float(torch.cosine_similarity(voice,s,dim=0)) for s in speakers],
                prosody=[pitch_corr(y,x) for x in clean],
                room=[-float(((room-r)/scale).abs().sum()) for r in rooms])


def independence(trials):
    """Leakage between representations extracted from the same reverberant recording."""
    from report import sexes
    blocks={k:[] for k in ('content','speaker','prosody','room')}
    speakers,rooms=[],[]
    for path in sorted(trials.glob('*.json')):
        row=json.loads(path.read_text())
        speakers+=[name.split('-')[0] for name in row['pair']]
        rooms+=row['truth']
        with np.load(path.with_suffix('.npz')) as f:
            for k,name in enumerate(blocks):
                blocks[name]+=[f[f'{j}_{k}'] for j in range(2)]
    rooms=np.array(rooms)
    labels=dict(speaker=speakers,gender=[sexes()[s] for s in speakers],
                t60=np.digitize(rooms[:,0],[.6,1.1]),mix=np.digitize(rooms[:,1],[.375,.575]))
    # Identity needs several recordings per speaker to be held out.
    if np.unique(speakers,return_counts=True)[1].min()<5:
        del labels['speaker']
    rows=leakage(blocks,labels,speakers)
    return dict(rows=rows,gaps=gaps(rows,MISSING))


MISSING=dict(content='No repeated sentence labels in LibriSpeech',
             prosody='No prosody or style annotation in LibriSpeech')


@torch.inference_mode()
def evaluate(smoke,count,dev=False,shard=(0,1),second=False):
    from trials import vector,pitch
    from roomproof.models.facodec_wrapper import Codec
    from roomproof.inference.swap import swap,factors
    from roomproof.inference.controlled import matched_swap
    from report import summarize
    # dev runs the corrected pipeline on rehearsal utterances and development weights.
    net,weights=select(BASE/('smoke' if smoke or dev else 'revision-wide' if second else 'main'))
    baseline=select(BASE/'main')[0] if second else None
    rirs=[] if smoke else [p for p in real_rirs() if measured_decay(p) is not None]
    random.Random(28).shuffle(rirs)
    if dev:
        rirs=rirs[::-1]
    if not smoke and len(rirs)<50:
        raise ValueError("At least 50 measured responses required for final run")
    if second:
        rirs=rirs[100:]  # The first final test used the first 100.
    design=b'design-v2-2' if smoke else b'second-2' if second else b'controlled-37'
    digest=hashlib.sha256(weights.read_bytes()+str(bool(rirs)).encode()+design).hexdigest()[:12]
    out=(BASE/'dev' if dev else weights.parent)/digest
    trials=out/'trials'
    trials.mkdir(exist_ok=True,parents=True)
    print(out,flush=True)
    codec=Codec()
    for i,pair in enumerate(fresh_pairs(count) if second else pairs(count,smoke or dev)):
        if i%shard[1]!=shard[0]:
            continue
        dest=trials/f'{i:03}.json'
        names=[p.stem for p,t in pair]
        if dest.exists():
            if json.loads(dest.read_text())['pair']!=names:
                raise ValueError("Manifest changed")
            continue
        clean=[read(p) for p,t in pair]
        params=conditions(i)
        seed=(50000 if second else 40000)+i
        wet=[render(x[None],p[None],seed)[0] for x,p in zip(clean,params)]
        estimated=torch.cat([net(x[None]) for x in wet])
        # Controlled test separates dry speech factors from wet room references.
        codes=[codec.encode(x) for x in clean]
        speakers=[embedding(x) for x in clean]
        styles=[pitch(x) for x in clean]
        # The rehearsal mixed dry speech features with wet room features. Later stages use one recording.
        heard=codes if smoke else [codec.encode(x) for x in wet]
        features={f'{j}_{k}':v for j in range(2) for k,v in enumerate(vector(heard[j],estimated[j]))}
        np.savez(dest.with_suffix('.npz'),**features)
        rows=[]
        def score(name,y,ref=0):
            hyp=transcribe(y,True)
            row=dict(mode=name,caption=hyp,reference=pair[ref][1],**accessibility(pair[ref][1],hyp))
            rows.append(row)
            return row
        score('clean',clean[0])
        score('codec',codec.decode(codes[0]))
        score('direct',wet[0])
        # Compare energy after the source stops for identical codec paths.
        dry_probe=torch.nn.functional.pad(clean[0],(0,12800))
        wet_probe=render(dry_probe[None],params[:1],seed)[0]
        def tail_db(audio):
            tail=audio[-12000:].square().mean()
            voice=audio[:-12800].square().mean()
            return float(10*torch.log10((tail+1e-10)/(voice+1e-10)))
        decoded=codec.decode(codec.encode(wet_probe),swap='control')
        dry_decoded=codec.decode(codec.encode(dry_probe),swap='control')
        score('decoded_wet',decoded).update(tail_db=tail_db(decoded),
            excess_tail_db=tail_db(decoded)-tail_db(dry_decoded))
        if rirs and (not second or i<len(rirs)):  # No repeated rooms in the second test.
            path=rirs[i%len(rirs)]
            y,rt=measured(clean[0],path)
            h=response(path)
            measured_prediction=float(net(y[None])[0,0])
            score('measured',y).update(rir=path.name,rir_t20=rt,estimated_t60=measured_prediction,
                                       in_training_range=.2<=rt<=1.8,
                                       edr_mae=edr_mae(h,impulse(net(y[None]),seed)[0]),
                                       **(dict(baseline_t60_mae=abs(rt-float(baseline(y[None])[0,0]))) if second else {}),
                                       t60_mae=abs(rt-measured_prediction) if rt is not None else None)
        score('matched_codec',codec.decode(codes[0],swap='control'))
        if not smoke:
            # Same codec path as the speaker and content swaps, so their controls match.
            y=render(codec.decode(codes[0],swap='control')[None],estimated[:1],seed)[0]
            score('codec_control',y).update(cosine_a=float(torch.cosine_similarity(embedding(y),speakers[0],dim=0)))
        if second:
            # Same pairs with the true target room, then with the first model's estimates.
            score('known_room',render(clean[0][None],params[1:],seed)[0])
            old=torch.cat([baseline(x[None]) for x in wet])
            for j,name in enumerate(('baseline_control','baseline_room')):
                y=render(clean[0][None],old[[j]],seed)[0]
                truth=render(clean[0][None],params[[j]],seed)[0]
                score(name,y).update(cosine_a=float(torch.cosine_similarity(embedding(y),speakers[0],dim=0)),
                    t60_mae=float(abs(old[j,0]-params[j,0])),mix_mae=float(abs(old[j,1]-params[j,1])),
                    si_snr=si_snr(truth,y),stoi=stoi(truth,y))
        for mode in ('control',)+factors:
            j=int(mode=='room')
            if smoke:
                y=swap(codec,*codes,estimated,mode,seed)
            else:
                y=matched_swap(codec,clean,codes,estimated,mode,seed)
            row=score(mode,y,int(mode=='content'))
            voice=embedding(y)
            track=pitch(y)
            target=styles[int(mode=='prosody')]
            corr=float(torch.corrcoef(torch.stack([track,target]))[0,1])
            row.update(cosine_a=float(torch.cosine_similarity(voice,speakers[0],dim=0)),
                       cosine_b=float(torch.cosine_similarity(voice,speakers[1],dim=0)),
                       pitch_mae_hz=float(abs(track-target).mean()),
                       pitch_corr=corr if np.isfinite(corr) else None,
                       rendered_t20=decay_time(impulse(estimated[[j]],seed)[0]),
                       target_t60=float(params[j,0]),t60_mae=float(abs(estimated[j,0]-params[j,0])),
                       mix_mae=float(abs(estimated[j,1]-params[j,1])))
            if not smoke:
                near=closeness(net,y,row['caption'],[t for p,t in pair],clean,speakers,estimated,voice)
                row.update(closeness=near,**swap_consistency(near,mode))
                h,g=impulse(params[[j]],seed)[0],impulse(estimated[[j]],seed)[0]
                # The direct path dominates full-response NMSE, so report the tail separately.
                row.update(rir_nmse=rir_nmse(h,g),rir_tail_nmse=rir_nmse(h[1:],g[1:]),edr_mae=edr_mae(h,g))
                if mode in ('control','room'):
                    # Only these outputs stay aligned with a true-room reference.
                    truth=render(clean[0][None],params[[j]],seed)[0]
                    row.update(si_snr=si_snr(truth,y),stoi=stoi(truth,y))
            if i==0:
                sf.write(out/f'{mode}.wav',y.cpu().numpy(),16000,subtype='FLOAT')
        tmp=dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(pair=names,truth=params.tolist(),estimates=estimated.tolist(),
                                      metrics=rows),allow_nan=False))
        tmp.replace(dest)
        print(i+1,flush=True)
        if smoke and (i+1)%10==0:
            from check_progress import RUN,status
            if out.resolve()==RUN.resolve():
                status()
    if shard[1]>1:
        return  # Rerun without --shard to summarize the saved pairs.
    data=summarize(out)
    diffs={'t60':[],'mix':[]}
    for file in sorted(trials.glob('*.json')):
        scores={r['mode']:r for r in json.loads(file.read_text())['metrics']}
        diffs[['t60','mix'][int(file.stem)%2]].append(scores['room']['wer']-scores['control']['wer'])
    data['paired_wer_delta_95']={k:paired_ci(v) for k,v in diffs.items() if v}
    if not smoke:
        data['stage']='development' if dev else 'final-2' if second else 'final'
        data['swap']=swap_summary(trials)
        if data['pairs']==100:
            data['independence']=independence(trials)
    (out/'summary.json').write_text(json.dumps(data,indent=2))
    print(data['paired_wer_delta_95'])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    stage=cli.add_mutually_exclusive_group()
    stage.add_argument('--smoke',action='store_true')
    stage.add_argument('--dev',action='store_true')
    stage.add_argument('--second',action='store_true',help='Second final test of the revision')
    cli.add_argument('--count',type=int,choices=range(1,101),default=100)
    cli.add_argument('--shard',type=int,nargs=2,default=(0,1),metavar=('INDEX','TOTAL'))
    args=cli.parse_args()
    evaluate(args.smoke,args.count,args.dev,args.shard,args.second)
