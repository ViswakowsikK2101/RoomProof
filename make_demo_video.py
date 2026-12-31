"""Build the narrated demo from app screenshots, real outputs and final-2 figures. Windows only: narration uses SAPI."""
import subprocess
import textwrap
from pathlib import Path

import soundfile as sf
import torch
from PIL import Image, ImageDraw, ImageFont

from roomproof.audio.preprocessing import read
from roomproof.models.room_renderer import render

SHOTS = Path("runs/demo-final2")
FIGURES = Path("runs/handoff/final-2-cnn-23-f75642ce5227/figures")
WORK = Path("runs/demo-narrated")
OUT = Path("submission/RoomProof_Demo.mp4")
SPEECH = Path("datasets/LibriSpeech/test-clean")
A = SPEECH/"1089/134686/1089-134686-0001.flac"
B = SPEECH/"1188/133604/1188-133604-0000.flac"

# picture, title, on-screen text, narration, clip played after the narration
SCENES = [
    ("overview", "Can a room change the words we read?", "Do not submit the assignment after 5 PM.",
     "In a classroom, one missing word can reverse an instruction. If a live caption drops the word not, a student could hand in work late. RoomProof, by Team Abhimanyu, shows how room acoustics change what captions say.", None),
    ("pair", "Listen to source A", "Stuff it into you, his belly counselled him.",
     "The app starts with two recordings. This is source A. We will keep its words and its voice.", A),
    ("pair", "Listen to donor B", "Another speaker, whose recording supplies the room.",
     "And this is donor B.", B),
    ("representation", "Four representations", "Words, speaker, prosody and room, taken from one recording.",
     "RoomProof separates speech into four representations. A frozen, pretrained codec called FACodec gives the words, the speaker and the prosody. The room comes from our own neural network.", None),
    (["1  Render speech in a simulated room", "2  Our CNN estimates decay time and wet mix",
      "3  Render the clean speech again with the estimate", "4  Compare the two sounds and update the CNN"],
     "What we built", "The room encoder learns by reconstruction. Room labels never enter the training loss.",
     "Here is how we built it. We take clean speech and add a simulated room. Our network listens to the result and estimates the echo. We rebuild the sound from that estimate, compare the two, and train on the difference. The true room values are never used in the training loss.", None),
    ("factor", "Change one factor", "Estimated from B: decay 0.55 s, wet mix 0.15.",
     "Now we transfer the room. The network estimates B's room, and the app applies it to A.", None),
    ("generated", "A in B's estimated room", "Same words, same voice, new room.",
     "This is A in that room. The echo is light, because B's room is fairly dry.", SHOTS/"output.wav"),
    ("captionlab", "Now a much larger echo", "Set by hand: decay 1.8 s, wet mix 0.55.",
     "The caption lab lets us choose the room ourselves. Here is the same sentence with a strong echo.", WORK/"echo.wav"),
    ("captions", "The caption breaks", "Stuffet int his better counteled in.\nWord error rate: 87.5%. One clip.",
     "The speech recogniser now gets almost every word wrong. With a short echo of 0.2 seconds, the same recogniser got every word right. This is one example, so we also tested at scale.", None),
    (FIGURES/"ablations.png", "Finding our own mistake", "Training clips ended in silence. Real speech often does not.",
     "Our first model missed its target. We found out why. Every training clip ended in silence, and real speech often does not. We fixed the training clips and widened the range of rooms.", None),
    (FIGURES/"decay_estimates.png", "Tested on unused recordings", "Decay error: 0.199 s to 0.094 s.\nMeasured rooms: 0.243 s to 0.086 s.",
     "Then we tested both models on 100 pairs of recordings that neither had seen. The error in decay time fell by more than half, from 0.199 to 0.094 seconds. With echoes measured in 75 real rooms, it fell from 0.243 to 0.086. Both beat our target of 0.15.", None),
    (["Wet mix error rose: 0.037 to 0.052", "Estimated rooms add 6.4 points of word error",
      "Voice conversion to a donor is weak: 0.37", "Representations still share speaker information"],
     "What still falls short", "We report the misses as well as the gains.",
     "Some things still fall short. The estimate of how strong the echo is got slightly worse. Turning one voice into another is still weak. And the representations are not fully independent.", None),
    ("overview", "RoomProof", "Karthick Raja K\nPrasanna R D\nViswakowsik K\nChrist (Deemed to be University), Bangalore Kengeri Campus",
     "RoomProof changes one part of speech at a time, and measures what survives. The code, the results and the limits are all in our public repository. Thank you.", None),
]


