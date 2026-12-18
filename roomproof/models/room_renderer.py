import torch
import torch.nn.functional as F


def impulse(params, seed=17):
    # Fixed noise for differentiability w.r.t. both acoustic parameters.
    t60, mix = params.T
    time = torch.arange(48000,device=params.device)/16000
    noise = torch.randn(48000,generator=torch.Generator().manual_seed(seed)).to(params.device)
    tail = noise * (time>=.008) * torch.exp(-6.907755*time/t60[:,None])
    direct = (time==0).float()
    return (1-mix[:,None])*direct + mix[:,None]*F.normalize(tail,dim=1)


def render(x,params,seed=17):
    h = impulse(params,seed)
    n = x.size(-1)+h.size(-1)-1
    n = 1 << (n-1).bit_length()
    product = torch.fft.rfft(x,n)*torch.fft.rfft(h,n)
    return torch.fft.irfft(product,n)[...,:x.size(-1)]
