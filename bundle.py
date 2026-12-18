from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import subprocess
import sys
subprocess.run([sys.executable,"make_notebooks.py"],check=True)
with ZipFile("RoomProof.zip","w",ZIP_DEFLATED) as z:
    for pattern in ("*.py","roomproof/**/*.py","notebooks/*.ipynb","tests/*.py","requirements.txt","README.md",".gitignore",".python-version"):
        for p in sorted(Path(".").glob(pattern)):
            z.write(p)
