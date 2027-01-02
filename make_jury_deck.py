"""Build the jury deck as editable PowerPoint slides with playable clips, then export its PDF with PowerPoint.

Arguments: optional output folder. Needs the files that make_demo_video.py uses. Windows only.
"""
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.util import Pt

from make_demo_video import FIGURES, OUT as VIDEO, SHOTS, TEAM, VOICE, avatar

INK, TEAL, PAPER, MUTED, PALE, GOLD, MINT, WHITE = "102436", "087472", "F2F7F7", "40596A", "DDEDEA", "AC4E1E", "79DDCA", "FFFFFF"
WORK = Path("runs/deck-assets")
REPO = "github.com/ViswakowsikK2101/RoomProof"


class Page:
    """One 960 x 540 point slide. Overflowing text is caught by looking at the rendered slides."""

    def __init__(self, deck, speaker, dark=False):
        self.slide = deck.slides.add_slide(deck.slide_layouts[6])
        self.slide.background.fill.solid()
        self.slide.background.fill.fore_color.rgb = RGBColor.from_string(INK if dark else PAPER)
        self.speaker = speaker

    def box(self, x, y, w, h, color, shape=MSO_SHAPE.RECTANGLE, line=None):
        item = self.slide.shapes.add_shape(shape, Pt(x), Pt(y), Pt(w), Pt(h))
        item.shadow.inherit = False
        item.fill.solid()
        item.fill.fore_color.rgb = RGBColor.from_string(color)
        if line:
            item.line.color.rgb = RGBColor.from_string(line)
            item.line.width = Pt(1.5)
        else:
            item.line.fill.background()
        if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
            item.adjustments[0] = min(.5, 10/min(w, h))
        return item

    def text(self, x, y, w, h, value, size=18, color=INK, bold=False, align="left", middle=False, font="Arial"):
        frame = self.slide.shapes.add_textbox(Pt(x), Pt(y), Pt(w), Pt(h)).text_frame
        frame.margin_left = frame.margin_right = frame.margin_top = frame.margin_bottom = 0
        frame.word_wrap = True
        frame.vertical_anchor = MSO_ANCHOR.MIDDLE if middle else MSO_ANCHOR.TOP
        for i, line in enumerate(value.split("\n")):
            paragraph = frame.paragraphs[0] if i == 0 else frame.add_paragraph()
            paragraph.alignment = {"left": PP_ALIGN.LEFT, "center": PP_ALIGN.CENTER, "right": PP_ALIGN.RIGHT}[align]
            run = paragraph.add_run()
            run.text = line
            run.font.name, run.font.size, run.font.bold = font, Pt(size), bold
            run.font.color.rgb = RGBColor.from_string(color)

    def card(self, x, y, w, h, title, body, fill=WHITE, ink=INK, accent=TEAL, size=17):
        self.box(x, y, w, h, fill, MSO_SHAPE.ROUNDED_RECTANGLE, PALE if fill == WHITE else None)
        self.text(x+16, y+14, w-32, 26, title, 20, accent, True)
        self.text(x+16, y+46, w-32, h-54, body, size, ink)

    def picture(self, path, x, y, w=None, h=None):
        return self.slide.shapes.add_picture(str(path), Pt(x), Pt(y), Pt(w) if w else None, Pt(h) if h else None)

    def arrow(self, x, y, w=30, h=22, color=TEAL, shape=MSO_SHAPE.RIGHT_ARROW):
        self.box(x, y, w, h, color, shape)

    def head(self, title, plain):
        """Title, the presenter's avatar and a one-line takeaway in everyday words."""
        self.text(48, 34, 690, 80, title, 32, INK, True)
        name = TEAM[self.speaker][0]
        self.text(752, 52, 110, 20, name, 12, MUTED, True, "right")
        self.picture(WORK/f"avatar-{self.speaker}.png", 870, 30, 56)
        self.box(0, 480, 960, 60, INK)
        self.text(48, 480, 864, 60, plain, 19, MINT, True, middle=True)


def waveform(wav, path, color):
    x, _ = sf.read(wav)
    image = Image.new("RGB", (1120, 320), "#"+INK)
    draw = ImageDraw.Draw(image)
    peaks = [np.abs(part).max() for part in np.array_split(x, 80)]
    for i, peak in enumerate(peaks):
        half = max(4, 130*peak/max(peaks))
        draw.rounded_rectangle((24+i*13.4, 160-half, 31+i*13.4, 160+half), 3, fill="#"+color)
    image.save(path)


