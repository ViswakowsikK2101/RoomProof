"""Speak lines with Kokoro (Apache 2.0). Run it in its own environment with kokoro-onnx and soundfile installed.

Arguments: jobs.json and the folder with kokoro.onnx and voices.bin.
"""
import json
import sys
from pathlib import Path

import soundfile as sf
from kokoro_onnx import Kokoro
models=Path(sys.argv[2])
k=Kokoro(str(models/'kokoro.onnx'),str(models/'voices.bin'))
for j in json.loads(Path(sys.argv[1]).read_text(encoding='utf-8')):
    x,sr=k.create(j['text'],voice=j['voice'],speed=j.get('speed',1.0),lang='en-gb' if j['voice'][0]=='b' else 'en-us'); sf.write(j['out'],x,sr); print(Path(j['out']).name,round(len(x)/sr,1),'s',flush=True)
