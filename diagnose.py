"""Phase 3.5 paired comparisons, first 12 development pairs only."""
import json
import numpy as np
import torch
from roomproof import root,device
from roomproof.audio.preprocessing import read
from roomproof.inference.controlled import analyze,apply_room,fit_reference,speech_swap
from roomproof.models.room_renderer import render
from roomproof.models.facodec_wrapper import Codec
from roomproof.evaluation.verify import embedding,error,transcribe
from assess import pairs,paired_ci

base=root/'runs/v2/smoke/cnn-23/34a8f9156929/trials'
out=root/'runs/phase35'


def pitch_corr(x,donor):
    tracks=[]
    for wave in (x,donor):
        f=analyze(wave)[1]
        v=np.log(f[f>0])
        if len(v)<5 or np.std(v)<1e-6:
            return None
        tracks.append(np.interp(np.linspace(0,len(v)-1,64),np.arange(len(v)),v))
    return float(np.corrcoef(*tracks)[0,1])


@torch.inference_mode()
def run():
    out.mkdir(exist_ok=True)
    codec=None
    for i,pair in enumerate(pairs(12,True)):
        name=f'{i:03}.json'
        pilot=json.loads((base/name).read_text())
        assert pilot['pair']==[p.stem for p,t in pair]
        path=out/name
        if path.exists():
            assert json.loads(path.read_text())['pair']==pilot['pair']
            continue
        if codec is None:
            codec=Codec()
        x,z=[read(p) for p,t in pair]
        a,b=codec.encode(x),codec.encode(z)
        truth=torch.tensor(pilot['truth'],device=device)
        rooms=torch.tensor(pilot['estimates'],device=device)
        seed=40000+i
        source=embedding(x)
        rows={}
        def score(label,wave,donor=False,pitch=None):
            hyp=transcribe(wave,True)
            rows[label]=dict(wer=error(pair[int(donor)][1],hyp),
                cosine_a=float(torch.cosine_similarity(source,embedding(wave),dim=0)))
            if pitch is not None:
                rows[label]['pitch']=pitch_corr(wave,pitch)
        for mode in ('content','prosody'):
            donor=mode=='content'
            ref=x if donor else z
            old=codec.decode(a,b,mode)
            new=speech_swap(codec,x,z,mode,(a,b))
            score(mode+'_old_dry',old,donor,ref)
            score(mode+'_new_dry',new,donor,ref)
            score(mode+'_new',render(new[None],rooms[:1],seed)[0],donor,ref)
        score('residual_on',render(codec.decode(a)[None],rooms[:1],seed)[0])
        score('raw_matched',render(x[None],rooms[:1],seed)[0])
        score('room_matched',render(x[None],rooms[1:],seed)[0])
        score('room_tail',apply_room(x,rooms[1],seed))
        for row in pilot['metrics']:
            if row['mode'] in ('control','room','content','prosody'):
                rows[row['mode']+'_old']={k:row[k] for k in ('wer','cosine_a')}
        y=render(z[None],truth[1:],seed)[0]
        ref=fit_reference(z,y,seed)
        record=dict(pair=pilot['pair'],rows=rows,
                    reference_error=float(abs(ref[0]-truth[1,0])),
                    blind_error=float(abs(rooms[1,0]-truth[1,0])))
        temp=path.with_suffix('.tmp')
        temp.write_text(json.dumps(record,allow_nan=False))
        temp.replace(path)
        print(i+1,flush=True)
    summarize()


def summarize():
    data=[json.loads(p.read_text()) for p in sorted(out.glob('???.json'))]
    assert len(data)==12
    summary={'pairs':len(data)}
    for key in ('blind_error','reference_error'):
        summary[key]=float(np.mean([r[key] for r in data]))
    for label,metrics in data[0]['rows'].items():
        summary[label]={}
        for metric in metrics:
            values=[r['rows'][label][metric] for r in data if r['rows'][label][metric] is not None]
            summary[label][metric]=float(np.mean(values)) if values else None
    for label,prior in [('content_new','content_old'),('prosody_new','prosody_old'),
                        ('room_matched','room_old'),('room_tail','room_old')]:
        summary[label]['wer_delta_95']=paired_ci([r['rows'][label]['wer']-r['rows'][prior]['wer'] for r in data])
    (out/'summary.json').write_text(json.dumps(summary,indent=2))


@torch.inference_mode()
def compare_voice():
    from roomproof.inference.controlled import transfer_pitch
    codec=None
    rows=[]
    for i,pair in enumerate(pairs(12,True)):
        path=out/f'voice-{i:03}.json'
        if not path.exists():
            if codec is None:
                codec=Codec()
            pilot=json.loads((base/f'{i:03}.json').read_text())
            assert pilot['pair']==[p.stem for p,t in pair]
            x,z=[read(p) for p,t in pair]
            dry=transfer_pitch(codec.decode(codec.encode(z),codec.encode(x),'speaker'),x,True)
            room=torch.tensor(pilot['estimates'][:1],device=device)
            wet=render(dry[None],room,40000+i)[0]
            source=embedding(x)
            scores={}
            for k,y in [('dry',dry),('wet',wet)]:
                scores[k+'_wer']=error(pair[1][1],transcribe(y,True))
                scores[k+'_cosine']=float(torch.cosine_similarity(source,embedding(y),dim=0))
            tmp=path.with_suffix('.tmp')
            tmp.write_text(json.dumps(scores))
            tmp.replace(path)
            print(i+1,flush=True)
        rows.append(json.loads(path.read_text()))
    (out/'voice.json').write_text(json.dumps({k:float(np.mean([r[k] for r in rows])) for k in rows[0]},indent=2))


if __name__=='__main__':
    run()
    compare_voice()
