from functools import lru_cache
import gradio as gr
import torch
import matplotlib.pyplot as plt
from roomproof import device
from roomproof.audio.preprocessing import corpus, read
from roomproof.evaluation.verify import transcribe, verify, accessibility, norm
from roomproof.models.facodec_wrapper import Codec
from roomproof.models.room_renderer import render
from roomproof.training.trainer import load
from roomproof.inference.swap import factors
from roomproof.inference.controlled import analyze, apply_room, measured_room, speech_swap
from roomproof.interface.views import caption_changes, demo_file, evidence, export, signal_figure

codec = lru_cache(maxsize=1)(Codec)
@lru_cache(maxsize=1)
def model():
    from assess import select
    from roomproof.interface.views import released_model
    released = released_model()
    if released is not None:
        return released
    from experiment import BASE
    for stage in ('revision-wide', 'main', 'smoke'):
        if (BASE/stage/'comparison.json').exists():
            try:
                return select(BASE/stage)[0]
            except ValueError:
                # A comparison is also recorded when no candidate qualifies.
                continue
    return load()


def speech(path):
    if not path:
        raise gr.Error("Select a speech clip first.")
    try:
        x = read(path)
    except (ValueError, RuntimeError) as exc:
        raise gr.Error("Use a readable audio file with at least half a second of audible speech.") from exc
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
    plt.close(fig)
    return rows,fig,(16000,y.cpu().numpy())


def demo_inputs():
    samples = []
    speakers = set()
    for path, transcript in corpus():
        speaker = path.name.split("-")[0]
        if speaker not in speakers and path.is_file() and len(transcript.split()) <= 25:
            samples.append((demo_file(path), transcript))
            speakers.add(speaker)
            if len(samples) == 2:
                return samples[0][0], samples[1][0], samples[0][1], samples[1][1]
    raise gr.Error("Install LibriSpeech test-clean with setup_data.py to use the demo.")


def inspect_audio(path):
    return signal_figure(speech(path).cpu().numpy())


@torch.inference_mode()
def representations(first, second):
    x = speech(first)
    net = codec()
    encoded = net.encode(x)
    style_count = net.dec.vq_num_q_p
    content_end = style_count + net.dec.vq_num_q_c
    semantic = encoded.ids[style_count:content_end, 0].cpu().tolist()
    prosody = encoded.ids[:style_count, 0].cpu().tolist()
    t60, wet = model()(x[None])[0].cpu().tolist()
    _, pitch, time = analyze(x)
    similarity = None
    if second:
        other = net.encode(speech(second))
        similarity = float(torch.cosine_similarity(encoded.speaker.flatten(), other.speaker.flatten(), dim=0))
    parameters = {"T60_seconds": t60, "wet_mix": wet}
    result = {
        "Zsem": {"codebooks": semantic, "whisper_transcript": transcribe(x)},
        "Zspk": {"embedding": encoded.speaker.flatten().cpu().tolist(), "cosine_to_B": similarity},
        "Zstyle": {"codebooks": prosody, "time_s": time.tolist(), "pitch_hz": pitch.tolist()},
        "Zbg": parameters,
    }

    figure, axes = plt.subplots(4, 1, figsize=(10, 9), layout="constrained")
    axes[0].imshow(semantic, aspect="auto", interpolation="nearest")
    axes[0].set(title="Zsem content token IDs", xlabel="Frame", ylabel="Codebook")
    axes[1].plot(result["Zspk"]["embedding"], linewidth=0.8)
    axes[1].set(title="Zspk speaker embedding", xlabel="Dimension")
    axes[2].scatter(time[pitch > 0], pitch[pitch > 0], s=3)
    axes[2].set(title="Zstyle voiced pitch", xlabel="Time (s)", ylabel="Frequency (Hz)")
    axes[3].plot([0, t60], [0, -60])
    axes[3].set(title="Zbg idealized decay from predicted T60", xlabel="Time (s)", ylabel="Level (dB)")
    plt.close(figure)
    tokens = {"Zsem": [stream[:24] for stream in semantic],
              "Zstyle": [stream[:24] for stream in prosody]}
    return (result["Zsem"]["whisper_transcript"], figure, tokens,
            {"speaker cosine to B": similarity, **parameters}, export("representations.json", result))


def compare_swap(first, second, mode, reference, donor, response, tail):
    audio, scores = manipulate(first, second, mode, reference.strip(), donor.strip(), response, tail)
    expected = scores["reference"] or scores["original"]
    differences = caption_changes(expected, scores["reconstructed"])
    evidence = {"operation": mode, "scores": scores, "word_changes": differences}
    displayed = scores.copy()
    decay_key = "T60 from response (s)"
    if decay_key in displayed and displayed[decay_key] is None:
        displayed[decay_key] = "Unavailable"
    return (audio, scores["original"], scores["reconstructed"], differences, displayed,
            export("factor-comparison.json", evidence))


def caption_lab(path, reference, mix, keywords, axis, fixed):
    rows, figure, audio = captions(path, reference, mix, keywords, axis, fixed)
    source = [{"condition": row[0], "caption": row[1],
               **dict(zip(("WER", "CER", "numbers", "negation", "time_date", "keyword_recall"), row[2:])),
               "word_changes": caption_changes(reference, row[1])} for row in rows]
    diffs = "\n\n".join(f"{row['condition']}\n{row['word_changes']}" for row in source)
    return rows, figure, audio, diffs, export("caption-comparison.json", {
        "reference": reference, "axis": axis, "fixed_mix": mix, "fixed_t60_seconds": fixed,
        "conditions": source})


