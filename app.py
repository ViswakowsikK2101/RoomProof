from functools import lru_cache
import gradio as gr
import torch
import matplotlib.pyplot as plt
from roomproof import device
from roomproof.audio.preprocessing import read
from roomproof.evaluation.verify import transcribe, verify, accessibility, norm
from roomproof.models.facodec_wrapper import Codec
from roomproof.models.room_renderer import render
from roomproof.training.trainer import load
from roomproof.inference.swap import factors
from roomproof.inference.controlled import apply_room, measured_room, speech_swap

codec = lru_cache(maxsize=1)(Codec)
@lru_cache(maxsize=1)
def model():
    from assess import select
    from experiment import BASE
    for stage in ('main','smoke'):
        if (BASE/stage/'comparison.json').exists():
            return select(BASE/stage)[0]
    return load()


def speech(path):
    if not path:
        raise gr.Error("Select a speech clip first.")
    x = read(path)
    if len(x)>480000:
        raise gr.Error("Use a clip of 30 seconds or less.")
    return x


@torch.inference_mode()
def manipulate(first,second,mode,reference,donor_reference="",response="Estimate from B",tail=False):
    x = speech(first)
    detail = {}
    z = None
    if mode=="reconstruction":
        net = codec()
        y = net.decode(net.encode(x))
    elif mode=="room":
        if response=="Estimate from B":
            z = speech(second)
            params = model()(z[None])[0]
            y = apply_room(x,params)
            detail = {"estimated T60 (s)":float(params[0]),"estimated wet mix":float(params[1])}
        else:
            from assess import decay_time,real_rirs
            import soundfile as sf
            available = {p.name:p for p in real_rirs()}
            if response not in available:
                raise gr.Error("Choose an installed room response.")
            samples,rate=sf.read(available[response],dtype='float32',always_2d=True)
            if rate!=16000:
                raise gr.Error("Room response must be 16 kHz.")
            h=torch.tensor(samples[:,0],device=device)
            h=h[h.abs().argmax().item():]
            y=measured_room(x,h)
            detail={"measured response":response,"T60 from response (s)":decay_time(h)}
        if not tail:
            y=y[:len(x)]
        detail["include trailing decay"]=tail
    else:
        if mode!="control":
            z=speech(second)
        net=codec() if mode in ("speaker","content") else None
        try:
            y=speech_swap(net,x,z,mode)
        except ValueError as exc:
            raise gr.Error(str(exc)) from exc
    if mode!="control":
        y=y/y.abs().max().clamp_min(1.)
    source = z if mode=="content" else x
    scores = verify(source,y,donor_reference if mode=="content" else reference)
    from roomproof.evaluation.verify import embedding
    voice = z if mode=="speaker" else x
    if mode in ("speaker","content"):
        scores["speaker_cosine"] = float(torch.cosine_similarity(embedding(voice),embedding(y),dim=0))
    return (16000,y.cpu().numpy()),{**detail,**scores}


@torch.inference_mode()
def captions(path,reference,mix,keywords="",axis="T60",fixed=.85):
    if not norm(reference):
        raise gr.Error("Enter the spoken words for reference scoring.")
    x = speech(path)
    control = codec().decode(codec().encode(x))
    rows = []
    def score(name,y):
        hyp = transcribe(y,True)
        result=accessibility(reference,hyp,keywords.split())
        rows.append([name,hyp,*result.values()])
    score('Original',x)
    score('Reconstruction',control)
    times = [.2,.5,.8,1.2,1.8] if axis=="T60" else [.15,.3,.45,.6,.75]
    for t in times:
        params = torch.tensor([[t,mix] if axis=="T60" else [fixed,t]],device=device)
        for label,signal in [('Original',x),('Codec',control)]:
            y=render(signal[None],params)[0]
            score(f'{label} {axis} {t}',y)
    fig,ax = plt.subplots()
    for offset,label in [(2,'Original'),(3,'Codec')]:
        ax.plot(times,[r[2] for r in rows[offset::2]],marker="o",label=label)
    ax.axhline(rows[1][2],ls="--",label="Reconstruction")
    ax.legend()
    ax.set(xlabel="T60 (seconds)" if axis=="T60" else "Wet mix",ylabel="Word error rate")
    return rows,fig,(16000,y.cpu().numpy())


def build():
    from assess import real_rirs
    with gr.Blocks(title="RoomProof") as app:
        gr.Markdown("# RoomProof\nCompare speech and test how reverberation affects captions. Use recordings you have permission to process.")
        with gr.Row():
            a = gr.Audio(type="filepath",label="A · source")
            b = gr.Audio(type="filepath",label="B · donor for swaps")
        ref = gr.Textbox(label="Reference transcript for A")
        donor = gr.Textbox(label="Reference transcript for B (content swap)")
        with gr.Tab("Reconstruction and swaps"):
            choice = gr.Radio(["reconstruction","control",*factors],value="reconstruction",label="Operation")
            response=gr.Dropdown(["Estimate from B"]+[p.name for p in real_rirs()],
                                 value="Estimate from B",label="Room mode only · acoustic reference")
            tail=gr.Checkbox(value=False,label="Include decay after speech ends (changes scoring duration)")
            gr.Markdown("Control plays A unchanged. Use dry speech for A because existing echoes remain. Room mode applies B’s estimated acoustics or the selected measured response once. Content uses B’s words and timing with A’s voice and relative pitch. Prosody transfers B’s pitch contour only. Speaker uses B’s voice.")
            gr.Button("Generate").click(manipulate,[a,b,choice,ref,donor,response,tail],[gr.Audio(label="Result"),gr.JSON(label="Whisper and ECAPA")])
        with gr.Tab("Caption robustness"):
            keywords = gr.Textbox(label="Important words, separated by spaces")
            axis = gr.Radio(["T60","Wet mix"],value="T60",label="Variable to change")
            mix = gr.Slider(0,1,.55,label="Fixed wet mix for T60 sweep")
            fixed = gr.Slider(.2,1.8,.85,label="Fixed T60 for wet mix sweep")
            gr.Markdown("Numbers and dates are compared as written. Blank cells mean the category was absent. Use dry source audio for controlled tests.")
            gr.Button("Test captions").click(captions,[a,ref,mix,keywords,axis,fixed],
                [gr.Dataframe(headers=["Condition","Caption","WER","CER","Numbers match","Negations match","Time/date match","Keyword recall"]),
                 gr.Plot(),gr.Audio(label="Last codec condition")])
    return app


if __name__=="__main__":
    build().launch(share=False)
