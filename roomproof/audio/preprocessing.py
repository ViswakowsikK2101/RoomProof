import math
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import torch
from roomproof import device, root


def read(path):
    samples, rate = sf.read(path, always_2d=True, dtype="float32")
    x = samples.mean(axis=1)
    g = math.gcd(rate, 16000)
    x = resample_poly(x, 16000//g, rate//g)
    if len(x) < 8000 or not np.isfinite(x).all() or np.std(x)<1e-5:
        raise ValueError("Provide at least half a second of audible speech")
    return torch.tensor(x, device=device)


def save(name, x):
    path = root / "generated_audio" / (name+".wav")
    sf.write(path, x.detach().cpu().numpy(), 16000, subtype="FLOAT")
    return str(path)


def corpus(split="test-clean"):
    for file in sorted((root/"datasets"/"LibriSpeech"/split).glob("*/*/*.trans.txt")):
        for line in file.read_text().splitlines():
            key, words = line.split(" ", 1)
            yield file.parent/(key+".flac"), words
