from functools import lru_cache
import gradio as gr
import torch
import matplotlib.pyplot as plt
from roomproof import device
from roomproof.audio.preprocessing import read
from roomproof.evaluation.verify import transcribe, verify, error
from roomproof.models.facodec_wrapper import Codec
from roomproof.models.room_renderer import render
from roomproof.training.trainer import load
from roomproof.inference.swap import swap,factors

codec = lru_cache(maxsize=1)(Codec)
model = lru_cache(maxsize=1)(load)


def speech(path):
    if not path:
        raise gr.Error("Select a speech clip first.")
    x = read(path)
    if len(x)>480000:
        raise gr.Error("Use a clip of 30 seconds or less.")
    return x


@torch.inference_mode()
def manipulate(first,second,mode,reference):
    x = speech(first)
    net = codec()
    a = net.encode(x)
    if mode=="reconstruction":
        y = net.decode(a)
        detail = {}
    else:
        z = speech(second)
        rooms = torch.cat([model()(w[None]) for w in (x,z)])
        y = swap(net,a,net.encode(z),rooms,mode)
        detail = {"estimated T60 and wet mix for A and B":rooms.tolist()}
    return (16000,y.cpu().numpy()),{**detail,**verify(x,y,reference)}


@torch.inference_mode()
def captions(path,reference,mix):
    if not reference.strip():
        raise gr.Error("Enter the spoken words for reference scoring.")
    x = speech(path)
    control = codec().decode(codec().encode(x))
    rows = []
    for name,y in [('Original',x),('Reconstruction',control)]:
        hyp = transcribe(y,True)
        rows.append([name,hyp,error(reference,hyp)])
    times = [.2,.5,.8,1.2,1.8]
    for t in times:
        y = render(control[None],torch.tensor([[t,mix]],device=device))[0]
        hyp = transcribe(y,True)
        rows.append([str(t),hyp,error(reference,hyp)])
    fig,ax = plt.subplots()
    ax.plot(times,[r[-1] for r in rows[2:]],marker="o")
    ax.axhline(rows[1][-1],ls="--",label="Reconstruction")
    ax.legend()
    ax.set(xlabel="T60 (seconds)",ylabel="Word error rate")
    return rows,fig,(16000,y.cpu().numpy())


def build():
    with gr.Blocks(title="RoomProof") as app:
        gr.Markdown("# RoomProof\nCompare speech and test how reverberation affects captions. Use recordings you have permission to process.")
        with gr.Row():
            a = gr.Audio(type="filepath",label="A · source")
            b = gr.Audio(type="filepath",label="B · donor for swaps")
        ref = gr.Textbox(label="Reference transcript for A")
        with gr.Tab("Reconstruction and swaps"):
            choice = gr.Radio(["reconstruction","control",*factors],value="reconstruction",label="Operation")
            gr.Markdown("Control uses the swap pipeline without replacing any factor. All verification scores compare output to A. A content swap should change words.")
            gr.Button("Generate").click(manipulate,[a,b,choice,ref],[gr.Audio(label="Result"),gr.JSON(label="Whisper and ECAPA")])
        with gr.Tab("Caption robustness"):
            mix = gr.Slider(0,1,.55,label="Wet mix")
            gr.Button("Test captions").click(captions,[a,ref,mix],
                [gr.Dataframe(headers=["Condition or T60 (s)","Wav2Vec2 caption","WER"]),
                 gr.Plot(),gr.Audio(label="1.8 second T60")])
    return app


if __name__=="__main__":
    build().launch(share=False)
