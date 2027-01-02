"""Build the demo: three avatars explain app screenshots, real app outputs and final-2 figures.

Needs TTS_PYTHON (an environment with kokoro-onnx) and TTS_MODELS (folder with its model files).
An optional argument sets the output file, for drafts.
"""
import json
import os
import subprocess
import sys
import textwrap
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFont

VOICE = Path("runs/demo-voice")  # A.wav, B.wav, A_in_B.wav and shots/ captured from the running app
SHOTS = VOICE/"shots"
FIGURES = Path("submission/figures")
WORK = Path("runs/demo-narrated")
OUT = Path("submission/RoomProof_Demo.mp4")

# name, Kokoro voice, hoodie, hair, hair style
TEAM = [("Karthick Raja K", "bm_george", "#1f9e8a", "#1d1a1a", "side"),
        ("Prasanna R D", "am_puck", "#d9822b", "#2a1d17", "curly"),
        ("Viswakowsik K", "am_fenrir", "#4c78c9", "#15151c", "short")]
FPS = 15
AVATARS = (1190, 590, 1900, 975)  # left, top, right, bottom

# speaker, picture, title, on-screen text, narration, clip played after the narration
SCENES = [
    (0, "overview", "Can a room change the words we read?", "One lost word can reverse an instruction.",
     "Hi, I'm Karthik Raja. In a classroom, one missing word can reverse an instruction. Room Proof shows how room acoustics change what captions say.", None),
    (0, "pair", "Recording A: a clear instruction", "Do not submit the assignment after five PM.",
     "We start with two recordings. The first is a classroom instruction, with almost no echo.", VOICE/"A.wav"),
    (0, "pair", "Recording B: a large, echoey room", "The echo was measured in a real room. It lasts 1.06 seconds.",
     "The second is a different speaker, in a large room with a real, measured echo.", VOICE/"B.wav"),
    (0, "representation", "Four representations", "Words, speaker and prosody from FACodec V2. Room from our own network.",
     "Room Proof separates speech into words, speaker, prosody, and room. An existing speech model gives us the first three. The room comes from a neural network that we trained ourselves. Prasanna will show you how it works.", None),
    (1, ["1  Render speech in a simulated room", "2  Our CNN estimates decay time and wet mix",
         "3  Render the clean speech again with the estimate", "4  Compare the two sounds and update the CNN"],
     "How our network learns", "Room labels never enter the training loss.",
     "Thank you. I'm Prasanna. Our network learns by listening to speech in a simulated room, and estimating the echo. We rebuild the sound from that estimate, and train on the difference. The true room values never enter the training loss.", None),
    (1, "generated", "Move A into B's room", "Our estimate: 1.04 s\nMeasured: 1.06 s",
     "Now we move the instruction into the large room. Our network estimates an echo of one point zero four seconds. The measured value is one point zero six. Listen to the result.", VOICE/"A_in_B.wav"),
    (1, ["Spoken:  Do not submit the assignment after five PM", "Caption, quiet room:  every word correct",
         "Caption, large room:", "Do not submit the assign an after fire clee air"],
     "The deadline is gone", "Captions by Wav2Vec2. Whisper, a stronger model, still got this one right.",
     "In the quiet room, the caption was perfect. In the large room, after five P M, became, after fire clee air. The deadline is gone. Whisper, a stronger model, still got it right.", None),
    (1, "captions", "Test any room", "The caption lab checks words, numbers, negation and keywords.",
     "Our caption lab repeats this test across many rooms. Next, Vishwa Kowshik will share the results.", None),
    (2, FIGURES/"ablations.png", "Finding our own mistake", "Training clips ended in silence. Real speech often does not.",
     "I'm Vishwa Kowshik. Our first model missed its target, because every training clip ended in silence. Real speech often does not. So we fixed that, and widened the range of rooms.", None),
    (2, FIGURES/"decay_estimates.png", "Tested on unused recordings", "Simulated: 0.199 to 0.094 s\nMeasured: 0.243 to 0.086 s",
     "We tested both models on one hundred pairs of unused human recordings. In simulated rooms, the error fell by more than half. With echoes measured in seventy five real rooms, it fell even further.", None),
    (2, ["Wet mix error rose: 0.037 to 0.052", "Estimated rooms add 6.4 points of word error",
         "Voice conversion to a donor is weak: 0.37", "Representations still share speaker information"],
     "What still falls short", "We report the misses as well as the gains.",
     "Some things still fall short. Our estimate of echo strength got slightly worse, and converting one voice into another is still weak.", None),
    (2, "overview", "RoomProof", "Christ (Deemed to be University), Bangalore Kengeri Campus",
     "Our code, results, and limits are all public. To protect our privacy, we used AI generated avatars and voices instead of our own. Thank you, from Team Abhimanyu.", None),
]


def speak(jobs):
    """Speak every line with its presenter's computer voice, in a separate environment."""
    (WORK/"jobs.json").write_text(json.dumps([dict(text=text, voice=voice, speed=.95, out=str(path.resolve())) for text, voice, path in jobs]), encoding="utf-8")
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
    assert y < AVATARS[1], title
    write(66, 998, "For privacy, we use AI-generated avatars and voices instead of our own. Test results use human speech (LibriSpeech, CC BY 4.0).", 25, "#a7bcd6")
    canvas.save(path)


