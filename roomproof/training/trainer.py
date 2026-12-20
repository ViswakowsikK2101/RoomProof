import json
import time
import random
import torch
import torch.nn.functional as F
from roomproof import root,device
from roomproof.audio.preprocessing import read
from roomproof.models.room_encoder import RoomEncoder
from roomproof.models.room_renderer import render


def crop(path,rng):
    x = read(path)
    i = rng.randint(0,max(0,len(x)-32000))
    return F.pad(x[i:i+32000],(0,max(0,32000-len(x))))


def spectral(x,y):
    loss = 0
    for n in (256,512,1024):
        win = torch.hann_window(n,device=x.device)
        def mag(z):
            return torch.stft(z,n,window=win,return_complex=True).abs().clamp_min(1e-5)
        a,b = mag(x),mag(y)
        loss = loss + (a-b).norm()/b.norm() + F.l1_loss(a.log(),b.log())
    return loss/3


def train(paths, steps=100, batch=4, mode="full", seconds=1800):
    start = time.monotonic()
    if len(paths)<2 or batch<2:
        raise ValueError("Need at least two training clips and batch >= 2")
    torch.manual_seed(42)
    net = RoomEncoder().to(device)
    opt = torch.optim.Adam(net.parameters(),lr=.0003)
    out = root/'checkpoints'/f'{mode}.pt'
    history = []
    if out.exists():
        state = torch.load(out,map_location=device,weights_only=True)
        net.load_state_dict(state["net"])
        opt.load_state_dict(state["opt"])
        history = state["history"]
    for i in range(len(history),steps):
        if time.monotonic()-start>=seconds:
            break
        rng = random.Random(42+i)
        torch.manual_seed(42+i)
        pairs = [rng.sample(paths,2) for _ in range(batch)]
        x,z = [torch.stack([crop(p,rng) for p in col]) for col in zip(*pairs)]
        room = torch.rand(batch,2,device=device)
        room[:,0] = .1+2.9*room[:,0]
        y = render(x,room,1000+i)
        p,q = net(torch.cat([y,render(z,room,1000+i)])).chunk(2)
        pred = render(x,p,1000+i)
        stft = spectral(pred,y)
        mel = F.l1_loss(torch.log1p(net.mel(pred)),torch.log1p(net.mel(y)))
        consistency = F.l1_loss(p,q)
        variance = F.relu(.15-p.std(0)).mean()
        loss = stft + mel
        if mode!="no_consistency":
            loss += .2*consistency
        if mode!="no_variance":
            loss += .1*variance
        if not torch.isfinite(loss):
            raise ArithmeticError("Nonfinite loss")
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),5.)
        opt.step()
        history.append(dict(step=i+1,loss=loss.item(),stft=stft.item(),mel=mel.item(),
                            consistency=consistency.item(),variance=variance.item()))
        if (i+1)%10==0 or i+1==steps or time.monotonic()-start>=seconds:
            tmp = out.with_suffix(".tmp")
            torch.save(dict(net=net.state_dict(),opt=opt.state_dict(),history=history),tmp)
            tmp.replace(out)
            (root/'experiments'/f'{mode}.json').write_text(json.dumps(history,indent=2))
            print(history[-1],flush=True)
    return net.eval()


def load(mode="full"):
    model = RoomEncoder().to(device)
    model.load_state_dict(torch.load(root/'checkpoints'/f'{mode}.pt',
                                    map_location=device,weights_only=True)['net'])
    return model.eval()


def reconstruction(x,y,p,seed):
    # Relative waveform error and late-energy mismatch, without room labels.
    pred = render(x,p,seed)
    scale = y.square().mean(1).clamp_min(1e-8)
    residual = ((pred-y).square().mean(1)/scale).mean()
    def energy(a):
        return F.avg_pool1d(a.square().unsqueeze(1),800,400).clamp_min(1e-8).log()
    return residual + .1*F.l1_loss(energy(pred),energy(y))
