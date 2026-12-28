"""Render an offline development demonstration from actual dashboard outputs."""
import subprocess
from pathlib import Path
from textwrap import fill

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import soundfile as sf

from app import caption_lab, compare_swap, demo_inputs, inspect_audio, representations


def card(title, copy, path):
    fig = plt.figure(figsize=(12.8, 7.2), facecolor="#f2f7f7")
    fig.text(.07, .87, "ROOMPROOF / TEAM ABHIMANYU", color="#087472", weight="bold", size=16)
    fig.text(.07, .73, title, color="#102436", weight="bold", size=35)
    fig.text(.07, .62, "\n\n".join(fill(line, 75) for line in copy.splitlines()),
             va="top", color="#102436", size=20, linespacing=1.3)
    fig.savefig(path, dpi=100)
    plt.close(fig)


def main():
    output = Path("reports/round2-draft")
    output.mkdir(parents=True, exist_ok=True)
    first, second, reference, donor = demo_inputs()
    first_audio, _ = sf.read(first)
    second_audio, _ = sf.read(second)
    from assess import real_rirs
    response = next(iter(real_rirs())).name
    generated, _, _, changes, details, _ = compare_swap(first, second, "room", reference, donor, response, False)
    transcript, figure, _, params, _ = representations(first, second)
    rows, plot, _, _, _ = caption_lab(first, reference, .55, "", "T60", .85)
    original, treated = rows[0], rows[-2]
    stages = [
        (15, "When a room changes a caption",
         "Do not submit the assignment after 5 PM.\nRoomProof tests how room acoustics alter captions and lets us inspect the factors that shape speech.", None),
        (15, "A / source recording", reference + "\nLibriSpeech test-clean, " + Path(first).stem, first_audio),
        (15, "B / donor recording", donor + "\nLibriSpeech test-clean, " + Path(second).stem, second_audio),
        (16, "Inspect four representations",
         f"Semantic transcript: {transcript}\nSpeaker cosine to B: {params['speaker cosine to B']:.3f}\nZstyle: discrete codes and voiced F0.\nZbg: estimated T60 {params['T60_seconds']:.3f} s, wet mix {params['wet_mix']:.3f}.", None),
        (18, "Listen to the room intervention",
         f"Original A filtered by measured response {response}.\nWhisper output: {details['reconstructed']}\n{changes.replace(chr(10), ' / ')}", generated[1]),
        (21, "Caption robustness",
         f"Original: {original[1]}\n{treated[0]}: {treated[1]}\nWER: {original[2]:.1%} -> {treated[2]:.1%}. CER: {original[3]:.1%} -> {treated[3]:.1%}.", None),
        (24, "Development evidence",
         "100 rehearsal pairs, 400 interventions and 100 matched controls.\nOn the 12-pair diagnostic subset, dry content WER fell from 34.19% to 11.97%; source speaker cosine fell from 0.475 to 0.378.\nSource: DIAGNOSTICS.md.", None),
        (16, "What the team built",
         "Custom acoustic encoder, controlled interventions and a caption robustness lab.\nBlind room estimation remains exploratory.\nSpeech: LibriSpeech test-clean, CC BY 4.0.", None),
    ]
    from tempfile import TemporaryDirectory
    with TemporaryDirectory(prefix="roomproof-video-") as folder:
        work = Path(folder)
        figure.savefig(output / "Representation_Example.png", dpi=100)
        plot.savefig(output / "Caption_Example.png", dpi=100)
        inspect_audio(first).savefig(output / "Audio_Example.png", dpi=100)
        for index, (duration, title, copy, signal) in enumerate(stages):
            frame = work / f"{index}.png"
            wave = work / f"{index}.wav"
            card(title, copy, frame)
            if signal is None:
                sf.write(wave, [0.], 16000)
            else:
                sf.write(wave, signal, 16000)
            subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-loop", "1",
                            "-framerate", "24", "-i", str(frame), "-i", str(wave),
                            "-af", "apad", "-t", str(duration), "-c:v", "libx264",
                            "-preset", "ultrafast", "-pix_fmt", "yuv420p", "-c:a", "aac",
                            str(work / f"{index}.mp4")], check=True)
        manifest = work / "segments.txt"
        manifest.write_text("".join(f"file '{i}.mp4'\n" for i in range(len(stages))), encoding="ascii")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "concat",
                        "-safe", "0", "-i", str(manifest), "-c", "copy", "-movflags", "+faststart",
                        str(output / "RoomProof_Demo_draft.mp4")], check=True)


if __name__ == "__main__":
    main()

