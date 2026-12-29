import json
from pathlib import Path

bootstrap = """import os, sys, subprocess
from pathlib import Path
if 'google.colab' in sys.modules:
    from google.colab import drive
    drive.mount('/content/drive')
    os.environ['ROOMPROOF_HOME'] = '/content/drive/MyDrive/RoomProof'
    os.chdir(os.environ['ROOMPROOF_HOME'])
elif Path.cwd().name == 'notebooks':
    os.chdir('..')
sys.path.insert(0, str(Path.cwd()))
if 'google.colab' in sys.modules:
    deps = [line for line in Path('requirements.txt').read_text().splitlines() if not line.startswith(('torch==','torchaudio=='))]
    subprocess.check_call([sys.executable,'-m','pip','install','-q',*deps])
import torch
from roomproof import root,device
print(root,torch.__version__,torch.cuda.get_device_name() if device=='cuda' else 'CPU')"""

def notebook(name,description,*codes):
    cells = []
    for i,src in enumerate([description,bootstrap,*codes]):
        cell = dict(id=f'rp-{i}',cell_type='code' if i else 'markdown',metadata={},source=src.splitlines(True))
        if i:
            cell.update(outputs=[],execution_count=None)
            compile(src,name,'exec')
        cells.append(cell)
    path = Path('notebooks',name+'.ipynb')
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(dict(nbformat=4,nbformat_minor=5,cells=cells,
        metadata=dict(kernelspec=dict(name="python3",display_name="Python 3",language="python"))),indent=1))

notebook("01_Setup_and_Data","# Setup and reconstruction\nUse a T4 for compatibility. Check both outputs before training. Set upload to True for a pair of WAVs.",
"""from setup_data import setup
setup()
from milestone import examples,run
upload = False
pairs = examples()
if upload:
    from google.colab import files
    paths = list(files.upload())
    assert len(paths)==2 and all(p.lower().endswith('.wav') for p in paths)
    pairs = [(Path(p),'') for p in paths]
results = run(pairs)""",
"""from IPython.display import Audio,display
for i in range(2):
    print(results[i])
    for label in ['input','reconstruction']:
        display(Audio(filename=str(root/'generated_audio'/f'{label}{i}.wav')))""")
notebook("02_Train_Room_Encoder","# Pilot self-supervised training\nReproduces the original pilot only. The submitted room encoder is trained in notebook 05.",
"""from roomproof.training.trainer import train
assert (root/'evaluation/reconstruction.json').exists(), 'Run notebook 01 first'
paths = sorted((root/'datasets/LibriSpeech/dev-clean-2').rglob('*.flac'))
import time
end = time.monotonic()+1200
for mode in ['full','no_consistency','no_variance']:
    train(paths,30,4,mode,seconds=max(0,end-time.monotonic()))""",
"""import json, matplotlib.pyplot as plt
for log in (root/'experiments').glob('*.json'):
    plt.plot([v['loss'] for v in json.loads(log.read_text())],label=log.stem)
plt.xlabel('Update')
plt.ylabel('Training objective')
plt.legend()
plt.show()""")
notebook("03_Evaluate_Models","# Pilot interventions\nReproduces the original pilot only. Final results come from notebook 05.",
"""from trials import run
run(100)""","""from report import summarize
print(summarize())""")
notebook("04_RoomProof_Demo","# Interactive audio laboratory\nUse only authorized clips. This notebook uses inline widgets for private playback.",
"""from app import manipulate,captions
from IPython.display import Audio,display
import ipywidgets as widgets
def listen(operation,reference='',mix=.55):
    a,b = [str(root/'generated_audio'/f'input{i}.wav') for i in range(2)]
    if operation=='captions':
        rows,plot,audio = captions(a,reference,mix)
        display(rows,plot)
    else:
        audio,metrics = manipulate(a,b,operation,reference)
        display(metrics)
    display(Audio(audio[1],rate=audio[0]))
widgets.interact_manual(listen,operation=['reconstruction','control','content','speaker','prosody','room','captions'],mix=(.05,.95,.05))""")

notebook("05_Controlled_Study","# Controlled study\nRuns the development rehearsal by default. Set smoke to False for the submitted pipeline. On our 12-thread CPU, training took 43 minutes and the final evaluation 69 minutes.",
"""smoke = True
subprocess.run([sys.executable,'pipeline_v2.py']+(['--smoke'] if smoke else []),check=True)""",
"""import json
study = root/'runs/v2'/('smoke' if smoke else 'main')
print(json.loads((study/'comparison.json').read_text()))
print(max(study.glob('*/*/summary.json'),key=lambda p:p.stat().st_mtime).read_text())""",
"""# Leakage between the four representations of the same recording, about 2 minutes on CPU
if not smoke:
    subprocess.run([sys.executable,'-m','roomproof.evaluation.independence','--shard','0','1'],check=True)
    subprocess.run([sys.executable,'-m','roomproof.evaluation.independence'],check=True)""")
