"""CC-007: export one finished evaluation to runs/handoff/<run-id>. Reads results only."""
import csv
import hashlib
import json
import platform
import shutil
import sys
from datetime import datetime
from importlib.metadata import version
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from assess import paired_ci
from experiment import BASE, MODES, SEEDS, criterion
from roomproof import root

INK, MUTED, GRID, BLUE, ORANGE = '#191919', '#666666', '#e7e7e7', '#257de0', '#f47230'
FACTORS = ('content', 'speaker', 'prosody', 'room')
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def table(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        out = csv.DictWriter(f, list(dict.fromkeys(k for r in rows for k in r)))
        out.writeheader()
        out.writerows(rows)


def compute(run):
    trials = [json.loads(p.read_text()) for p in sorted((run/'trials').glob('*.json'))]
    assert len(trials) == 100 and len({c for t in trials for c in t['pair']}) == 200
    by = [{r['mode']: r for r in t['metrics']} for t in trials]
    get = lambda mode, key: np.array([np.nan if (v := b.get(mode, {}).get(key)) is None else v for b in by], float)
    metrics = []
    def add(name, values, unit, better, target=None, met=None, note=''):
        values = np.asarray(values, float)
        values = values[~np.isnan(values)]
        mean, low, high = paired_ci(values)
        metrics.append(dict(metric=name, value=mean, low_95=low, high_95=high, n=len(values), unit=unit, better=better,
                            target=target, target_met=None if met is None else bool(met(mean)), note=note))
    truth = np.array([t['truth'] for t in trials])
    estimate = np.array([t['estimates'] for t in trials])
    error = abs(truth-estimate)
    add('t60_mae_synthetic', error[..., 0].mean(1), 's', 'lower', '<= 0.15', lambda v: v <= .15, 'Mean of both rooms in a pair')
    add('mix_mae_synthetic', error[..., 1].mean(1), '0-1', 'lower')
    add('t60_mae_constant_predictor', abs(truth[..., 0]-1).mean(1), 's', 'lower', note='Always predicts 1.0 s')
    has = np.array(['measured' in b for b in by])
    inside = np.array([b['measured']['in_training_range'] for b in by if 'measured' in b])
    measured = get('measured', 't60_mae')[has]
    add('t60_mae_measured_in_range', measured[inside], 's', 'lower', '<= 0.15', lambda v: v <= .15, 'Measured rooms with T20 from 0.2 to 1.8 s')
    if (~inside).any():
        add('t60_mae_measured_out_of_range', measured[~inside], 's', 'lower', note='Outside the training range')
    drift = get('room', 'wer')-get('control', 'wer')
    contrast = (truth[:, 1]-truth[:, 0]).sum(1)  # exactly one parameter differs per pair
    add('room_swap_wer_drift', drift, 'WER', 'near 0', '<= 0.03',
        note='Target not testable here: half the swaps add reverberation and half remove it, so the mean cancels')
    add('room_swap_wer_change_more_reverberant', drift[contrast > 0], 'WER', 'near 0')
    add('room_swap_wer_change_less_reverberant', drift[contrast < 0], 'WER', 'near 0')
    add('speaker_similarity_room_swap', get('room', 'cosine_a'), 'cosine', 'higher', '>= 0.85', lambda v: v >= .85, 'Against dry source speech')
    add('speaker_similarity_control', get('control', 'cosine_a'), 'cosine', 'higher', note='No swap, own room added')
    add('speaker_similarity_to_donor', get('speaker', 'cosine_b'), 'cosine', 'higher')
    add('pitch_correlation_to_donor', [np.nan if (v := b['prosody']['closeness']['prosody'][1]) is None else v for b in by],
        'correlation', 'higher', '>= 0.85', lambda v: v >= .85, 'After room rendering')
    for key, unit, better in (('stoi', '0-1', 'higher'), ('si_snr', 'dB', 'higher'), ('rir_nmse', 'ratio', 'lower'),
                              ('rir_tail_nmse', 'ratio', 'lower'), ('edr_mae', 'dB', 'lower')):
        source = [b['room'][key] for b in by]
        add(f'{key}_room_swap', [v['mean'] if isinstance(v, dict) else np.nan if v is None else v for v in source], unit, better)
    success = np.array([[b[f]['target_moved'] for f in FACTORS] for b in by], float)
    add('intervention_success', np.nanmean(success, 1), '0-1', 'higher', '>= 0.80', lambda v: v >= .8, 'Target factor ends closer to the donor, all four swaps')
    for i, f in enumerate(FACTORS):
        add(f'intervention_success_{f}', success[:, i], '0-1', 'higher')
    for mode in ('clean', 'measured', 'codec_control', 'control')+FACTORS:
        add(f'wer_{mode}', get(mode, 'wer'), 'WER', 'lower')
    return trials, metrics, truth, estimate, inside


def style(ax, title, note):
    ax.set_title(title, loc='left', color=INK, fontsize=13, fontweight='bold', pad=26)
    ax.text(0, 1.02, note, transform=ax.transAxes, color=MUTED, fontsize=9.5, va='bottom')
    ax.spines[['top', 'right']].set_visible(False)
    ax.spines[['left', 'bottom']].set_color('#c2c2c2')
    ax.tick_params(colors=MUTED, length=0)
    ax.set_axisbelow(True)


def figures(out, trials, truth, estimate, inside, leakage, ablations, second=False):
    plt.rcParams.update({'font.family': ['Segoe UI', 'DejaVu Sans'], 'axes.labelcolor': MUTED})
    def finish(fig, name):
        fig.tight_layout()
        fig.savefig(out/f'{name}.png', dpi=170, facecolor='white')
        plt.close(fig)
    m = [r for t in trials for r in t['metrics'] if r['mode'] == 'measured']
    m = np.array([[r['rir_t20'], r['estimated_t60']] for r in m])
    fig, ax = plt.subplots(figsize=(7, 5.4))
    ax.plot([0, 2], [0, 2], color='#c2c2c2', lw=1)
    ax.text(1.72, 1.78, 'perfect', color=MUTED, fontsize=9, ha='right')
    jitter = np.random.default_rng(0).uniform(-.02, .02, 200)
    ax.scatter(truth[..., 0].ravel()+jitter, estimate[..., 0].ravel(), s=34, color=BLUE, ec='white', lw=.8, label='Simulated room')
    ax.scatter(*m[inside].T, s=42, color=ORANGE, marker='D', ec='white', lw=.8, label='Measured room')
    ax.set(xlim=(0, 2), ylim=(0, 2.4), xlabel='True decay time (s)', ylabel='Estimated decay time (s)')
    ax.grid(color=GRID, lw=.8)
    ax.legend(frameon=False, loc='lower right', labelcolor=INK)
    style(ax, 'Estimates now follow the true decay time' if second else 'Estimates track decay time but run too high',
          f'Final test. {int((~inside).sum())} measured rooms outside 0.2 to 1.8 s are not shown.')
    finish(fig, 'decay_estimates')

    names = list(dict.fromkeys(r['factor'] for r in leakage))
    # Chance-corrected so factors with different class counts share one scale.
    grid = np.array([[next(max(0, (r['balanced_accuracy']-r['chance'])/(1-r['chance'])) for r in leakage
                      if r['factor'] == f and r['representation'] == b) for b in FACTORS] for f in names])
    ramp = matplotlib.colors.LinearSegmentedColormap.from_list('blue', ['#ffffff', '#cce3fd', '#84b9f3', '#338ced', '#1b64be', '#0e3d7e'])
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.pcolormesh(grid[::-1], cmap=ramp, vmin=0, vmax=1, edgecolors='white', lw=2)
    for (i, j), v in np.ndenumerate(grid[::-1]):
        ax.text(j+.5, i+.5, f'{100*v:.0f}%', ha='center', va='center', color='white' if v > .5 else INK)
    label = dict(speaker='Speaker identity', gender='Gender', t60='Decay time', mix='Wet mix')
    ax.set_xticks(np.arange(4)+.5, [b.capitalize() for b in FACTORS])
    ax.set_yticks(np.arange(len(names))+.5, [label[f] for f in names[::-1]])
    ax.set_xlabel('Representation being probed')
    style(ax, 'What each representation reveals', '0% is chance, 100% is perfect. 240 validation recordings, 24 speakers.')
    ax.spines[:].set_visible(False)
    finish(fig, 'leakage')

    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    modes = (dict(wide='Mixed endings, wide rooms\n(selected)', mixed='Mixed endings', first='First model') if second else
             dict(cnn='CNN (selected)', gru='CNN-GRU', gru_no_consistency='CNN-GRU, no consistency', gru_no_variance='CNN-GRU, no variance'))
    for y, (mode, text) in enumerate(reversed(modes.items())):
        v = [r['t60_mae'] for r in ablations if r['model'] == mode]
        ax.scatter(v, [y]*3, s=60, color=BLUE, ec='white', lw=1, zorder=3)
        ax.plot([np.mean(v)]*2, [y-.25, y+.25], color=INK, lw=2)
        ax.text(np.mean(v), y+.3, f'{np.mean(v):.3f}', ha='center', color=INK, fontsize=9)
    ax.set_yticks(range(len(modes)), list(modes.values())[::-1])
    ax.set(xlim=(0, .21 if second else .16), ylim=(-.5, len(modes)-.3), xlabel='Decay time error on validation (s)')
    ax.axvline(.15, color=MUTED, lw=1, ls='--')
    ax.text(.149, -.42, 'target', color=MUTED, fontsize=9, ha='right')
    ax.grid(axis='x', color=GRID, lw=.8)
    style(ax, *(('Realistic training clips cut the error', 'Dots are seeds, bars are means. 155 whole validation recordings.') if second else
                ('The simpler CNN had the lowest average error', 'Dots are seeds, bars are means. Validation clips end in 0.4 s of silence, unlike the test.')))
    finish(fig, 'ablations')


def main(run):
    second = run.parent.parent.name == 'revision-wide'
    freeze = json.loads((run.parent.parent/'freeze.json').read_text())
    # Only the weights and data must still match. Code may move on after the run.
    for f in ((run.parent/'best.pt').relative_to(root).as_posix(), 'runs/v2/main/data.json'):
        assert sha(root/f) == freeze['sha256'][f], f'{f} changed since the freeze'
    weights = run.parent/'best.pt'
    stage = 'final-2' if second else 'final'
    run_id = f"final-{2 if second else 1}-{run.parent.name}-{run.name}"
    out = root/'runs/handoff'/run_id
    for name in ('examples', 'figures'):
        (out/name).mkdir(parents=True, exist_ok=True)
    summary = json.loads((run/'summary.json').read_text())
    trials, metrics, truth, estimate, inside = compute(run)
    independence = next(json.loads(p.read_text()) for p in (root/'runs/independence').glob('*/independence.json')
                        if p.parent.name == sha(weights)[:12])

    history, ablations = [], []
    if second:
        decision = json.loads((run.parent.parent/'decision.json').read_text())
        for name, folder in (('first', 'main'), ('mixed', 'revision'), ('wide', 'revision-wide')):
            for seed, mae in zip(SEEDS, decision[folder]['per_seed']):
                ablations.append(dict(model=name, seed=seed, t60_mae=mae, clips='natural validation recordings', stage='validation',
                                      sha256=sha(BASE/f'{folder}/cnn-{seed}/best.pt')))
                rows = json.loads((BASE/f'{folder}/cnn-{seed}/history.json').read_text())
                history += [dict(model=name, seed=seed, **{k: v for k, v in r.items() if not isinstance(v, list)}) for r in rows]
    for mode in () if second else MODES:
        for seed in SEEDS:
            rows = json.loads((BASE/f'main/{mode}-{seed}/history.json').read_text())
            history += [dict(model=mode, seed=seed, **{k: v for k, v in r.items() if not isinstance(v, list)}) for r in rows]
            best = min((r for r in rows if 'mae' in r), key=criterion)
            ablations.append(dict(model=mode, seed=seed, best_step=best['step'], t60_mae=best['mae'], mix_mae=best['mix_mae'],
                t60_slope=best['t60_slope'], score=best['score'], stage='validation', sha256=sha(BASE/f'main/{mode}-{seed}/best.pt')))
    flat = [dict(stage=where, **{k: v for k, v in r.items() if k != 'accuracy_95'},
                 accuracy_low_95=r['accuracy_95'][0], accuracy_high_95=r['accuracy_95'][1])
            for where, rows in (('validation', independence['rows']), (stage, summary['independence']['rows'])) for r in rows]
    trials_rows = []
    for i, t in enumerate(trials):
        for r in t['metrics']:
            row = dict(pair=i, source=t['pair'][0], donor=t['pair'][1], **{k: v for k, v in r.items() if not isinstance(v, dict)})
            row.update({f'{f}_side_correct': v for f, v in r.get('factor_sides', {}).items()})
            if isinstance(r.get('edr_mae'), dict):
                row['edr_mae_db'] = r['edr_mae']['mean']
            trials_rows.append(row)
    table(out/'metrics.csv', metrics)
    table(out/'training_history.csv', history)
    table(out/'ablations.csv', ablations)
    table(out/'leakage_matrix.csv', flat)
    table(out/'intervention_results.csv', trials_rows)
    (out/'metrics.json').write_text(json.dumps(dict(stage=stage, run_id=run_id, interval='95% bootstrap over pairs, ignores repeated speakers',
        metrics=metrics, leakage=flat, mig_sap=dict(validation=independence['gaps'], final=summary['independence']['gaps']),
        swap=summary['swap']), indent=2))
    (out/'environment.json').write_text(json.dumps(dict(python=platform.python_version(), platform=platform.platform(), device='cpu', gpu_minutes=0,
        packages={p: version(p) for p in ('torch', 'torchaudio', 'numpy', 'scipy', 'scikit-learn', 'transformers', 'speechbrain', 'pyworld', 'pystoi', 'jiwer')}), indent=2))
    for p in run.glob('*.wav'):
        shutil.copy2(p, out/'examples')
    (out/'examples/README.md').write_text(f"Pair 0 of this test, the first pair and not a chosen one. Source {trials[0]['pair'][0]}, donor {trials[0]['pair'][1]} "
        "(LibriSpeech test-clean, CC BY 4.0). control.wav is the source in its own room. The other files each swap one factor.\n", encoding='utf-8')
    figures(out/'figures', trials, truth, estimate, inside, independence['rows'], ablations, second)
    if not (out/'limitations.md').exists():
        print('limitations.md still has to be written')
    data = json.loads((BASE/'main/data.json').read_text())
    (out/'model_manifest.json').write_text(json.dumps(dict(run_id=run_id, stage=stage, created=datetime.now().strftime('%Y-%m-%d %H:%M IST'),
        checkpoint=weights.relative_to(root).as_posix(), checkpoint_sha256=sha(weights), architecture='RoomEncoder (cnn)', seed=int(run.parent.name.split('-')[1]),
        load=f"assess.select(experiment.BASE/'{run.parent.parent.name}') returns (model, path)", input='batched mono 16 kHz float waveform', output='[T60 seconds, wet mix 0-1]',
        selection=freeze['rule'], frozen=freeze['frozen'], pretrained='FACodec V2, frozen',
        dataset=dict(train=f"LibriSpeech train-clean-100 subset, {len(data['train'])} clips, 27 speakers", validation=f"LibriSpeech dev-clean subset, {len(data['val'])} clips, 40 speakers",
                     evaluation=f"LibriSpeech test-clean, 100 {'previously unused' if second else 'reserved'} pairs, and {len(inside)} measured room responses", manifest_sha256=sha(BASE/'main/data.json')),
        files={p.relative_to(out).as_posix(): sha(p) for p in sorted(out.rglob('*')) if p.is_file() and p.name != 'model_manifest.json'}), indent=2))
    for r in metrics:
        print(f"{r['metric']:40}{r['value']:8.3f} [{r['low_95']:.3f}, {r['high_95']:.3f}] n={r['n']:3} {r['target'] or '':8} {'' if r['target_met'] is None else 'MET' if r['target_met'] else 'MISSED'}")
    print(out)


if __name__ == '__main__':
    main((root/sys.argv[1]).resolve())
