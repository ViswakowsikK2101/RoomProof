"""V2 isolated data selection and controlled self-supervised experiments."""
import argparse
import hashlib
import json
import math
import random
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from roomproof import root,device
from roomproof.audio.preprocessing import corpus,read
from roomproof.training.trainer import reconstruction,crop,spectral
from roomproof.models.room_renderer import render
from roomproof.models.room_encoder import RoomEncoder,Temporal

SEEDS=(11,23,37)
MODES=('cnn','gru','gru_no_consistency','gru_no_variance')
BASE=root/'runs/v2'
BATCH=16
HORIZON=500  # Cosine learning-rate length. Resume with the same value.
VAL_BATCHES=64  # 384 clips


def check_splits(groups):
    seen=set()
    for paths in groups:
        speakers={Path(p).stem.split('-')[0] for p in paths}
        if not speakers or speakers & seen:
            raise ValueError("Empty split or speaker overlap")
        seen.update(speakers)


def manifest(smoke=False):
    folder=BASE/('smoke' if smoke else 'main')
    folder.mkdir(parents=True,exist_ok=True)
    file=folder/'data.json'
    if file.exists():
        data=json.loads(file.read_text())
        check_splits([data['train'],data['val'],[p for p,_ in corpus()]])
        return folder,data
    rng=random.Random(610)
    def take(split,hours):
        files=list(corpus(split))
        rng.shuffle(files)
        total=0
        paths=[]
        for p,_ in files:
            if not p.exists():
                continue
            seconds=sf.info(p).duration
            if seconds>=2:
                paths.append(p.relative_to(root).as_posix())
                total+=seconds
            if total>=hours*3600:
                return paths
        raise ValueError(f"Insufficient data for {split}")
    if smoke:
        paths=take('dev-clean-2',.5)
        holdout=sorted({Path(p).stem.split('-')[0] for p in paths})[:4]
        train,val=([p for p in paths if (Path(p).stem.split('-')[0] in holdout)==flag]
                   for flag in (False,True))
    else:
        train,val=take('train-clean-100',10),take('dev-clean',1)
    check_splits([train,val,[p for p,_ in corpus()]])
    data=dict(train=train,val=val)
    file.write_text(json.dumps(data,indent=1))
    return folder,data


def batch(paths,seed,n=6,mixed=False,span=1.6):
    rng=random.Random(seed)
    torch.manual_seed(seed)
    x,z=[torch.stack([crop(root/rng.choice(paths),rng) for _ in range(n)]) for _ in range(2)]
    # Leave 400 ms of silence to expose the decay after speech stops.
    # mixed leaves half the clips without it, since real recordings often stop mid-decay.
    for clips in (x,z):
        silent=torch.tensor([not mixed or rng.random()<.5 for _ in range(n)],device=device)
        clips[silent,-6400:]=0
    room=torch.rand(n,2).to(device)  # CPU draw keeps rooms identical across devices.
    room[:,0]=.2+span*room[:,0]
    room[:,1]=.15+.65*room[:,1]
    return x,z,room


def build(mode):
    return (RoomEncoder() if mode=='cnn' else Temporal()).to(device)


@torch.no_grad()
def held_out(paths,batches=VAL_BATCHES,mixed=False):
    """Fixed reverberant validation clips, rendered once per process."""
    clips=[]
    for seed in range(30001,30001+batches):
        x,_,truth=batch(paths,seed,mixed=mixed)
        clips.append((render(x,truth,seed),truth))
    return clips


@torch.no_grad()
def validate(net,clips):
    net.eval()
    a=np.concatenate([torch.cat([truth,net(y)],1).cpu().numpy() for y,truth in clips])
    row=dict(mae=float(abs(a[:,0]-a[:,2]).mean()),baseline=float(abs(a[:,0]-1.).mean()),
             mix_mae=float(abs(a[:,1]-a[:,3]).mean()),mix_baseline=float(abs(a[:,1]-.475).mean()),
             spread=a[:,2:].std(0).tolist(),mean=a[:,2:].mean(0).tolist(),
             t60_slope=float(np.polyfit(a[:,0],a[:,2],1)[0]))
    # Mean error relative to the constant predictor. Below 1 beats it.
    row['score']=(row['mae']/row['baseline']+row['mix_mae']/row['mix_baseline'])/2
    return row


def natural(paths):
    """Whole short utterances with their own endings, like the test. One clip per entry."""
    clips=[]
    for i,p in enumerate(sorted(p for p in paths if 24000<=sf.info(root/p).frames<=64000)):
        u=torch.rand(2,generator=torch.Generator().manual_seed(90000+i))
        truth=torch.stack((.2+1.6*u[0],.15+.65*u[1]))[None].to(device)
        clips.append((render(read(root/p)[None],truth,90000+i),truth))
    return clips