def assets():
    WORK.mkdir(parents=True, exist_ok=True)
    for i, member in enumerate(TEAM):
        picture = avatar(member, 480, 0, False)
        mask = Image.new("L", picture.size, 0)
        ImageDraw.Draw(mask).ellipse((7, 7, 473, 473), fill=255)
        picture.putalpha(mask)
        picture.save(WORK/f"avatar-{i}.png")
    for name, color in (("A", MINT), ("B", "F0B98D"), ("A_in_B", "F0B98D")):
        # A short clip with a still waveform plays in every PowerPoint version, unlike bare WAV files.
        waveform(VOICE/f"{name}.wav", WORK/f"{name}.png", color)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "5", "-i", str(WORK/f"{name}.png"), "-i", str(VOICE/f"{name}.wav"),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", "-af", "apad=pad_dur=0.4",
                        "-t", f"{sf.info(VOICE/f'{name}.wav').duration+.4:.2f}", str(WORK/f"{name}.mp4")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", "3", "-i", str(VIDEO), "-frames:v", "1", "-vf", "scale=1280:-1", str(WORK/"poster.png")], check=True)


def clip(page, name, x, y, w, h):
    page.slide.shapes.add_movie(str(WORK/f"{name}.mp4"), Pt(x), Pt(y), Pt(w), Pt(h), poster_frame_image=str(WORK/f"{name}.png"), mime_type="video/mp4")


def title(p):
    p.text(54, 44, 700, 22, "SAMSUNG INNOVATION CAMPUS  /  AI HACKATHON  /  ROUND 2", 14, MINT, True)
    p.text(50, 92, 860, 100, "RoomProof", 80, PAPER, True)
    p.text(54, 198, 860, 40, "When the room changes the words", 32, MINT, True)
    for i in range(84):
        height = 46*(.96**i)*(.45+.55*abs(math.cos(i*1.7)))
        p.box(55+10*i, 300-height, 5, 2*height, MINT)
    for i, member in enumerate(TEAM):
        p.picture(WORK/f"avatar-{i}.png", 54+290*i, 372, 74)
        p.text(140+290*i, 372, 190, 74, member[0], 19, PAPER, True, middle=True)
    p.text(54, 474, 860, 24, "Team Abhimanyu  /  Christ (Deemed to be University), Bangalore Kengeri Campus", 15, MINT)


def hook(p):
    p.head("A teacher gives one clear instruction", "The student has lost the deadline, and the caption gives no warning.")
    p.box(48, 128, 864, 118, TEAL, MSO_SHAPE.ROUNDED_RECTANGLE)
    p.text(72, 142, 800, 20, "WHAT WAS SAID", 14, MINT, True)
    p.text(72, 168, 816, 70, "Do not submit the assignment after five PM.", 32, WHITE, True)
    p.arrow(72, 256, 36, 34, GOLD, MSO_SHAPE.DOWN_ARROW)
    p.text(122, 262, 500, 24, "the same words in an echoey room", 16, MUTED)
    p.box(48, 300, 864, 118, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, GOLD)
    p.text(72, 314, 800, 20, "WHAT THE CAPTION SHOWED", 14, GOLD, True)
    p.text(72, 340, 816, 70, "Do not submit the assign an after fire clee air", 32, GOLD, True)
    p.text(48, 432, 864, 24, "Real output from our app. Wav2Vec2 captions, one synthetic recording, room echo estimated from a measured room.", 14, MUTED)


def matters(p):
    p.head("Captions only help if the room lets them", "As the echo grows, captions fail the people who depend on them.")
    p.text(48, 120, 380, 110, "+42", 104, GOLD, True)
    p.text(48, 246, 330, 90, "more word errors per 100 words when speech moves to an echoier room", 20, INK, True)
    p.text(48, 350, 330, 90, "Average of 50 test swaps.\n95% interval: 35.5 to 48.7.", 15, MUTED)
    for i, (head, body) in enumerate([("Deaf and hard-of-hearing students", "Captions may be their main way to follow a lecture."),
                                      ("Second-language listeners", "They read along to catch fast or unfamiliar words."),
                                      ("Everyone in a large hall", "Hard walls and high ceilings create long echoes.")]):
        p.card(410, 124+112*i, 502, 98, head, body)


