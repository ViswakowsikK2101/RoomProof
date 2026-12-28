import json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold,cross_validate
from roomproof import root

def sexes():
    labels = {}
    for line in (root/'datasets/LibriSpeech/SPEAKERS.TXT').read_text(encoding="utf8").splitlines():
        if '|' in line and not line.startswith(';'):
            key,label,*_ = line.split('|')
            labels[key.strip()] = label.strip()
    return labels


def summarize(directory=None):
    directory = directory or root/'evaluation'
    paths = sorted((directory/'trials').glob('*.json'))
    scores = {}
    speakers,features = [],[]
    labels = sexes()
    for path in paths:
        pair = json.loads(path.read_text())
        for row in pair['metrics']:
            for metric,value in row.items():
                if isinstance(value,(int,float)):
                    scores.setdefault(row['mode'],{}).setdefault(metric,[]).append(value)
        speakers.extend([name.split('-')[0] for name in pair['pair']])
        with np.load(path.with_suffix('.npz')) as f:
            features.extend([[f[f'{j}_{k}'] for k in range(4)] for j in range(2)])
    means = {mode:{k:float(np.mean(v)) for k,v in values.items()} for mode,values in scores.items()}
    probes = {}
    macro = {}
    if len(paths)==100:
        y = [labels[k] for k in speakers]
        for name,x in zip(['content','speaker','prosody','room'],zip(*features)):
            cv = StratifiedGroupKFold(5,shuffle=True,random_state=42)
            scores_cv = cross_validate(LogisticRegression(max_iter=1000),np.array(x),y,
                groups=speakers,cv=cv,scoring=['balanced_accuracy','f1_macro'],error_score='raise')
            probes[name] = float(scores_cv['test_balanced_accuracy'].mean())
            macro[name] = float(scores_cv['test_f1_macro'].mean())
    # Both probes predict speaker sex from each representation, not speaker identity.
    data = dict(pairs=len(paths),interventions=len(paths)*4,means=means,
                probe_balanced_accuracy=probes,probe_macro_f1=macro)
    (directory/'summary.json').write_text(json.dumps(data,indent=2))
    return data


if __name__=="__main__":
    print(summarize())
