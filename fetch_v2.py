"""Fetch the V2 public corpora using resumable byte ranges."""
import concurrent.futures
from pathlib import Path
import re
import subprocess
import tarfile
import shutil
import zipfile

base=Path('datasets')
base.mkdir(exist_ok=True)

def fetch(resource):
    url='https://www.openslr.org/resources/'+resource
    curl=['curl.exe' if __import__('os').name=='nt' else 'curl','-fsSL','--retry','4','--max-time','150']
    if curl[0]=='curl.exe':
        curl.append('--ssl-revoke-best-effort')
    dest=base/url.split('/')[-1]
    size=int(re.findall(r'content-length: *(\d+)',subprocess.check_output(curl+['-I',url]).decode().lower())[-1])
    step=8*1024**2
    def part(i):
        path=dest.with_name(dest.name+f'.part{i}')
        end=min(i+step,size)
        if not path.exists() or path.stat().st_size!=end-i:
            subprocess.run(curl+['-r',f'{i}-{end-1}',url,'-o',str(path)],check=True)
        if path.stat().st_size!=end-i:
            raise IOError(path)
        return path
    if not dest.exists() or dest.stat().st_size!=size:
        with concurrent.futures.ThreadPoolExecutor(6) as pool:
            paths=list(pool.map(part,range(0,size,step)))
        with dest.open('wb') as out:
            for path in paths:
                with path.open('rb') as src:
                    shutil.copyfileobj(src,out)
        for path in paths:
            path.unlink()
    print('Extracting',dest,flush=True)
    if dest.suffix=='.zip':
        with zipfile.ZipFile(dest) as data:
            data.extractall(base)
    else:
        with tarfile.open(dest) as data:
            data.extractall(base,filter='data')

if __name__=='__main__':
    for resource in ('12/dev-clean.tar.gz','28/rirs_noises.zip','12/train-clean-100.tar.gz','12/test-clean.tar.gz'):
        fetch(resource)