def build():
    from assess import real_rirs

    css = """
    .gradio-container { max-width: 76rem !important; margin-inline: auto !important; }
    .gradio-container { width: 100% !important; min-width: 0 !important; }
    .gradio-container main, .gradio-container .tabs { min-width: 0; max-width: 100%; }
    @media (max-width: 640px) {
        .gradio-container main { padding-inline: 12px !important; }
        .gradio-container .prose { overflow-wrap: anywhere; }
    }
    #roomproof-title h1 { letter-spacing: -.045em; margin-bottom: .25rem; }
    #roomproof-title { padding-block: .75rem; }
    .gradio-container :focus-visible { outline: 3px solid #087e81; outline-offset: 3px; }
    """
    theme = gr.themes.Soft(primary_hue="teal", neutral_hue="slate", font=["Arial", "sans-serif"])
    with gr.Blocks(title="RoomProof", theme=theme, css=css) as app:
        gr.Markdown("# RoomProof\nChange one speech factor at a time and compare what listeners and captions retain.",
                    elem_id="roomproof-title")
        with gr.Row():
            a = gr.Audio(type="filepath", label="A - Source recording", sources=["upload", "microphone"])
            b = gr.Audio(type="filepath", label="B - Donor recording", sources=["upload", "microphone"])
        with gr.Row():
            ref = gr.Textbox(label="Reference transcript for A")
            donor = gr.Textbox(label="Reference transcript for B")
        with gr.Tab("Overview"):
            gr.Markdown("Load a pair, then open **Factor manipulation** and choose what to transfer. "
                        "Compare the generated audio and transcripts. Process only authorized recordings.")
            gr.Button("Load two LibriSpeech examples", variant="primary").click(
                demo_inputs, outputs=[a, b, ref, donor], api_name="demo_inputs")
        with gr.Tab("Audio analyser"):
            selected = gr.Radio(["A", "B"], value="A", label="Recording")
            gr.Button("Plot waveform and spectrogram", variant="primary").click(
                lambda first, second, name: inspect_audio(first if name == "A" else second),
                [a, b, selected], gr.Plot(label="Audio analysis"), api_name="inspect_audio")
        with gr.Tab("Representation explorer"):
            gr.Markdown("FACodec uses discrete codebooks for time-aligned content and prosody. "
                        "Speaker embeddings and room parameters are continuous. The displayed WORLD pitch "
                        "contour is also used for pitch transfer, separately from the FACodec prosody codes.")
            explore = gr.Button("Extract four representations from A", variant="primary")
            transcript = gr.Textbox(label="Whisper transcript for A", interactive=False)
            representation = gr.File(label="Download full representations (JSON)")
            explore.click(representations, [a, b], [transcript, gr.Plot(label="Four representations"),
                gr.JSON(label="First 24 token frames"), gr.JSON(label="Speaker comparison and room estimates"),
                representation])
        with gr.Tab("Factor manipulation"):
            choice = gr.Radio(["reconstruction", "control", *factors], value="room", label="Operation")
            response = gr.Dropdown(["Estimate from B"] + [p.name for p in real_rirs()],
                                   value="Estimate from B", label="Acoustic reference for room mode")
            tail = gr.Checkbox(label="Include trailing room decay")
            gr.Markdown("Use dry speech for A in room mode, since existing echoes remain. "
                        "Content uses B's words and timing. Speaker uses B's voice. Prosody transfers relative pitch only. "
                        "Final-2 estimates averaged 0.06 s high for decay and 0.05 high for wet mix. Select an installed measured response for direct filtering.")
            generate = gr.Button("Generate comparison", variant="primary")
            generated = gr.Audio(label="Generated recording")
            with gr.Row():
                before = gr.Textbox(label="Whisper input transcript", interactive=False)
                after = gr.Textbox(label="Whisper output transcript", interactive=False)
            differences = gr.Textbox(label="Word changes against reference or input", lines=4, interactive=False)
            scores = gr.JSON(label="Comparison metrics")
            swap_file = gr.File(label="Download comparison (JSON)")
            generate.click(compare_swap, [a, b, choice, ref, donor, response, tail],
                           [generated, before, after, differences, scores, swap_file])
        with gr.Tab("Caption robustness"):
            gr.Markdown("Try recording **Do not submit the assignment after 5 PM.** in A. "
                        "Enter the spoken words as the reference and compare caption changes across room settings. "
                        "Number and time checks compare literal tokens.")
            keywords = gr.Textbox(label="Critical keywords", value="not submit assignment")
            axis = gr.Radio(["T60", "Wet mix"], value="T60", label="Variable to change")
            mix = gr.Slider(0, 1, .55, label="Fixed wet mix for T60 sweep")
            fixed = gr.Slider(.2, 1.8, .85, label="Fixed T60 for wet-mix sweep (s)")
            test = gr.Button("Test captions", variant="primary")
            comparison = gr.Dataframe(headers=["Condition", "Caption", "WER", "CER", "Numbers match",
                "Negation matches", "Time/date matches", "Keyword recall"], interactive=False)
            caption_file = gr.File(label="Download caption comparisons (JSON)")
            test.click(caption_lab, [a, ref, mix, keywords, axis, fixed],
                       [comparison, gr.Plot(label="WER by condition"), gr.Audio(label="Last codec condition"),
                        gr.Textbox(label="Insertions, omissions and substitutions", interactive=False, lines=8),
                        caption_file])
        with gr.Tab("Evaluation"):
            label, columns, rows, csv_path = evidence()
            gr.Markdown(label)
            gr.Dataframe(value=rows, headers=columns, interactive=False)
            gr.File(value=csv_path, label="Download complete metrics (CSV)")
    return app.queue(default_concurrency_limit=1)


if __name__ == "__main__":
    build().launch(share=False)
