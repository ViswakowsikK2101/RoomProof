"""Leakage, MIG and SAP on validation speakers. All four representations come from one recording.

Extract in shards (--shard 0 3, --shard 1 3, --shard 2 3), then run without --shard to score.
"""
import argparse
import csv
import hashlib
import json
import random
from pathlib import Path

import numpy as np
import torch

from assess import MISSING, select
from experiment import BASE
from report import sexes
from roomproof import device, root
from roomproof.audio.preprocessing import read
from roomproof.evaluation.metrics import FACTORS, gaps, leakage
from roomproof.models.room_renderer import render

PER_SPEAKER = 10
LENGTH = 48000


def clips(paths):
    """A fixed number of recordings per validation speaker."""
    speakers = {}
    for p in sorted(paths):
        speakers.setdefault(Path(p).stem.split('-')[0], []).append(p)
    rng = random.Random(77)
    for speaker, items in speakers.items():
        if len(items) >= PER_SPEAKER:
            for p in rng.sample(items, PER_SPEAKER):
                yield speaker, p


def room(i):
    # Independent of speaker. Drawn on CPU so every device sees the same rooms.
    u = torch.rand(2, generator=torch.Generator().manual_seed(70000+i))
    return torch.stack((.2+1.6*u[0], .15+.65*u[1])).to(device)


@torch.inference_mode()
def extract(net, items, out):
    from roomproof.models.facodec_wrapper import Codec
    from trials import vector
    codec = Codec()
    for i, (speaker, path) in items:
        dest = out/f'{i:03}.npz'
        if dest.exists():
            continue
        x = read(root/path)[:LENGTH]
        truth = room(i)
        y = render(x[None], truth[None], 70000+i)[0]
        blocks = dict(zip(FACTORS, vector(codec.encode(y), net(y[None])[0])))
        tmp = out/f'{i:03}.tmp.npz'
        np.savez(tmp, truth=truth.cpu().numpy(), speaker_id=speaker, **blocks)
        tmp.replace(dest)


def score(out, count):
    files = [out/f'{i:03}.npz' for i in range(count)]
    data = [np.load(p) for p in files]
    speakers = [str(d['speaker_id']) for d in data]
    truth = np.array([d['truth'] for d in data])
    quartile = lambda v: np.digitize(v, np.quantile(v, [.25, .5, .75]))
    labels = dict(speaker=speakers, gender=[sexes()[s] for s in speakers],
                  t60=quartile(truth[:, 0]), mix=quartile(truth[:, 1]))
    rows = leakage({k: np.array([d[k] for d in data]) for k in FACTORS}, labels, speakers)
    summary = dict(stage='validation', recordings=count, speakers=len(set(speakers)),
                   rows=rows, gaps=gaps(rows, MISSING))
    (out/'independence.json').write_text(json.dumps(summary, indent=2))
    with (out/'leakage_matrix.csv').open('w', newline='') as f:
        table = csv.DictWriter(f, rows[0])
        table.writeheader()
        table.writerows(rows)
    for r in rows:
        print(f"{r['factor']:8}{r['representation']:9} bal.acc {r['balanced_accuracy']:.3f} chance {r['chance']:.3f} "
              f"F1 {r['macro_f1']:.3f} info {r['information']:.3f}")
    print(json.dumps(summary['gaps']))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('--stage', choices=('smoke', 'main', 'revision-wide'), default='main', help='source of the room model')
    cli.add_argument('--shard', type=int, nargs=2, metavar=('INDEX', 'TOTAL'))
    args = cli.parse_args()
    net, weights = select(BASE/args.stage)
    paths = json.loads((BASE/'main/data.json').read_text())['val']
    items = list(enumerate(clips(paths)))
    out = root/'runs/independence'/hashlib.sha256(weights.read_bytes()).hexdigest()[:12]
    out.mkdir(parents=True, exist_ok=True)
    if args.shard:
        extract(net, items[args.shard[0]::args.shard[1]], out)
    else:
        score(out, len(items))