def hear(p):
    p.head("Hear it yourself", "Same sentence, same voice. Only the room changed.")
    for i, (name, label, note) in enumerate([("A", "1. The instruction", "Almost no echo"),
                                             ("B", "2. A large, echoey room", "Another speaker, echo from a real room"),
                                             ("A_in_B", "3. The instruction in that room", "Made by RoomProof")]):
        x = 48+294*i
        p.text(x, 132, 276, 26, label, 18, TEAL, True)
        clip(p, name, x, 168, 276, 79*276/276+0)
        p.text(x, 258, 276, 22, note, 15, MUTED)
    p.box(48, 306, 864, 140, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, PALE)
    p.text(72, 322, 380, 24, "How long the echo lasts", 18, INK, True)
    p.text(72, 358, 240, 64, "1.04 s", 50, TEAL, True)
    p.text(72, 418, 260, 20, "our AI's estimate, from sound alone", 14, MUTED)
    p.text(380, 358, 240, 64, "1.06 s", 50, INK, True)
    p.text(380, 418, 260, 20, "measured in the real room", 14, MUTED)
    p.text(660, 350, 230, 80, "Click each picture to play it.", 18, GOLD, True)


def idea(p):
    p.head("Our idea: a mixing desk for speech", "Move one slider, keep the others still, and measure what changes.")
    for i, (head, body, level, color) in enumerate([("Words", "what is said", .7, INK), ("Speaker", "who says it", .45, INK),
                                                    ("Prosody", "the melody of speech", .6, INK), ("Room", "where it is said", .25, GOLD)]):
        x = 48+222*i
        p.box(x, 126, 198, 322, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, GOLD if i == 3 else PALE)
        p.box(x+96, 148, 6, 190, PALE)
        p.box(x+70, 148+190*(1-level)-13, 58, 26, color, MSO_SHAPE.ROUNDED_RECTANGLE)
        p.text(x, 356, 198, 28, head, 23, color if i == 3 else TEAL, True, "center")
        p.text(x, 390, 198, 24, body, 16, MUTED, align="center")
    p.text(714, 420, 198, 20, "our own AI model", 14, GOLD, True, "center")


def architecture(p):
    p.head("How the pieces fit together", "Existing AI handles the voice. The AI we built and trained handles the room.")
    p.card(48, 226, 168, 104, "Recordings", "A and B", size=18)
    p.arrow(224, 266)
    p.box(264, 128, 330, 142, INK, MSO_SHAPE.ROUNDED_RECTANGLE)
    p.text(284, 142, 290, 20, "ALREADY EXISTS, UNCHANGED", 13, MINT, True)
    p.text(284, 166, 290, 100, "FACodec V2\nWords, speaker, prosody\nWORLD\nPitch of the voice", 17, WHITE)
    p.box(264, 288, 330, 142, GOLD, MSO_SHAPE.ROUNDED_RECTANGLE)
    p.text(284, 302, 290, 20, "BUILT AND TRAINED BY US", 13, WHITE, True)
    p.text(284, 326, 290, 100, "Room encoder\nHow long is the echo?\nHow strong is the echo?", 20, WHITE, True)
    p.arrow(602, 266)
    p.card(642, 128, 270, 90, "Swap one factor", "Keep the other three", size=17)
    p.arrow(762, 222, 30, 24, shape=MSO_SHAPE.DOWN_ARROW)
    p.card(642, 250, 270, 84, "Create new speech", "A's sentence in B's room", size=17)
    p.arrow(762, 338, 30, 24, shape=MSO_SHAPE.DOWN_ARROW)
    p.card(642, 366, 270, 84, "Check everything", "Captions, voice and echo", size=17)