def criterion(row):
    # Development runs predate the combined score and were selected on decay error.
    return row.get('score',row['mae'])


def atomic(path,state):
    tmp=path.with_suffix('.tmp')
    torch.save(state,tmp)
    tmp.replace(path)


def run_key(data,mode,seed,interval,rehearsal=False,mixed=False,wide=False):
    settings=['matched-v2'] if rehearsal else [BATCH,HORIZON,VAL_BATCHES,'wide-rooms-v5' if wide else 'mixed-tails-v4' if mixed else 'main-v3']
    return hashlib.sha256(json.dumps([data,mode,seed,interval,*settings]).encode()).hexdigest()


def fit(folder,data,mode,seed,steps,interval,rehearsal=False,mixed=False,wide=False):
    # rehearsal keeps the Phase 3 settings so its saved runs stay reproducible.
    size,batches,patience=(6,4,6) if rehearsal else (BATCH,VAL_BATCHES,10)
    key=run_key(data,mode,seed,interval,rehearsal,mixed,wide)
    folder=folder/f'{mode}-{seed}'
    folder.mkdir(exist_ok=True)
    clips=None
    latest,best=folder/'latest.pt',folder/'best.pt'
    torch.manual_seed(seed)
    net=build(mode)
    opt=torch.optim.Adam(net.parameters(),lr=.001)
    history=[]
    if latest.exists():
        state=torch.load(latest,map_location=device,weights_only=True)
        if state['key']!=key:
            raise ValueError("Incompatible run")
        net.load_state_dict(state['net'])
        opt.load_state_dict(state['opt'])
        history=state['history']
    for step in range(len(history)+1,steps+1):
        valid=[r for r in history if 'mae' in r]
        if valid and len(history)-min(valid,key=criterion)['step']>=patience*interval:
            break
        net.train()
        for group in opt.param_groups if not rehearsal else ():
            group['lr']=.001*(.05+.95*(1+math.cos(math.pi*min(1,step/HORIZON)))/2)
        excitation=100000*seed+step
        x,z,room=batch(data['train'],excitation,size,mixed,2.4 if wide else 1.6)
        y=render(x,room,excitation)
        p,q=net(torch.cat([y,render(z,room,excitation)])).chunk(2)
        pred=render(x,p,excitation)
        loss=spectral(pred,y)
        if step>interval:
            loss+=torch.nn.functional.l1_loss(net.mel(pred).log1p(),net.mel(y).log1p())
        if step>2*interval:
            loss+=reconstruction(x,y,p,excitation)
        ramp=min(1,max(0,step/interval-3))
        if 'no_consistency' not in mode:
            loss+=.1*ramp*(p-q).abs().mean()
        if 'no_variance' not in mode:
            loss+=.1*ramp*torch.relu(.15-p.std(0)).mean()
        if not loss.isfinite():
            raise ArithmeticError("Nonfinite loss")
        opt.zero_grad()
        loss.backward()
        torch.nn.utils.clip_grad_norm_(net.parameters(),5.)
        opt.step()
        history.append(dict(step=step,loss=loss.item()))
        if step%interval==0 or step==steps:
            row=history[-1]
            clips=clips or held_out(data['val'],batches,mixed)
            row.update(validate(net,clips))
            if rehearsal:
                del row['score']  # Phase 3 selected on decay error alone.
            state=dict(key=key,net=net.state_dict(),opt=opt.state_dict(),history=history)
            atomic(latest,state)
            if not valid or criterion(row)<min(map(criterion,valid)):
                atomic(best,state)
            (folder/'history.json').write_text(json.dumps(history,indent=1))
            print(mode,seed,row,flush=True)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--smoke',action='store_true')
    cli.add_argument('--steps',type=int)
    cli.add_argument('--all',action='store_true')
    cli.add_argument('--mode',choices=MODES,help='Train one model, for parallel processes')
    cli.add_argument('--seed',type=int,choices=SEEDS)
    cli.add_argument('--revision',action='store_true',help='Main data, trained with and without silent endings')
    cli.add_argument('--wide',action='store_true',help='With --revision, train on rooms up to 2.6 s')
    opts=cli.parse_args()
    if opts.wide and not opts.revision:
        cli.error('--wide needs --revision')
    if opts.revision and opts.smoke:
        cli.error('--revision uses the main data')
    folder,data=manifest(opts.smoke)
    if opts.revision:
        folder=BASE/('revision-wide' if opts.wide else 'revision')
        folder.mkdir(exist_ok=True)
    seeds=[opts.seed] if opts.seed else SEEDS if opts.all else SEEDS[:1]
    modes=[opts.mode] if opts.mode else MODES if opts.all else ('cnn','gru')
    for seed in seeds:
        for mode in modes:
            fit(folder,data,mode,seed,opts.steps or (40 if opts.smoke else 500),5 if opts.smoke else 25,opts.smoke,opts.revision,opts.wide)
