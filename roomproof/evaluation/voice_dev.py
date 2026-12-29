"""CC-011: compare pitch and speaker transfer variants on validation speakers. The scorer stays fixed."""
import argparse
import json
import random

import numpy as np
import soundfile as sf
import torch

from assess import conditions
from experiment import BASE
from roomproof import root
from roomproof.audio.preprocessing import corpus, read
from roomproof.evaluation.verify import embedding, error, transcribe
from roomproof.inference.controlled import analyze, contour, transfer_pitch
from roomproof.models.facodec_wrapper import Codec
from roomproof.models.room_renderer import render

OUT = root/'runs/audit/cc011'


def pairs():
    """77 cross-speaker pairs of short validation utterances. The first 40 choose, the rest confirm."""
    listed = {str((root/p).resolve()) for p in json.loads((BASE/'main/data.json').read_text())['val']}
    items = [(p, t) for p, t in corpus('dev-clean') if str(p.resolve()) in listed and 24000 <= sf.info(p).frames <= 64000]
    random.Random(911).shuffle(items)
    result = []
    while len(items) > 1:
        a = items.pop()
        b = next((v for v in items if v[0].parent.parent != a[0].parent.parent), None)
        if b is None:
            break
        items.remove(b)
        result.append((a, b))
    return result


def harvest(x):
    import pyworld
    audio = x.cpu().numpy().astype(float)
    f0, t = pyworld.harvest(audio, 16000, f0_floor=65, f0_ceil=450)
    return audio, pyworld.stonemask(audio, f0, t, 16000), t


def resynthesize(x, f0, target, t):
    import pyworld
    audio = x.cpu().numpy().astype(float)
    y = pyworld.synthesize(target, pyworld.cheaptrick(audio, f0, t, 16000), pyworld.d4c(audio, f0, t, 16000), 16000)[:len(audio)]
    y = torch.as_tensor(y, dtype=x.dtype)
    return y*(x.norm()/y.norm().clamp_min(1e-8))


def smooth(f0):
    """Median filter over voiced frames, which removes octave jumps without touching voicing."""
    from scipy.signal import medfilt
    out = f0.copy()
    v = f0 > 0
    if v.sum() > 9:
        out[v] = np.exp(medfilt(np.log(f0[v]), 9))
    return out


def level(x, donor):
    """Move the pitch register to the donor's median and keep the source contour."""
    _, f0, t = analyze(x)
    center = analyze(donor)[1]
    v = f0 > 0
    if v.sum() < 5 or (center > 0).sum() < 5:
        return x
    return resynthesize(x, f0, np.where(v, f0*np.median(center[center > 0])/np.median(f0[v]), 0), t)


def variants(codec, x, z):
    a, b = codec.encode(x), codec.encode(z)
    _, f0, t = analyze(x)
    _, h0, ht = harvest(x)
    donor, hdonor = analyze(z)[1], harvest(z)[1]
    base = codec.decode(a, b, 'speaker')
    moved = level(x, z)
    pre = codec.decode(codec.encode(moved), b, 'speaker')
    return {
        'reference/source': x, 'reference/donor': z,
        'reference/codec': codec.decode(a, swap='control'), 'reference/donor codec': codec.decode(b, swap='control'),
        'pitch/current': transfer_pitch(x, z),
        'pitch/smoothed': resynthesize(x, f0, contour(f0, smooth(donor)), t),
        'pitch/harvest': resynthesize(x, h0, contour(h0, hdonor), ht),
        'pitch/harvest smoothed': resynthesize(x, h0, contour(h0, smooth(hdonor)), ht),
        'speaker/current': base,
        'speaker/pitch level after': level(base, z),
        'speaker/pitch level before': pre,
        'speaker/two passes': codec.decode(codec.encode(base), b, 'speaker'),
        'speaker/level before, two passes': codec.decode(codec.encode(pre), b, 'speaker'),
    }


def contour_64(f0):
    v = np.log(f0[f0 > 0])
    return None if len(v) < 5 or v.std() < 1e-6 else np.interp(np.linspace(0, len(v)-1, 64), np.arange(len(v)), v)


def correlate(a, b):
    """Same formula as metrics.pitch_corr, on contours that are already extracted."""
    return None if a is None or b is None else float(np.corrcoef(a, b)[0, 1])


@torch.inference_mode()
def run(first, last, shard, only=None):
    OUT.mkdir(parents=True, exist_ok=True)
    codec = Codec()
    for i, ((pa, ta), (pb, tb)) in enumerate(pairs()):
        dest = OUT/f'{i:03}.json'
        if not first <= i < last or i % shard[1] != shard[0] or dest.exists():
            continue
        x, z = read(pa), read(pb)
        ex, ez = embedding(x), embedding(z)
        track, second = [[contour_64(f(w)[1]) for w in (x, z)] for f in (analyze, harvest)]
        rows = []
        for name, y in variants(codec, x, z).items():
            if only and name not in only:
                continue
            for room in ('dry', 'wet'):
                w = y if room == 'dry' else render(y[None], conditions(i)[:1], 60000+i)[0]
                e = embedding(w)
                pitch = contour_64(analyze(w)[1])
                # The slow second tracker guards the pitch decision only.
                check = contour_64(harvest(w)[1]) if room == 'wet' and name.startswith(('reference/', 'pitch/')) else None
                own = z if name.startswith('reference/donor') else x
                rows.append(dict(variant=name, room=room, wer=error(tb if own is z else ta, transcribe(w, True)),
                    donor_cosine=float(torch.cosine_similarity(e, ez, dim=0)), source_cosine=float(torch.cosine_similarity(e, ex, dim=0)),
                    pitch_to_donor=correlate(pitch, track[1]), pitch_to_source=correlate(pitch, track[0]),
                    pitch_to_donor_2=correlate(check, second[1]), pitch_to_source_2=correlate(check, second[0])))
        tmp = dest.with_suffix('.tmp')
        tmp.write_text(json.dumps(dict(pair=[pa.stem, pb.stem], rows=rows)))
        tmp.replace(dest)
        print(i, flush=True)


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('first', type=int)
    cli.add_argument('last', type=int)
    cli.add_argument('--shard', type=int, nargs=2, default=(0, 1))
    cli.add_argument('--only', nargs='+')
    args = cli.parse_args()
    run(args.first, args.last, args.shard, args.only)