def encoder(p):
    p.head("Two numbers describe the echo", "Clap in a hall: how long it rings, and how loud the ringing is.")
    for x, head, body, span, strength in ((48, "Decay time", "How long the echo lasts", .94, 1), (492, "Wet mix", "How much of the sound is echo", .9, .45)):
        p.box(x, 122, 420, 168, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, PALE)
        p.text(x+20, 134, 380, 26, head, 22, TEAL, True)
        p.text(x+20, 164, 380, 22, body, 16, MUTED)
        for i in range(36):
            height = 78*(span**i)*(strength if i else 1)
            p.box(x+22+10.4*i, 276-height, 6, max(height, 2), TEAL if i == 0 else GOLD)
    for i, (head, body) in enumerate([("Listen", "Turn sound into a picture of 80 pitch bands"), ("Find patterns", "Four convolution layers look for echo trails"),
                                      ("Summarize", "Average and spread across the recording"), ("Answer", "Decay time and wet mix")]):
        x = 48+222*i
        p.box(x, 312, 198, 112, TEAL if i == 3 else INK, MSO_SHAPE.ROUNDED_RECTANGLE)
        p.text(x+14, 324, 172, 26, head, 19, WHITE, True)
        p.text(x+14, 354, 172, 66, body, 15, WHITE)
        if i < 3:
            p.arrow(x+200, 358, 20, 18, GOLD)
    p.text(48, 440, 864, 24, "A compact CNN with 454,722 parameters, trained from scratch in PyTorch. Large language models have billions.", 15, MUTED)


def learning(p):
    p.head("It learns like a cook: guess, make, compare", "Nobody tells the AI the right answer. It learns by rebuilding what it heard.")
    for i, (head, cook, body) in enumerate([("1  Listen", "Taste a dish", "Hear speech in a simulated room"), ("2  Guess", "Guess the recipe", "Estimate the two echo numbers"),
                                            ("3  Rebuild", "Cook it yourself", "Add that echo to the clean speech"), ("4  Compare", "Taste both", "The difference teaches the AI")]):
        x = 48+222*i
        p.box(x, 130, 198, 206, INK, MSO_SHAPE.ROUNDED_RECTANGLE)
        p.text(x+16, 146, 170, 28, head, 22, MINT, True)
        p.text(x+16, 190, 170, 46, cook, 18, "F0B98D", True)
        p.text(x+16, 244, 170, 80, body, 17, WHITE)
        if i < 3:
            p.arrow(x+200, 222, 20, 20, GOLD)
    p.arrow(64, 344, 832, 22, GOLD, MSO_SHAPE.LEFT_ARROW)
    p.text(48, 370, 864, 22, "repeat 500 times", 15, GOLD, True, "center")
    for i, (number, label) in enumerate([("10 hours", "of training speech"), ("25 minutes", "to train three models"), ("0", "GPUs needed")]):
        p.text(48+296*i, 400, 290, 36, number, 28, TEAL, True)
        p.text(48+296*i, 438, 290, 22, label, 15, MUTED)


def code(p):
    p.head("The real training code", "Four lines do the four steps. The true room values never enter the loss.")
    for i, (step, line, meaning) in enumerate([
            ("1", "y=render(x,room,excitation)", "Put clean speech x into a random room"),
            ("2", "p,q=net(torch.cat([y,render(z,room,excitation)])).chunk(2)", "Estimate that room from two different sentences"),
            ("3", "pred=render(x,p,excitation)", "Rebuild the sound from the estimate"),
            ("4", "loss=spectral(pred,y)", "Compare the two sounds")]):
        y = 124+80*i
        p.box(48, y, 864, 70, INK, MSO_SHAPE.ROUNDED_RECTANGLE)
        p.box(62, y+16, 38, 38, GOLD, MSO_SHAPE.OVAL)
        p.text(62, y+16, 38, 38, step, 19, WHITE, True, "center", True)
        p.text(118, y+10, 780, 24, line, 17, MINT, True, font="Courier New")
        p.text(118, y+38, 780, 24, meaning, 17, WHITE)
    p.text(48, 448, 864, 22, "From fit() in experiment.py. Later steps add more sound comparisons and two small stabilizing terms.", 14, MUTED)


def app(p):
    p.head("A working app anyone can try", "Load two recordings, press one button, and hear and read the result.")
    image = Image.open(SHOTS/"generated.png").convert("RGB")
    image.crop((130, 20, 1610, 1000)).save(WORK/"app.png")
    p.picture(WORK/"app.png", 48, 122, 510)
    for i, (head, body) in enumerate([("Hear it", "Play the sentence in its new room"), ("Read it", "Compare transcripts before and after"),
                                      ("Measure it", "See echo, word errors and voice similarity"), ("Test it", "Try many rooms in the caption lab")]):
        y = 122+86*i
        p.box(582, y+6, 40, 40, TEAL, MSO_SHAPE.OVAL)
        p.text(582, y+6, 40, 40, str(i+1), 19, WHITE, True, "center", True)
        p.text(636, y, 276, 26, head, 20, INK, True)
        p.text(636, y+28, 276, 44, body, 16, MUTED)


