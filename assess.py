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
from experiment import BASE,MODES,SEEDS,build
from roomproof import device,root
from roomproof.audio.preprocessing import read,corpus
from roomproof.evaluation.verify import accessibility,embedding,transcribe
from roomproof.models.room_renderer import render,impulse


def conditions(i):
    # Balanced direction within each single-factor contrast.
    a,b = [(.35,.5),(1.4,.5)] if i%2==0 else [(.85,.25),(.85,.65)]
    return torch.tensor([b,a] if (i//2)%2 else [a,b],device=device)


def decay_time(h):
    # Schroeder T20 from the impulse response, excluding the direct sample.
    h=h.detach().cpu().numpy() if torch.is_tensor(h) else h
    energy=np.cumsum(h[::-1].astype(float)**2)[::-1]
    if len(energy)<200 or energy[128]<=0:
        return None
    db=10*np.log10(np.maximum(energy/energy[128],1e-12))
    idx=np.flatnonzero((db<=-5)&(db>=-25))
    if len(idx)<50:
        return None
    slope=np.polyfit(idx/16000,db[idx],1)[0]
    return float(-60/slope) if slope<0 else None


def paired_ci(diffs):
    x=np.asarray(diffs)
    means=np.random.default_rng(910).choice(x,(5000,len(x))).mean(1)
    return [float(x.mean()),*np.quantile(means,[.025,.975]).tolist()]


def select(folder):
    results={}
    for mode in MODES:
        rows=[]
        for seed in SEEDS:
            history=json.loads((folder/f'{mode}-{seed}/history.json').read_text())
            rows.append(min([r for r in history if 'mae' in r],key=lambda r:r['mae']))
        results[mode]={key:np.mean([r[key] for r in rows],axis=0).tolist()
                       for key in ('mae','baseline','mix_mae','mix_baseline','spread')}
        results[mode]['seed']=SEEDS[int(np.argsort([r['mae'] for r in rows])[1])]
    (folder/'comparison.json').write_text(json.dumps(results,indent=2))
    eligible=[m for m,r in results.items() if r['mae']<r['baseline'] and r['mix_mae']<r['mix_baseline']]
    if not eligible:
        raise ValueError('No candidate beats both constant baselines')
    mode=min(eligible,key=lambda m:results[m]['mae'])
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


def real_rirs():
    base=root/'datasets/RIRS_NOISES/real_rirs_isotropic_noises'
    listing=base/'rir_list'
    if listing.exists():
        files=[base/Path(line.split()[-1]).name for line in listing.read_text().splitlines()
               if line.strip() and not line.startswith('#')]
        return sorted(set(p for p in files if p.is_file()))
    return sorted(p for p in base.rglob('*.wav') if 'rir' in p.name.lower())


def measured(x,path):
    h,sr=sf.read(path,always_2d=True)
    if sr!=16000:
        raise ValueError(path)
    h=h[:,0]
    h=h[np.argmax(abs(h)):]
    h=h/max(np.linalg.norm(h),1e-8)
    y=fftconvolve(x.cpu().numpy(),h)[:len(x)]
    return torch.as_tensor(y.copy(),device=device,dtype=x.dtype),decay_time(h)


@torch.inference_mode()
def evaluate(smoke,count):
    from trials import vector,pitch
    from roomproof.models.facodec_wrapper import Codec
    from roomproof.inference.swap import swap,factors
    from roomproof.inference.controlled import matched_swap
    from report import summarize
    net,weights=select(BASE/('smoke' if smoke else 'main'))
    rirs=[] if smoke else real_rirs()
    random.Random(28).shuffle(rirs)
    if not smoke and len(rirs)<50:
        raise ValueError("At least 50 measured responses required for final run")
    design=b'design-v2-2' if smoke else b'controlled-35'
    digest=hashlib.sha256(weights.read_bytes()+str(bool(rirs)).encode()+design).hexdigest()[:12]
    out=weights.parent/digest
    trials=out/'trials'
    trials.mkdir(exist_ok=True,parents=True)
    print(out,flush=True)
    codec=Codec()
    for i,pair in enumerate(pairs(count,smoke)):
        dest=trials/f'{i:03}.json'
        names=[p.stem for p,t in pair]
        if dest.exists():
            if json.loads(dest.read_text())['pair']!=names:
                raise ValueError("Manifest changed")
            continue
        clean=[read(p) for p,t in pair]
        params=conditions(i)
        seed=40000+i
        wet=[render(x[None],p[None],seed)[0] for x,p in zip(clean,params)]
        estimated=torch.cat([net(x[None]) for x in wet])
        # Controlled test separates dry speech factors from wet room references.
        codes=[codec.encode(x) for x in clean]
        speakers=[embedding(x) for x in clean]
        styles=[pitch(x) for x in clean]
        features={f'{j}_{k}':v for j in range(2) for k,v in enumerate(vector(codes[j],estimated[j]))}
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
        if rirs:
            path=rirs[i%len(rirs)]
            y,rt=measured(clean[0],path)
            measured_prediction=float(net(y[None])[0,0])
            score('measured',y).update(rir=path.name,rir_t20=rt,estimated_t60=measured_prediction,
                                       t60_mae=abs(rt-measured_prediction) if rt is not None else None)
        score('matched_codec',codec.decode(codes[0],swap='control'))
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
    data=summarize(out)
    diffs={'t60':[],'mix':[]}
    for file in sorted(trials.glob('*.json')):
        scores={r['mode']:r for r in json.loads(file.read_text())['metrics']}
        diffs[['t60','mix'][int(file.stem)%2]].append(scores['room']['wer']-scores['control']['wer'])
    data['paired_wer_delta_95']={k:paired_ci(v) for k,v in diffs.items() if v}
    (out/'summary.json').write_text(json.dumps(data,indent=2))
    print(data['paired_wer_delta_95'])


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--smoke',action='store_true')
    cli.add_argument('--count',type=int,choices=range(1,101),default=100)
    args=cli.parse_args()
    evaluate(args.smoke,args.count)
