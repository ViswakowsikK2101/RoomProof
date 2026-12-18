import subprocess
from pathlib import Path
from roomproof import root
import tarfile
import urllib.request


def setup(full=False):
    commit = "26f6883110181f1dbfe95c70a7c7dbaf4de5f42a"
    if not Path("vendor/models/codec/ns3_codec/facodec.py").exists():
        subprocess.run(["git","clone","--filter=blob:none","--sparse",
                        "https://github.com/open-mmlab/Amphion.git","vendor"],check=True)
        subprocess.run(["git","-C","vendor","checkout",commit],check=True)
        subprocess.run(["git","-C","vendor","sparse-checkout","set","models/codec/ns3_codec"],check=True)
    for split in ["test-clean","train-clean-100" if full else "dev-clean-2"]:
        if not (root/"datasets/LibriSpeech"/split).is_dir():
            resource = 31 if split=="dev-clean-2" else 12
            archive = root/"datasets"/(split+".tar.gz")
            if not archive.exists():
                temp = archive.with_suffix(".part")
                urllib.request.urlretrieve(f"https://www.openslr.org/resources/{resource}/{archive.name}",temp)
                temp.replace(archive)
            with tarfile.open(archive) as data:
                data.extractall(root/"datasets",filter="data")


if __name__=="__main__":
    setup()