def demo(p):
    p.head("See it in action", "Our avatars walk through the full demo in two and a half minutes.")
    p.slide.shapes.add_movie(str(VIDEO), Pt(190), Pt(116), Pt(580), Pt(326), poster_frame_image=str(WORK/"poster.png"), mime_type="video/mp4")
    p.text(48, 448, 864, 22, "Click to play. For privacy, the video uses AI-generated avatars and voices instead of our own.", 14, MUTED, align="center")


def twist(p):
    p.head("Then our first model failed", "We had trained it on speech that always ended in silence. Real speech often does not.")
    p.text(48, 120, 380, 24, "Average error in echo length", 17, MUTED, True)
    for y, name, value, color in ((152, "Our goal", .150, TEAL), (206, "First model", .214, GOLD)):
        p.text(48, y+8, 120, 26, name, 18, INK, True)
        p.box(170, y, value*1000, 40, color)
        p.text(170+value*1000+10, y+6, 90, 28, f"{value:.3f} s", 19, color, True)
    p.text(48, 264, 380, 100, "We could have hidden this.\nInstead, we looked for the cause.", 21, INK, True)
    p.card(48, 344, 400, 112, "The clue", "On clips without the silent ending, its guesses ran about 0.2 s too long.", size=17)
    for y, head, silent in ((120, "Training clips: speech, then silence", True), (296, "Real recordings: speech often runs to the end", False)):
        p.box(486, y, 426, 160, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, PALE)
        p.text(506, y+14, 390, 24, head, 17, GOLD if silent else TEAL, True)
        for i in range(38):
            height = 42*(.35+.65*abs(math.sin(i*.9)*math.cos(i*.37)))
            if silent and i > 27:
                height = 42*.4*.6**(i-28)+1
            p.box(506+10.2*i, y+98-height, 6, 2*height, (GOLD if silent and i > 27 else INK))


def results(p):
    p.head("We fixed the cause, and the error halved", "On recordings neither model had heard, the error fell by more than half.")
    scale = 1500
    for y, head, old, new in ((122, "Simulated rooms, 100 pairs", .199, .094), (272, "Real measured rooms, 75 rooms", .243, .086)):
        p.text(48, y, 560, 24, head, 18, TEAL, True)
        for k, (name, value, color) in enumerate((("Before", old, GOLD), ("After", new, TEAL))):
            p.text(48, y+38+44*k, 80, 26, name, 17, INK, True)
            p.box(130, y+32+44*k, value*scale, 34, color)
            p.text(138+value*scale, y+36+44*k, 100, 26, f"{value:.3f} s", 18, color, True)
    p.box(130+.15*scale, 148, 2, 262, INK)
    p.text(130+.15*scale-60, 414, 122, 20, "goal 0.150 s", 14, INK, True, "center")
    p.card(640, 122, 272, 300, "A fair test", "Rules written first\n\nModel frozen before testing\n\n100 unused recording pairs\n\nBoth models heard the same clips\n\nRun only once", size=16)
    p.text(48, 444, 864, 22, "Average error in echo length. Measured rooms from 0.2 to 1.8 s.", 14, MUTED)


def proof(p):
    p.head("The estimates follow the truth", "The closer a dot is to the line, the better the guess.")
    p.picture(FIGURES/"decay_estimates.png", 48, 118, h=346)
    p.card(530, 122, 382, 96, "Each dot is one recording", "Across: the true echo length.\nUp: our estimate.", size=16)
    p.card(530, 232, 382, 96, "Orange means a real room", "The model trained only on simulated rooms, yet it works on real ones.", size=16)
    p.card(530, 342, 382, 114, "Where it stops working", "Three rooms with very long echoes are not shown. There the error was 3.9 s.", accent=GOLD, size=16)


def limits(p):
    p.head("What does not work yet", "We publish our misses, so you can trust our wins.")
    for i, (head, number, body) in enumerate([
            ("Echo strength", "0.037 to 0.052", "This error rose slightly. We had allowed 0.010, and it rose 0.015."),
            ("Caption match", "6.4 points", "Extra word errors against the true room. Our limit was 3."),
            ("Changing the voice", "0.37 of 1", "The new voice only partly resembles the target speaker."),
            ("Clean separation", "Partial", "The word and melody codes still reveal who is speaking.")]):
        y = 122+86*i
        p.box(48, y, 864, 76, WHITE, MSO_SHAPE.ROUNDED_RECTANGLE, PALE)
        p.text(68, y, 250, 76, head, 19, INK, True, middle=True)
        p.text(324, y, 190, 76, number, 23, GOLD, True, middle=True)
        p.text(524, y, 372, 76, body, 16, MUTED, middle=True)


