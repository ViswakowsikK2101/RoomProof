"""Build a portable, private playback page from milestone outputs."""
import base64
from html import escape
import json
from pathlib import Path
import os
import soundfile as sf
import io

home = Path(os.environ.get("ROOMPROOF_HOME","."))
audio = home/'generated_audio'
rows = json.loads((home/'evaluation/reconstruction.json').read_text())


def player(path,label):
    x,sr=sf.read(path)
    out=io.BytesIO()
    sf.write(out,x,sr,format='WAV',subtype='PCM_16')
    data=base64.b64encode(out.getvalue()).decode()
    return f'<p>{label}</p><audio aria-label="{label}" controls src="data:audio/wav;base64,{data}"></audio>'


page = """<!doctype html><html lang="en"><meta charset="utf-8">
<title>RoomProof | Listening test</title>
<style>body{max-width:900px;margin:5vh auto;background:#f3f8fa;color:#11263b;font:18px/1.45 system-ui;padding:1em}
article{background:white;border-radius:18px;padding:1.5em;margin:1em 0}
h1,h2,p{margin:.4em 0}h2{color:#007567}audio{width:100%}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:1em}</style>
<h1>RoomProof</h1>Compare the two recordings with frozen FACodec V2 reconstructions.
Whisper transcripts are automatic. Higher ECAPA cosine means more similar speaker embeddings."""
for i,r in enumerate(rows):
    page+=f'<article><h2>Clip {i+1}</h2><section>'
    for name,label,key in [('input','Original','original'),('reconstruction','Reconstruction','reconstructed')]:
        page+='<div>'+player(audio/f'{name}{i}.wav',f'{label} {i+1}')+'<p>'+escape(r[key])+'</p></div>'
    page+=f'</section><p>ECAPA cosine {r["speaker_cosine"]:.3f} · Transcript disagreement {r["transcript_disagreement"]:.1%}</p></article>'
page+='<p>Speech samples from '+', '.join(escape(r['file']) for r in rows)+'.</p></html>'
(home/'reports/Listen.html').write_text(page,encoding="utf8")
