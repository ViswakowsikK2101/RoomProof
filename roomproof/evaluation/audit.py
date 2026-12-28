"""CC-001 audit: splits, checkpoint integrity, validation noise, decay coverage. Read-only on runs/v2."""
import hashlib
import json
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

from assess import decay_time, real_rirs
from experiment import BASE, MODES, SEEDS, build, check_splits, held_out, run_key, validate
from roomproof import device, root
from roomproof.audio.preprocessing import corpus

OUT = root/'runs/audit/cc001'
BATCHES = 64  # 384 clips against the 4 batches (24 clips) used during training


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def splits(stage):
    data = json.loads((BASE/stage/'data.json').read_text())
    check_splits([data['train'], data['val'], [p for p, _ in corpus()]])
    assert all((root/p).is_file() for p in data['train']+data['val'])
    return data, {k: dict(clips=len(v), speakers=len({Path(p).stem.split('-')[0] for p in v}))
                  for k, v in data.items()}


@torch.no_grad()
def large_validation(net, clips):
    net.eval()
    a = np.concatenate([torch.cat([truth, net(y)], 1).cpu().numpy() for y, truth in clips])
    error = np.abs(a[:, :2]-a[:, 2:])
    boot = np.random.default_rng(910).choice(error[:, 0], (5000, len(error))).mean(1)
    return dict(clips=len(a), t60_mae=float(error[:, 0].mean()),
                t60_mae_95=np.quantile(boot, [.025, .975]).tolist(), mix_mae=float(error[:, 1].mean()),
                t60_baseline=float(np.abs(a[:, 0]-1.).mean()), mix_baseline=float(np.abs(a[:, 1]-.475).mean()),
                t60_slope=float(np.polyfit(a[:, 0], a[:, 2], 1)[0]))


def checkpoints(data):
    result = {}
    clips = held_out(data['val'], BATCHES)  # Rendered once, shared by every checkpoint.
    for mode in MODES:
        for seed in SEEDS:
            folder = BASE/f'smoke/{mode}-{seed}'
            key = run_key(data, mode, seed, 5, rehearsal=True)
            state = torch.load(folder/'best.pt', map_location=device, weights_only=True)
            net = build(mode)
            net.load_state_dict(state['net'])
            stored = state['history'][-1]
            recomputed = validate(net, clips[:4])
            result[f'{mode}-{seed}'] = dict(
                sha256=sha(folder/'best.pt'), key_matches=state['key'] == key,
                best_step=stored['step'], total_steps=len(json.loads((folder/'history.json').read_text())),
                stored_mae=stored['mae'], recomputed_mae=recomputed['mae'],
                validation_384=large_validation(net, clips))
            print(mode, seed, result[f'{mode}-{seed}']['validation_384'], flush=True)
    return result


def measured_decay():
    values = []
    for path in real_rirs():
        h = sf.read(path, always_2d=True)[0][:, 0]
        values.append(decay_time(h[np.argmax(abs(h)):]))
    a = np.array([v for v in values if v is not None])
    return dict(responses=len(values), usable=len(a), quantiles_5_50_95=np.quantile(a, [.05, .5, .95]).tolist(),
                inside_training_range_0p2_1p8=float(((a >= .2) & (a <= 1.8)).mean()))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    smoke, smoke_counts = splits('smoke')
    main, main_counts = splits('main')
    report = dict(
        splits=dict(smoke=smoke_counts, main=main_counts),
        manifests={s: sha(BASE/s/'data.json') for s in ('smoke', 'main')},
        weights={p.name: sha(p) for p in sorted((root/'checkpoints').glob('*')) if p.is_file()},
        measured_t20=measured_decay(),
        checkpoints=checkpoints(smoke))
    (OUT/'audit.json').write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report[k] for k in ('splits', 'measured_t20')}))