def future(p):
    p.head("Where this can go", "Test captions against the room before a student depends on them.")
    p.text(48, 120, 864, 26, "WHAT WORKS TODAY", 15, TEAL, True)
    for i, (head, body) in enumerate([("Estimate a room", "From speech alone, no equipment"), ("Preview its effect", "Hear and read speech in that room"), ("Compare captions", "Check negation, numbers and keywords")]):
        p.card(48+296*i, 146, 272, 116, head, body, size=16)
    p.text(48, 290, 864, 26, "WHAT WE PLAN NEXT", 15, GOLD, True)
    for i, (head, body) in enumerate([("Classroom study", "Test with volunteers. Not done yet."), ("Room check", "Warn when a room may harm captions"), ("Longer echoes", "Extend the model to very large halls")]):
        p.card(48+296*i, 316, 272, 116, head, body, accent=GOLD, size=16)


def closing(p):
    p.text(48, 44, 864, 50, "Three things to remember", 38, PAPER, True)
    for i, (head, body) in enumerate([("Rooms change words", "Moving speech to an echoier room added 42 word errors per 100 words."),
                                      ("Our AI hears the room", "Its error fell from 0.199 to 0.094 seconds on unused recordings."),
                                      ("We show our work", "Code, model, results and misses are all public.")]):
        y = 122+84*i
        p.box(48, y, 54, 54, MINT, MSO_SHAPE.OVAL)
        p.text(48, y, 54, 54, str(i+1), 25, INK, True, "center", True)
        p.text(124, y-3, 780, 30, head, 24, MINT, True)
        p.text(124, y+28, 780, 28, body, 18, PAPER)
    for i, member in enumerate(TEAM):
        p.picture(WORK/f"avatar-{i}.png", 48+230*i, 392, 60)
        p.text(116+230*i, 392, 160, 60, member[0], 15, PAPER, True, middle=True)
    p.text(48, 476, 864, 28, "Thank you. Questions?     "+REPO, 18, MINT, True)


def backup_directions(p):
    p.head("Backup: echo works in both directions", "Add echo and errors rise. Remove echo and they fall by a similar amount.")
    p.text(48, 122, 864, 24, "Change in word error rate, percentage points, 50 pairs per direction", 17, MUTED)
    p.box(480, 168, 2, 190, MUTED)
    for y, value, head, interval, color in ((184, 42.1, "More echo", "+35.5 to +48.7", GOLD), (280, -44.5, "Less echo", "-50.4 to -38.6", TEAL)):
        p.box(481+min(0, value*8), y, abs(value)*8, 58, color)
        p.text(481+min(0, value*8), y, abs(value)*8, 58, f"{value:+.1f}", 26, WHITE, True, "center", True)
        x = 130 if value > 0 else 510
        p.text(x, y+4, 330, 26, head, 20, INK, True)
        p.text(x, y+32, 330, 22, "95% interval  "+interval, 15, MUTED)
    p.text(48, 392, 864, 60, "Averaging the two directions gives almost zero, which would hide the effect. That is why we report them separately.", 18)


def backup_scores(p):
    p.head("Backup: voice and pitch scores", "Compared in the same room, the speaker's voice is almost perfectly kept.")
    p.text(48, 116, 864, 46, "Both original scores missed our 0.85 target. We defined the extra measures after the final test, so we report both.", 17, GOLD, True)
    rows = [("Measure", "Score", "95% interval", "Control"),
            ("Original: voice against dry speech", "0.782", "0.759 to 0.805", ""), ("Original: pitch against the donor", "0.424", "0.370 to 0.475", ""),
            ("Extra: voice, both in the same room", "0.983", "0.978 to 0.987", "0.102, other speaker"),
            ("Extra: pitch over time, before echo", "0.951", "0.933 to 0.965", "0.162, no swap"), ("Extra: pitch over time, after echo", "0.759", "0.712 to 0.801", "0.163, no swap")]
    for i, row in enumerate(rows):
        y = 172+38*i
        p.box(48, y, 864, 36, INK if i == 0 else WHITE)
        for x, w, value in zip((62, 410, 520, 690), (340, 100, 160, 215), row):
            p.text(x, y, w, 36, value, 15, WHITE if i == 0 else INK, i == 0 or x == 410, middle=True)
    p.text(48, 410, 864, 60, "Extra pitch scores count only moments voiced in both recordings: 87% before echo, 64% after. Changing into the donor's voice stays weak at 0.372.", 15, MUTED)