def speak(jobs):
    """Synthesize every line in one PowerShell call, with the built-in Windows voice."""
    script = ["Add-Type -AssemblyName System.Speech", "$s=New-Object System.Speech.Synthesis.SpeechSynthesizer",
              "$s.SelectVoice('Microsoft Zira Desktop')"]
    for text, path in jobs:
        quoted = text.replace("'", "''").replace("RoomProof", "Room Proof").replace("FACodec", "F A codec")
        script += [f"$s.SetOutputToWaveFile('{path.resolve()}')", f"$s.Speak('{quoted}')"]
    script.append("$s.Dispose()")
    (WORK/"speak.ps1").write_text("\n".join(script), encoding="utf-8-sig")
    subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", str(WORK/"speak.ps1")], check=True)


def frame(picture, title, body, path):
    canvas = Image.new("RGB", (1920, 1080), "#0a101d")
    draw = ImageDraw.Draw(canvas)
    def write(x, y, text, size, color="#f0f5fa", bold=False):
        draw.text((x, y), text, font=ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if bold else "arial.ttf"), size), fill=color)
    write(68, 54, "ROOMPROOF    /    TEAM ABHIMANYU", 30, "#55dfc6", True)
    if isinstance(picture, list):
        for i, line in enumerate(picture):
            draw.rounded_rectangle((68, 210+165*i, 1110, 340+165*i), 14, fill="#16263a")
            assert draw.textlength(line, font=ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 38)) < 980, line
            write(100, 252+165*i, line, 38)
    else:
        image = Image.open(SHOTS/f"{picture}.png" if isinstance(picture, str) else picture).convert("RGB")
        if isinstance(picture, str):
            image = image.crop((136, 0, image.width-136, image.height))
        scale = min(1090/image.width, 830/image.height)
        image = image.resize((int(image.width*scale), int(image.height*scale)), Image.LANCZOS)
        canvas.paste(image, (46, 540-image.height//2))
    draw.line((1168, 164, 1168, 912), fill="#294458", width=3)
    y = 185
    for line in textwrap.wrap(title, 20):
        write(1220, y, line, 51, "#55dfc6", True)
        y += 63
    y += 36
    for part in body.splitlines():
        for line in textwrap.wrap(part, 32):
            write(1220, y, line, 37)
            y += 51
        y += 16
    assert y < 960, title
    write(66, 998, "Speech: LibriSpeech test-clean, CC BY 4.0, includes modified speech   /   Narration: synthetic voice", 25, "#a7bcd6")
    canvas.save(path)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(exist_ok=True)
    # Same rendering as the app's "Original T60 1.8" row, whose caption is quoted in the next scene.
    sf.write(WORK/"echo.wav", render(read(A)[None], torch.tensor([[1.8, .55]]))[0].numpy(), 16000)
    speak([(scene[3], WORK/f"{i}.wav") for i, scene in enumerate(SCENES)])
    for i, (picture, title, body, _, clip) in enumerate(SCENES):
        frame(picture, title, body, WORK/f"{i}.png")
        voice = WORK/f"{i}.wav"
        seconds = .5+sf.info(voice).duration+(.6+sf.info(clip).duration if clip else 0)+.8
        inputs = ["-i", str(voice)]+(["-i", str(clip)] if clip else [])
        chain = "[1:a]aresample=24000,adelay=500[v]"
        if clip:
            chain += ";[2:a]aresample=24000,adelay=600[c];[v][c]concat=n=2:v=0:a=1,apad[a]"
        else:
            chain += ";[v]apad[a]"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "12", "-i", str(WORK/f"{i}.png"), *inputs,
                        "-filter_complex", chain, "-map", "0:v", "-map", "[a]", "-t", f"{seconds:.2f}", "-ac", "1", "-c:a", "aac", "-b:a", "96k",
                        "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(WORK/f"{i}.mp4")], check=True)
    (WORK/"list.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(SCENES))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(WORK/"list.txt"), "-c", "copy", "-movflags", "+faststart", str(OUT)], check=True)


if __name__ == "__main__":
    main()