def avatar(member, size, mouth, blink):
    """Draw one presenter. mouth runs from 0 (closed) to 4 (wide open)."""
    name, _, shirt, hair, style = member
    k = size*3/300  # Drawn on a 300-unit grid at three times the size, then smoothed.
    image = Image.new("RGB", (size*3, size*3), "#0a101d")
    draw = ImageDraw.Draw(image)
    def oval(x0, y0, x1, y1, fill):
        draw.ellipse([v*k for v in (x0, y0, x1, y1)], fill=fill)
    skin, shade = "#c68a5e", "#a86f47"
    oval(4, 4, 296, 296, "#1b2f47")
    draw.rounded_rectangle([v*k for v in (58, 212, 242, 330)], 48*k, fill=shirt)
    draw.rounded_rectangle([v*k for v in (128, 180, 172, 232)], 18*k, fill=shade)
    oval(82, 50, 218, 208, skin)
    if style == "curly":
        for x, y in ((88, 74), (104, 52), (128, 40), (152, 36), (176, 42), (198, 56), (210, 78)):
            oval(x-22, y-20, x+22, y+22, hair)
    else:
        draw.pieslice([v*k for v in (78, 34, 222, 168)], 180, 360, fill=hair)
        if style == "side":
            draw.polygon([v*k for v in (80, 100, 150, 100, 92, 122)], fill=hair)
    for x in (122, 178):
        draw.line([v*k for v in (x-15, 110, x+15, 110)], fill=hair, width=int(5*k))
        if blink:
            draw.line([v*k for v in (x-11, 130, x+11, 130)], fill="#2a1a12", width=int(4*k))
        else:
            oval(x-12, 120, x+12, 142, "white")
            oval(x-6, 125, x+6, 138, "#22160f")
    oval(144, 142, 156, 160, shade)
    if mouth:
        oval(150-20, 172-3*mouth, 150+20, 176+4*mouth, "#5a1f1f")
    else:
        draw.arc([v*k for v in (128, 160, 172, 184)], 20, 160, fill="#5a1f1f", width=int(5*k))
    initial = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", int(34*k))
    draw.text((150*k, 262*k), name[0], font=initial, fill="white", anchor="mm")
    mask = Image.new("L", image.size, 0)
    ImageDraw.Draw(mask).ellipse([4*k, 4*k, 296*k, 296*k], fill=255)
    return Image.composite(image, Image.new("RGB", image.size, "#0a101d"), mask).resize((size, size), Image.LANCZOS)


def presenters(speaker, mouth, blink):
    """The avatar strip: the speaker is large, the other two are smaller."""
    left, top, right, bottom = AVATARS
    strip = Image.new("RGB", (right-left, bottom-top), "#0a101d")
    draw = ImageDraw.Draw(strip)
    x = 20
    for i, member in enumerate(TEAM):
        active = i == speaker
        size = 290 if active else 150
        y = 8 if active else 148
        strip.paste(avatar(member, size, mouth if active else 0, blink and active), (x, y))
        if active:
            draw.ellipse((x, y, x+size, y+size), outline="#55dfc6", width=6)
        font = ImageFont.truetype("C:/Windows/Fonts/"+("arialbd.ttf" if active else "arial.ttf"), 30 if active else 20)
        draw.text((x+size/2, 332), member[0], font=font, fill="#55dfc6" if active else "#a7bcd6", anchor="mm")
        x += size+35
    return np.asarray(strip)


def openings(voice, frames):
    """Mouth opening per video frame, from the loudness of the narration. It stays closed while clips play."""
    x, rate = sf.read(voice)
    step = rate//FPS
    loud = np.array([np.sqrt(np.mean(x[i:i+step]**2)) for i in range(0, len(x), step)])
    levels = np.clip(np.ceil(4*loud/np.quantile(loud, .95)-.4), 0, 4).astype(int)
    result = np.zeros(frames, int)
    start = FPS//2  # The narration starts half a second into each scene.
    levels = levels[:frames-start]
    result[start:start+len(levels)] = levels
    return result


def main(out):
    WORK.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    speak([(scene[4], TEAM[scene[0]][1], WORK/f"{i}.wav") for i, scene in enumerate(SCENES)])
    left, top, right, bottom = AVATARS
    for i, (speaker, picture, title, body, _, clip) in enumerate(SCENES):
        frame(picture, title, body, WORK/f"{i}.png")
        voice = WORK/f"{i}.wav"
        seconds = .5+sf.info(voice).duration+(.6+sf.info(clip).duration if clip else 0)+.8
        chain = "[1:a]aresample=24000,adelay=500[v]"
        if clip:
            chain += ";[2:a]aresample=24000,adelay=600[c];[v][c]concat=n=2:v=0:a=1,volume=-1.5dB,apad[a]"
        else:
            chain += ";[v]volume=-1.5dB,apad[a]"
        encoder = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1920x1080", "-r", str(FPS), "-i", "-",
                                    "-i", str(voice), *(["-i", str(clip)] if clip else []), "-filter_complex", chain, "-map", "0:v", "-map", "[a]",
                                    "-t", f"{seconds:.2f}", "-ac", "1", "-c:a", "aac", "-b:a", "96k", "-c:v", "libx264", "-preset", "veryfast",
                                    "-pix_fmt", "yuv420p", str(WORK/f"{i}.mp4")], stdin=subprocess.PIPE)
        picture = np.array(Image.open(WORK/f"{i}.png").convert("RGB"))
        frames = int(np.ceil(seconds*FPS))
        drawn = {}
        for n, mouth in enumerate(openings(voice, frames)):
            pose = (int(mouth), n % 52 in (30, 31))
            if pose not in drawn:
                drawn[pose] = presenters(speaker, *pose)
            picture[top:bottom, left:right] = drawn[pose]
            encoder.stdin.write(picture.tobytes())
        encoder.stdin.close()
        if encoder.wait():
            raise RuntimeError(f"ffmpeg failed on scene {i}")
    (WORK/"list.txt").write_text("".join(f"file '{i}.mp4'\n" for i in range(len(SCENES))))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-i", str(WORK/"list.txt"), "-c", "copy", "-movflags", "+faststart", str(out)], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT)
