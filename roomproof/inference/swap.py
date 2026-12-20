from roomproof.models.room_renderer import render
import torch

factors = ("content","speaker","prosody","room")


@torch.inference_mode()
def swap(codec, a, b, rooms, factor, seed=17):
    if factor not in factors + ("control",):
        raise ValueError(factor)
    dry = codec.decode(a,b,factor)
    return render(dry[None],rooms[[int(factor=="room")]],seed)[0]
