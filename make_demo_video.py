"""Build the narrated demo from app screenshots, real app outputs and final-2 figures.

Needs TTS_PYTHON (an environment with kokoro-onnx) and TTS_MODELS (folder with its model files).
"""
import json
import os
import subprocess
import textwrap
from pathlib import Path

import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

VOICE = Path("runs/demo-voice")  # A.wav, B.wav, A_in_B.wav and shots/ captured from the running app
SHOTS = VOICE/"shots"
FIGURES = Path("submission/figures")
WORK = Path("runs/demo-narrated")
OUT = Path("submission/RoomProof_Demo.mp4")

# picture, title, on-screen text, narration, clip played after the narration
SCENES = [
    ("overview", "Can a room change the words we read?", "One lost word can reverse an instruction.",
     "In a classroom, one missing word can reverse an instruction. Room Proof, by Team Abhimanyu, shows how room acoustics change what captions say.", None),
    ("pair", "Recording A: a clear instruction", "Do not submit the assignment after five PM.",
     "We start with two recordings. The first is a classroom instruction, with almost no echo.", VOICE/"A.wav"),
    ("pair", "Recording B: a large, echoey room", "The echo was measured in a real room. It lasts 1.06 seconds.",
     "The second is a different speaker, in a large room with a real, measured echo.", VOICE/"B.wav"),
    ("representation", "Four representations", "Words, speaker and prosody from FACodec V2. Room from our own network.",
     "Room Proof separates speech into four representations. An existing speech model gives us the words, the speaker, and the prosody. The room comes from a neural network that we trained ourselves.", None),
    (["1  Render speech in a simulated room", "2  Our CNN estimates decay time and wet mix",
      "3  Render the clean speech again with the estimate", "4  Compare the two sounds and update the CNN"],
     "How our network learns", "Room labels never enter the training loss.",
     "Here is how it learns. We take clean speech, and add a simulated room. Our network listens, and estimates the echo. We rebuild the sound from that estimate, compare the two, and train on the difference. The true room values never enter the training loss.", None),
    ("generated", "Move A into B's room", "Our estimate: 1.04 s\nMeasured: 1.06 s",
     "Now we move the instruction into the large room. From the second recording alone, our network estimates an echo of one point zero four seconds. The measured value is one point zero six. Here is the same instruction, in that room.", VOICE/"A_in_B.wav"),
    (["Spoken:  Do not submit the assignment after five PM", "Caption, quiet room:  every word correct",
      "Caption, large room:", "Do not submit the assign an after fire clee air"],
     "The deadline is gone", "Captions by Wav2Vec2. Whisper, a stronger model, still got this one right.",
     "In the quiet room, the caption was perfect. In the large room, after five P M, became, after fire clee air. The deadline is gone. A stronger recogniser, Whisper, still got this sentence right. So the choice of captioning tool matters too.", None),
    ("captions", "Test any room", "The caption lab checks words, numbers, negation and keywords.",
     "The caption lab repeats this test across many rooms, and checks the words that matter most.", None),
    (FIGURES/"ablations.png", "Finding our own mistake", "Training clips ended in silence. Real speech often does not.",
     "Our first model missed its target, and we found out why. Every training clip ended in silence. Real speech often does not. So we fixed the training clips, and widened the range of rooms.", None),
    (FIGURES/"decay_estimates.png", "Tested on unused recordings", "Simulated: 0.199 to 0.094 s\nMeasured: 0.243 to 0.086 s",
     "Then we tested both models on one hundred pairs of human recordings that neither had heard. In simulated rooms, the average error fell by more than half, to under one tenth of a second. With echoes measured in seventy five real rooms, it fell even further. Both results beat our target.", None),
    (["Wet mix error rose: 0.037 to 0.052", "Estimated rooms add 6.4 points of word error",
      "Voice conversion to a donor is weak: 0.37", "Representations still share speaker information"],
     "What still falls short", "We report the misses as well as the gains.",
     "Some things still fall short. Our estimate of how strong the echo is got slightly worse. Turning one voice into another is still weak. And the four representations are not fully independent.", None),
    ("overview", "RoomProof", "Karthick Raja K\nPrasanna R D\nViswakowsik K\nChrist (Deemed to be University), Bangalore Kengeri Campus",
     "Room Proof changes one part of speech at a time, and measures what survives. The code, the results, and the limits are all in our public repository. Thank you.", None),
]


def speak(jobs):
    """Speak every line with one natural voice, in a separate environment."""
    (WORK/"jobs.json").write_text(json.dumps([dict(text=text, voice="af_heart", speed=.95, out=str(path.resolve())) for text, path in jobs]), encoding="utf-8")
    subprocess.run([os.environ["TTS_PYTHON"], "make_demo_voice.py", str(WORK/"jobs.json"), os.environ["TTS_MODELS"]], check=True)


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
    write(66, 998, "Narration and example voices are synthetic (Kokoro). Test results use human speech from LibriSpeech, CC BY 4.0.", 25, "#a7bcd6")
    canvas.save(path)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(exist_ok=True)
    speak([(scene[3], WORK/f"{i}.wav") for i, scene in enumerate(SCENES)])
    for i, (picture, title, body, _, clip) in enumerate(SCENES):
        frame(picture, title, body, WORK/f"{i}.png")
        voice = WORK/f"{i}.wav"
        seconds = .5+sf.info(voice).duration+(.6+sf.info(clip).duration if clip else 0)+.8
        inputs = ["-i", str(voice)]+(["-i", str(clip)] if clip else [])
        chain = "[1:a]aresample=24000,adelay=500[v]"
        if clip:
            chain += ";[2:a]aresample=24000,adelay=600[c];[v][c]concat=n=2:v=0:a=1,volume=-1.5dB,apad[a]"
        else:
            chain += ";[v]volume=-1.5dB,apad[a]"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-loop", "1", "-framerate", "12", "-i", str(WORK/f"{i}.png"), *inputs,
                        "-filter_complex", chain, "-map", "0:v", "-map", "[a]", "-t", f"{seconds:.2f}", "-ac", "1", "-c:a", "aac", "-b:a", "96k",
                        "-c:v", "libx264", "-tune", "stillimage", "-preset", "veryfast", "-pix_fmt", "yuv420p", str(WORK/f"{i}.mp4")], check=True)
    (WORK/"list.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(SCENES))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(WORK/"list.txt"), "-c", "copy", "-movflags", "+faststart", str(OUT)], check=True)


if __name__ == "__main__":
    main()