def backup_leakage(p):
    p.head("Backup: who is speaking?", "On validation, our room model says almost nothing about who is speaking.")
    p.text(48, 122, 864, 24, "How often a simple classifier names the right speaker out of 24, on validation", 17, MUTED)
    for i, (name, value, color) in enumerate((("Speaker", 93.8, INK), ("Prosody", 55.8, GOLD), ("Words", 37.5, GOLD), ("Room (ours)", 5.0, TEAL))):
        y = 166+58*i
        p.text(48, y+6, 140, 28, name, 18, INK, True)
        p.box(196, y, 600, 40, PALE)
        p.box(196, y, value*6, 40, color)
        p.text(810, y+6, 100, 28, f"{value:.1f}%", 20, INK, True)
    p.box(196+4.2*6, 156, 2, 240, INK)
    p.text(48, 408, 864, 60, "The line marks guessing, 4.2%. The words and prosody codes come from FACodec, which we left unchanged, so they still carry the speaker.", 16, MUTED)


def backup_run(p):
    p.head("Backup: run it, and the tools we used", "Everything needed to check our work is in one public repository.")
    p.box(48, 122, 500, 190, INK, MSO_SHAPE.ROUNDED_RECTANGLE)
    for i, line in enumerate(("pip install -r requirements.txt", "python setup_data.py", "python -m unittest discover -s tests", "python app.py")):
        p.text(68, 142+40*i, 470, 26, line, 17, MINT, True, font="Courier New")
    p.card(572, 122, 340, 190, "In the repository", "Trained model and app\n29 automated tests\nFive notebooks\nResults and limitations", size=17)
    p.card(48, 330, 864, 126, "How we used AI tools", "Claude Code, Codex and ChatGPT helped extensively with code, experiments and documents, under our direction. Details are in docs/Tools_and_AI_Usage.md.", size=17)


