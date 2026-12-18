import json
import random
import sys
import numpy as np
import soundfile as sf
import torch
from roomproof import root,device
from roomproof.audio.preprocessing import read,corpus,save
from roomproof.inference.swap import swap,factors
from roomproof.models.room_renderer import render,impulse
from roomproof.models.facodec_wrapper import Codec
from roomproof.training.trainer import load
from roomproof.evaluation.verify import embedding,transcribe,error


def pitch(x):
    import torchaudio
    f = torchaudio.functional.detect_pitch_frequency(x[None],16000,freq_low=65,freq_high=450)
    return torch.nn.functional.interpolate(f[:,None],size=64,mode="linear").flatten()


def pairs():
    items = [(p,t) for p,t in corpus() if 24000<=sf.info(p).frames<=70000]
    rng = random.Random(101)
    rng.shuffle(items)
    for i in range(100):
        a = items.pop()
        b = next(v for v in items if v[0].parent.parent != a[0].parent.parent)
        items.remove(b)
        yield a,b


def vector(f,p):
    def hist(ids):
        return torch.cat([torch.bincount(row.flatten(),minlength=1024)/row.numel() for row in ids])
    return [z.flatten().cpu().numpy() for z in (hist(f.ids[1:3]),f.speaker,hist(f.ids[:1]),p)]


@torch.inference_mode()
def run(limit=100):
    torch.manual_seed(101)
    codec = Codec()
    models = {k:load(k) for k in ('full','no_consistency','no_variance')}
    folder = root/'evaluation/trials'
    folder.mkdir(exist_ok=True)
    for i, pair in enumerate(pairs()):
        if i>=limit:
            break
        file = folder/f'{i:03}.json'
        if file.exists():
            continue
        clean = [read(p) for p,t in pair]
        truth = torch.tensor([[.25,.2],[1.5,.65]],device=device)
        if i%2:
            truth = truth.flip(0)
        wet = [render(x[None],room[None],300+i)[0] for x,room in zip(clean,truth)]
        def estimate(net):
            return torch.cat([net(x[None]) for x in wet])
        params = estimate(models["full"])
        z = [codec.encode(x) for x in wet]
        rows = []
        features = {}
        for j in range(2):
            for k,v in enumerate(vector(z[j],params[j])):
                features[f'{j}_{k}']=v
        np.savez(folder/f'{i:03}.npz',**features)
        for mode,net in models.items():
            p = estimate(net)
            h = impulse(truth,300+i)
            est = impulse(p)
            nmse = ((est-h)**2).sum(1)/h.square().sum(1)
            def decay(a):
                energy = a.flip(1).square().cumsum(1).flip(1)
                return 10*(energy/energy[:,:1]).clamp_min(1e-6).log10()
            rows.append(dict(mode=mode,t60_mae=float((p[:,0]-truth[:,0]).abs().mean()),
                             rir_nmse=float(nmse.mean()),decay_mae_db=float((decay(h)-decay(est)).abs().mean())))
        speakers = [embedding(x) for x in clean]
        styles = [pitch(x) for x in clean]
        for factor in ('control',)+factors:
            y = swap(codec,*z,params,factor)
            if i==0:
                save(factor,y)
            ref = pair[int(factor=='content')][1]
            transcript = transcribe(y,True)
            spk = embedding(y)
            f0 = pitch(y)
            predicted = models["full"](y[None])[0]
            rows.append(dict(mode=factor,reference=ref,caption=transcript,wer=error(ref,transcript),
                cosine_a=float(torch.cosine_similarity(spk,speakers[0],dim=0)),
                cosine_b=float(torch.cosine_similarity(spk,speakers[1],dim=0)),
                pitch_mae_hz=float((f0-styles[int(factor=='prosody')]).abs().mean()),
                estimated_t60=float(predicted[0]),target_t60=float(truth[int(factor=='room'),0])))
        tmp = file.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(pair=[a.stem for a,b in pair],metrics=rows),indent=2))
        tmp.replace(file)
        print(i+1,flush=True)


if __name__=='__main__':
    run(int(sys.argv[1]) if len(sys.argv)>1 else 100)
