"""Verify the Phase 2 manifest or an incremental Phase 3 checkpoint."""
from pathlib import Path
from datetime import datetime
import json
import sys
import numpy as np
import soundfile as sf

RUN = Path('runs/v2/smoke/cnn-23/34a8f9156929')
AUDIT = Path('runs/v2/main/data_checks.json')


def audit_data():
    from experiment import manifest, check_splits
    from assess import real_rirs
    from roomproof.audio.preprocessing import corpus
    folder, data = manifest()
    check_splits([data['train'], data['val'], [p for p,_ in corpus()]])
    result = {}
    for split, minimum in [('train',36000),('val',3600)]:
        paths = data[split]
        assert len(set(paths)) == len(paths)
        seconds = 0
        for path in paths:
            info = sf.info(path)
            assert info.samplerate == 16000 and info.channels == 1 and info.duration >= 2
            seconds += info.duration
        assert seconds >= minimum
        result[split] = dict(seconds=round(seconds,3), clips=len(paths),
                             speakers=len({Path(p).stem.split('-')[0] for p in paths}))
    rirs = real_rirs()
    assert len(rirs)>=100 and all(sf.info(p).samplerate==16000 for p in rirs)
    result['measured_responses'] = len(rirs)
    AUDIT.write_text(json.dumps(result,indent=2))
    print(result)


def verify_pairs():
    paths = sorted((RUN/'trials').glob('*.json'))
    ids = set()
    for i,path in enumerate(paths):
        assert path.stem == f'{i:03}'
        row = json.loads(path.read_text())
        ids.update(row['pair'])
        assert [v['mode'] for v in row['metrics']] == [
            'clean','codec','direct','decoded_wet','matched_codec',
            'control','content','speaker','prosody','room']
        assert np.isfinite([v['wer'] for v in row['metrics']]).all()
        with np.load(path.with_suffix('.npz')) as z:
            assert len(z.files)==8 and all(np.isfinite(z[k]).all() for k in z.files)
    assert len(ids)==2*len(paths)
    return len(paths)


def status():
    n=verify_pairs()
    data='Awaiting verification'
    if AUDIT.exists():
        d=json.loads(AUDIT.read_text())
        data=f"Verified {d['train']['clips']} training clips, {d['val']['clips']} validation clips and {d['measured_responses']} measured responses."
    lines=['# RoomProof checkpoint',datetime.now().strftime('%d %B %Y at %H:%M local time'),
           '## Phase 2 | Dataset',data,'## Phase 3 | CPU rehearsal',
           f'{n}/100 pairs complete, {4*n}/400 interventions and {n} matched controls. {100-n} pairs left.',
           f'CNN seed 23. Results in {RUN.as_posix()}.',
           'Next pair index '+str(n) if n<100 else 'Phase 3 pairs complete. See PHASES.md for report verification and Phase 4 handoff.']
    diagnostics=Path('runs/phase35')
    if diagnostics.is_dir():
        count=len(list(diagnostics.glob('???.json')))
        voice=len(list(diagnostics.glob('voice-???.json')))
        lines.extend(['## Phase 3.5 | CPU diagnostics',
                      f'{count}/12 matched comparisons and {voice}/12 pitch-center checks saved.',
                      'See PHASES.md for the decision and next authorized work.'])
    tmp=Path('runs/STATUS.tmp')
    tmp.write_text('\n\n'.join(lines)+'\n',encoding='utf-8')
    tmp.replace('runs/STATUS.md')
    print(n,'pairs verified',flush=True)


if __name__=='__main__':
    if '--data' in sys.argv:
        audit_data()
    status()
