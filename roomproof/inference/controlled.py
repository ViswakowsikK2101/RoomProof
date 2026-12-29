"""Speech-only interventions and a single, explicit acoustic rendering step."""
import numpy as np
import torch
from roomproof.models.room_renderer import render


def contour(source, donor,absolute=False):
    """Map relative log pitch over voiced frames without moving consonants."""
    mask = source > 0
    voice = np.log(source[mask])
    target = np.log(donor[donor > 0])
    if min(voice.size,target.size)<5:
        raise ValueError("Use two recordings with detectable voiced speech")
    alignment = np.linspace(0,target.size-1,voice.size)
    shape = np.interp(alignment,np.arange(target.size),target)
    result = np.zeros_like(source,dtype=float)
    center = np.median(target) if absolute else np.median(voice)
    result[mask] = np.exp(center+np.clip(shape-np.median(shape),-.45,.45))
    return result


def analyze(x):
    import pyworld
    audio=x.detach().cpu().numpy().astype(np.float64)
    f0,t=pyworld.dio(audio,16000,f0_floor=65,f0_ceil=450)
    if (f0>0).sum()<5:  # DIO misses some quiet voices. Harvest finds them but is 25 times slower.
        f0,t=pyworld.harvest(audio,16000,f0_floor=65,f0_ceil=450)
    return audio,pyworld.stonemask(audio,f0,t,16000),t


def transfer_pitch(x,donor,absolute=False):
    import pyworld
    audio,f0,t=analyze(x)
    target=contour(f0,analyze(donor)[1],absolute)
    spectrum=pyworld.cheaptrick(audio,f0,t,16000)
    noise=pyworld.d4c(audio,f0,t,16000)
    y=pyworld.synthesize(target,spectrum,noise,16000)[:len(audio)]
    signal=torch.as_tensor(y,device=x.device,dtype=x.dtype)
    return signal*(x.norm()/signal.norm().clamp_min(1e-8))


def speech_swap(codec,x,z,mode,encoded=None):
    if mode=='control':
        return x
    if mode=='prosody':
        return transfer_pitch(x,z)
    if mode not in ('speaker','content'):
        raise ValueError(mode)
    a,b=encoded if encoded is not None else (codec.encode(x),codec.encode(z))
    if mode=='speaker':
        return codec.decode(a,b,'speaker')
    # Keep donor words aligned with their timing, then apply source pitch.
    return transfer_pitch(codec.decode(b,a,'speaker'),x)


def matched_swap(codec,clean,codes,params,mode,seed):
    """Match control duration and excitation while rendering exactly once."""
    x,z=clean
    dry=x if mode=='room' else speech_swap(codec,x,z,mode,codes)
    return render(dry[None],params[[int(mode=='room')]],seed)[0]


def measured_room(x,h):
    """Convolve dry speech once with the actual response and keep the tail."""
    if h.ndim!=1 or not torch.isfinite(h).all() or h.norm()<1e-8:
        raise ValueError("Use a non-silent mono impulse response")
    n=x.numel()+h.numel()-1
    fft_size=1<<(n-1).bit_length()
    product=torch.fft.rfft(x,fft_size)*torch.fft.rfft(h/h.norm(),fft_size)
    return torch.fft.irfft(product,fft_size)[:n]


def apply_room(x,params,seed=17):
    if float(params[1])==0:
        return x
    padded=torch.nn.functional.pad(x,(0,48000))
    return render(padded[None],params[None],seed)[0]


@torch.no_grad()
def fit_reference(x,y,seed):
    """Simulator sanity check only. Requires aligned dry input and known excitation."""
    if x.shape!=y.shape or x.norm()<1e-6:
        raise ValueError("Expected non-silent aligned reference")
    lo,hi=.1,3.
    for _ in range(4):
        times=torch.linspace(lo,hi,11,device=x.device)
        params=torch.stack([times,torch.ones_like(times)],1)
        delta=render(x.expand(len(times),-1).contiguous(),params,seed)-x
        mix=((delta@(y-x))/delta.square().sum(1).clamp_min(1e-9)).clamp(0,1)
        index=int((delta*mix[:,None]+x-y).square().sum(1).argmin())
        lo,hi=times[max(0,index-1)].item(),times[min(10,index+1)].item()
    return torch.stack((times[index],mix[index]))
