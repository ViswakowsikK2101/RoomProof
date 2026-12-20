"""Bandwidth-limited OpenSLR preparation. Keep original offsets and verify ZIP CRCs."""
from pathlib import Path
import concurrent.futures
import subprocess
import tarfile
import zipfile
import os
import soundfile as sf

base=Path('datasets')
cache=base/'v2parts'
cache.mkdir(parents=True,exist_ok=True)
curl=['curl','-fsSL','--retry','5','--max-time','240']
if os.name=='nt':
    curl[0]='curl.exe'
    curl.append('--ssl-revoke-best-effort')


def get(resource,start,end):
    part=cache/f'{resource.split("/")[-1]}.{start}-{end}'
    if not part.exists() or part.stat().st_size!=end-start:
        subprocess.run(curl+['-r',f'{start}-{end-1}','https://www.openslr.org/resources/'+resource,
                             '-o',str(part)],check=True)
    if part.stat().st_size!=end-start:
        raise IOError(part)
    return part


def slices(resource,start,end):
    step=4*1024**2
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        return list(pool.map(lambda i:get(resource,i,min(i+step,end)),range(start,end,step)))


def responses():
    # The published SLR28 ZIP stores the real responses ahead of the noise clips.
    name='28/rirs_noises.zip'
    directory=1302987927
    length=1311166223
    path=cache/'selected.zip'
    with path.open('wb') as target:
        for a,b in [(directory,length),(568703426,622000000),(1073407669,1073440437)]:
            target.seek(a)
            for part in slices(name,a,b):
                target.write(part.read_bytes())
    parent='RIRS_NOISES/real_rirs_isotropic_noises/'
    with zipfile.ZipFile(path) as data:
        listing=data.read(parent+'rir_list').decode()
        selected={Path(line.split()[-1]).name for line in listing.splitlines() if line.strip()}
        found=[]
        for member in data.infolist():
            if (member.filename.startswith(parent) and Path(member.filename).name in selected
                    and member.header_offset+member.compress_size+512<622000000):
                data.extract(member,base)
                found.append(member.filename)
        if len(found)<100:
            raise ValueError(listing[:300])
        (base/parent/'rir_list').write_text('\n'.join(found))
        print('Measured responses',len(found),flush=True)


def speech():
    resource='12/train-clean-100.tar.gz'
    # Ordered prefix, then fixed-seed shuffle in experiment.py.
    with (cache/'subset.tar.gz').open('wb') as output:
        for i in range(0,768,48):
            for part in slices(resource,i*1048576,(i+48)*1048576):
                output.write(part.read_bytes())
            print('Training subset MiB',i+48,flush=True)
    seconds=0
    with tarfile.open(cache/'subset.tar.gz','r|gz') as data:
        for member in data:
            if not member.isfile() or not member.name.startswith('LibriSpeech/train-clean-100/'):
                continue
            if member.name.endswith('.trans.txt') and seconds>39000:
                break
            data.extract(member,base,filter='data')
            if member.name.endswith('.flac'):
                duration=sf.info(base/member.name).duration
                if duration>=2:
                    seconds+=duration
    print('Extracted seconds',seconds,flush=True)


if __name__=='__main__':
    if not (base/'LibriSpeech/dev-clean').exists():
        from fetch_v2 import fetch
        fetch('12/dev-clean.tar.gz')
    responses()
    speech()