# title for the notes document, presenter, drawing function, spoken script
SLIDES = [
    ("Title", 0, title, "Good morning. We are Team Abhimanyu. I'm Karthick, and with me are Prasanna and Viswakowsik. Our project, RoomProof, asks a simple question: what happens to your words when the room changes?"),
    ("The hook", 0, hook, "Imagine a teacher says: do not submit the assignment after five PM. [Pause. Let the jury read the caption.] This is what the caption showed in an echoey room. The deadline is gone. This is real output from our app. To be fair, a stronger model, Whisper, still got this sentence right. Many caption tools are not that strong."),
    ("Why it matters", 0, matters, "This is not one unlucky sentence. In fifty test swaps into an echoier room, captions made 42 more word errors per 100 words. People who depend on captions cannot simply ask the room to be quiet."),
    ("Hear it", 0, hear, "Let's listen. [Play 1.] That is our instruction. [Play 2.] This is a different speaker in a large room, with an echo measured in a real room. [Play 3.] And this is our instruction moved into that room. Our AI estimated the echo from sound alone: 1.04 seconds. The real value is 1.06."),
    ("The idea", 0, idea, "Think of speech as a mixing desk with four sliders: the words, the speaker, the melody, and the room. Normally they are all mixed together. RoomProof lets us move one slider and ask what happened to the rest. Prasanna will show you how we built it."),
    ("Architecture", 1, architecture, "Thank you, Karthick. I'm Prasanna. Two recordings go in. An existing model, FACodec, separates the words, the speaker and the melody. We did not change it. The orange box is ours: a room encoder we built and trained from scratch. We then swap one factor, create new speech, and check the captions, the voice and the echo."),
    ("The room encoder", 1, encoder, "Clap your hands in a hall. You notice two things: how long it rings, and how loud the ringing is. Those are the two numbers our model estimates, decay time and wet mix. It turns sound into a picture, looks for echo trails, and gives its answer. It is a small model, under half a million parameters."),
    ("How it learns", 1, learning, "How does it learn without being told the answer? Think of a cook. You taste a dish, guess the recipe, cook it yourself, and compare. Our model hears speech in a simulated room, guesses the echo, rebuilds the sound, and learns from the difference. In training it does have the clean speech for the rebuilding step. In use, it only needs the recording."),
    ("The code", 1, code, "These are four real lines from our training code, one for each step. Look at the last line: we compare sounds, not room values. That is what makes it self-supervised."),
    ("The app", 1, app, "This is the working app. You load two recordings, choose what to swap, and press one button. You can hear it, read it, and measure it. It runs on an ordinary computer without a graphics card."),
    ("Demo video", 1, demo, "[Play the video if time allows, or open the app live.] If time is short, skip this slide: the jury has already heard the key example. Viswakowsik will now tell you about our results."),
    ("The setback", 2, twist, "I'm Viswakowsik. Here is the honest part. Our first model missed its target. Instead of hiding that, we investigated. Every training clip ended in silence, so the model could always hear the echo fade. Real recordings often stop while someone is still speaking. That made its guesses about 0.2 seconds too long."),
    ("The result", 2, results, "We fixed the training clips and used a wider range of rooms. Then we tested both models on 100 pairs of recordings neither had heard. We wrote the rules first, froze the model, and ran the test once. The error fell by more than half in simulated rooms, and even further with echoes measured in real rooms."),
    ("The evidence", 2, proof, "Each dot is one recording. If our guess were perfect, every dot would sit on the line. The orange dots use real measured rooms, although the model trained only on simulated ones. Very long echoes still fail: in three rooms beyond this range the error was almost four seconds."),
    ("Limits", 2, limits, "We also want to show you what does not work yet. The echo strength estimate got slightly worse. Our estimated rooms still add word errors compared with the true room. Turning one speaker into another is weak. And the parts are not perfectly separated."),
    ("What comes next", 2, future, "Today, RoomProof can estimate a room from speech, preview its effect, and compare captions. Next, we want to test it with real volunteers in classrooms. We have not done that yet. The goal is simple: check the room before someone depends on the captions."),
    ("Closing", 2, closing, "Three things to remember. Rooms change words. Our AI can hear the room. And we show our work, including our misses. Thank you. We would love your questions."),
    ("Backup: both directions", 2, backup_directions, "Use if asked why we report two directions. Half of the swaps add echo and half remove it, so the overall average is close to zero and would hide the effect."),
    ("Backup: voice and pitch", 1, backup_scores, "Use if asked about speaker or pitch scores. The original scores compare echoey output with dry speech. Even the real speaker in the true room reached only about 0.81 that way on validation. We added fairer measures after the final test and label them as extra."),
    ("Backup: leakage", 1, backup_leakage, "Use if asked whether the four parts are independent. They are not fully independent. In the final test our room features still carried some gender information: 63% against 50% chance."),
    ("Backup: tools", 0, backup_run, "Use if asked how to reproduce the work or how we used AI. Answer openly: AI assistants helped extensively, and the AI usage page explains where."),
]
NOTES = [(name, f"{TEAM[speaker][0]}: {notes}") for name, speaker, _, notes in SLIDES]


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    assets()
    deck = Presentation()
    deck.slide_width, deck.slide_height = Pt(960), Pt(540)
    info = deck.core_properties
    info.author = info.last_modified_by = "Team Abhimanyu"
    info.title = "RoomProof, Samsung Innovation Campus Round 2"
    for (_, speaker, draw, _), (_, notes) in zip(SLIDES, NOTES):
        page = Page(deck, speaker, draw in (title, closing))
        draw(page)
        page.slide.notes_slide.notes_text_frame.text = notes
        fade = parse_xml('<p:transition xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" spd="med"><p:fade/></p:transition>')
        timing = page.slide._element.find("{http://schemas.openxmlformats.org/presentationml/2006/main}timing")
        if timing is None:
            page.slide._element.append(fade)
        else:
            timing.addprevious(fade)
    path = (out/"RoomProof_Round2.pptx").resolve()
    deck.save(path)
    export = ("$p=New-Object -ComObject PowerPoint.Application; $d=$p.Presentations.Open('{0}',-1,0,0); $d.SaveAs('{1}',32); "
              "$d.Close(); if ($p.Presentations.Count -eq 0) {{ $p.Quit() }}").format(path, path.with_suffix(".pdf"))
    subprocess.run(["powershell", "-NoProfile", "-Command", export], check=True)


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path("reports/round2-final2"))
