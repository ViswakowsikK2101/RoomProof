import json
import sys
from roomproof import root
from roomproof.models.facodec_wrapper import Codec
from roomproof.audio.preprocessing import read, save, corpus
from roomproof.evaluation.verify import verify


def examples():
    pairs = []
    for path, text in corpus():
        if pairs and path.parent.parent==pairs[0][0].parent.parent:
            continue
        if 32000<len(read(path))<80000:
            pairs.append((path,text))
        if len(pairs)==2:
            return pairs
    return [(root/'datasets'/file,'') for file in ('example1.wav','example2.flac')]


def run(pairs):
    codec = Codec()
    results = []
    for i,(path,ref) in enumerate(pairs):
        x = read(path)
        f = codec.encode(x)
        y = codec.decode(f)
        assert len(y)==len(x) and y.std()>1e-5 and y.isfinite().all()
        save(f'input{i}', x)
        save(f'reconstruction{i}', y)
        print(path, f.ids.shape, f.speaker.shape,flush=True)
        results.append(dict(file=str(path.name), **verify(x,y,ref)))
        print(results[-1],flush=True)
    (root/'evaluation/reconstruction.json').write_text(json.dumps(results,indent=2))
    return results


if __name__=="__main__":
    from pathlib import Path
    run([(Path(p),"") for p in sys.argv[1:]] if len(sys.argv)==3 else examples())
