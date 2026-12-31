"""Build editable jury slides and their PDF from the same final evidence."""
import math
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas


INK = "102436"
TEAL = "087472"
PAPER = "F2F7F7"
MUTED = "40596A"
PALE = "DDEDEA"
GOLD = "AC4E1E"


class Page:
    """Draw editable shapes and their PDF equivalents in 960 x 540 points."""

    def __init__(self, slide, pdf):
        self.slide = slide
        self.pdf = pdf

    def rect(self, x, y, w, h, color):
        shape = self.slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Pt(x), Pt(y), Pt(w), Pt(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor.from_string(color)
        shape.line.fill.background()
        shape.shadow.inherit = False
        self.pdf.setFillColor("#" + color)
        self.pdf.rect(x, 540 - y - h, w, h, stroke=0, fill=1)

    def text(self, x, y, value, size=18, color=INK, bold=False, code=False):
        face = "Courier-Bold" if code else "Helvetica-Bold" if bold else "Helvetica"
        width = stringWidth(value, face, size)
        if x + width > 949 or y + size > 535:
            raise ValueError(f"Text outside slide: {value}")
        box = self.slide.shapes.add_textbox(Pt(x), Pt(y), Pt(width + 10), Pt(size * 1.4))
        frame = box.text_frame
        frame.margin_top = frame.margin_left = frame.margin_right = frame.margin_bottom = 0
        frame.word_wrap = False
        frame.text = value
        font = frame.paragraphs[0].font
        font.name, font.size, font.bold = "Courier New" if code else "Arial", Pt(size), bold or code
        font.color.rgb = RGBColor.from_string(color)
        self.pdf.setFillColor("#" + color)
        self.pdf.setFont(face, size)
        self.pdf.drawString(x, 540 - y - size, value)

    def header(self, section, title):
        self.text(48, 31, "ROOMPROOF    /    " + section, 14, TEAL, True)
        self.text(48, 75, title, 34, INK, True)
        self.rect(48, 134, 864, 2, PALE)

    def crop(self, name, box, x, y, width):
        path = Path("runs/demo-voice/shots") / (name + ".png")
        if not path.exists():
            raise FileNotFoundError(f"Missing dashboard capture: {path}")
        with Image.open(path) as image:
            clip = image.crop(box)
        stream = BytesIO()
        clip.save(stream, format="PNG")
        height = width * clip.height / clip.width
        stream.seek(0)
        self.slide.shapes.add_picture(stream, Pt(x), Pt(y), Pt(width), Pt(height))
        self.pdf.drawImage(ImageReader(stream), x, 540 - y - height, width, height)

    def row(self, y, label, detail):
        self.rect(48, y, 5, 43, TEAL)
        self.text(68, y + 7, label, 20, TEAL, True)
        self.text(312, y + 7, detail, 19)


def visual_slide(page, index):
    text, rect = page.text, page.rect
    if index == 1:
        rect(0, 0, 960, 540, INK)
        text(54, 47, "SAMSUNG INNOVATION CAMPUS    /    ROUND 2", 15, "79DDCA", True)
        text(50, 115, "RoomProof", 82, PAPER, True)
        text(55, 235, "How does a room change what captions say?", 29, PAPER)
        for i in range(84):
            height = 72 * (0.96 ** i) * (0.45 + 0.55 * abs(math.cos(i * 1.7)))
            rect(55 + 10 * i, 361 - height, 5, 2 * height, "79DDCA")
        text(55, 442, "Team Abhimanyu", 21, PAPER, True)
        text(55, 474, "Karthick Raja K    /    Prasanna R D    /    Viswakowsik K", 17, PAPER)
        text(55, 501, "Christ (Deemed to be University), Bangalore Kengeri Campus", 15, "79DDCA")
    elif index == 2:
        page.header("RESEARCH QUESTION", "Can we change one speech factor at a time?")
        page.row(183, "Source A", "Choose a recording and keep its words and voice.")
        page.row(263, "Donor B", "Estimate the second recording's room acoustics.")
        page.row(343, "Room swap", "Apply those acoustics to A and compare with a control.")
        text(48, 445, "Did the room change? Did the words and speaker survive?", 23, TEAL, True)
    elif index == 3:
        page.header("CLASSROOM EXAMPLE", "One missing word reverses the instruction")
        for y, label, words, color in [
            (166, "Spoken instruction", "Do not submit the assignment after 5 PM.", TEAL),
            (300, "Illustrative caption with an omission", "Do submit the assignment after 5 PM.", GOLD),
        ]:
            text(50, y, label, 17, color, True)
            text(50, y + 35, words, 32, INK, True)
        rect(50, 425, 860, 2, PALE)
        text(50, 450, "The caption lab checks negation, numbers, deadlines and keywords.", 20)
    elif index == 4:
        page.header("REPRESENTATIONS", "Four views of one recording")
        for i, (code, label, detail) in enumerate([
            ("Zsem", "Words", "Content tokens encode what was said."),
            ("Zspk", "Speaker", "A voice vector represents who spoke."),
            ("Zstyle", "Prosody", "Prosody tokens and a separate pitch contour."),
            ("Zbg", "Room", "Decay time and the fraction of reflected sound."),
        ]):
            y = 165 + 81 * i
            rect(48, y, 118, 55, INK)
            text(62, y + 13, code, 22, PAPER, True)
            text(193, y + 13, label, 22, TEAL, True)
            text(360, y + 16, detail, 19)
    elif index == 5:
        page.header("SYSTEM ARCHITECTURE", "From two recordings to one controlled swap")
        for y, title, output in [(166, "Frozen FACodec V2", "Content, speaker and prosody"),
                                 (265, "WORLD", "Voiced pitch contour"),
                                 (364, "Custom CNN", "Decay time and wet mix")]:
            rect(260, y, 325, 80, TEAL if y == 364 else INK)
            text(277, y + 11, title, 19, PAPER, True)
            text(277, y + 42, output, 16, PAPER)
            rect(223, y + 39, 37, 2, MUTED)
            rect(585, y + 39, 37, 2, MUTED)
        for x in (222, 622):
            rect(x, 205, 2, 200, MUTED)
        for x, width, title, detail in [(48, 160, "Audio A + B", "Mono, 16 kHz"),
                                        (652, 260, "Swap one factor", "Decode or render speech")]:
            rect(x, 259, width, 92, PALE)
            text(x + 12, 276, title, 20, TEAL, True)
            text(x + 12, 310, detail, 16)
        rect(208, 304, 15, 2, MUTED)
        rect(622, 304, 30, 2, MUTED)
        rect(780, 351, 2, 35, MUTED)
        rect(652, 386, 260, 58, INK)
        text(664, 404, "Playback and scoring", 18, PAPER, True)
        text(48, 480, "The custom encoder predicts room parameters from the input waveform.", 17, MUTED)
    elif index == 6:
        page.header("FINAL-1    /    CNN 37", "Why the first model missed the decay target")
        text(48, 168, "Simulated decay error", 19, MUTED, True)
        for y, name, value, color in [(225, "Target", 0.150, TEAL), (295, "Final-1", 0.214, GOLD)]:
            text(48, y, name, 20, INK, True)
            rect(170, y, value * 2230, 29, color)
            text(185 + value * 2230, y - 2, f"{value:.3f} s", 22, color, True)
        text(48, 353, "Final-1 95% interval    0.195 to 0.232 s", 16, MUTED)
        text(48, 414, "Training clips ended in silence.", 25, INK, True)
        text(48, 458, "Removing that silence during validation exposed an upward bias.", 20)
    elif index == 7:
        page.header("VALIDATION", "Train on more realistic endings")
        text(48, 186, "We mixed natural and silent", 20)
        text(48, 216, "endings and widened the", 20)
        text(48, 246, "range of simulated rooms.", 20)
        text(48, 326, "Selected on validation", 17, TEAL, True)
        text(48, 362, "CNN seed 23", 29, INK, True)
    elif index == 8:
        page.header("FINAL-2    /    PAIRED EVALUATION", "Both models heard the same new recordings")
        for x, number, label in [(48, "100", "unused pairs"), (325, "400", "factor swaps"), (605, "87.5%", "moved toward the donor")]:
            text(x, 184, number, 54, TEAL, True)
            text(x, 260, label, 20, INK, True)
        rect(48, 329, 864, 2, PALE)
        text(48, 367, "95% interval    84.25% to 90.5%", 22, INK, True)
        text(48, 416, "The encoder also judged room movement. We checked the applied filter separately.", 18)
        text(48, 455, "Filter decay error    0.095 s   [0.078, 0.113]", 18, MUTED)
    elif index == 9:
        page.header("LIVE DEMO", "Keep A's speech and apply B's room")
        text(48, 160, "Play both clips, then select room transfer.", 21, TEAL, True)
        page.crop("pair", (140, 180, 1600, 475), 48, 211, 864)
        text(48, 420, "Listen for the echo and compare the input and output transcripts.", 20)
        text(48, 464, "Existing echoes remain in the source. Use dry speech for A.", 16, MUTED)
    elif index == 10:
        page.header("FINAL-2    /    50 PAIRS PER DIRECTION", "Echo changes caption errors in both directions")
        text(48, 158, "Change in word error rate, percentage points", 19, MUTED)
        rect(480, 212, 2, 173, MUTED)
        for y, value, title, interval, color in [
            (226, 42.1, "More reverberation", "+35.5 to +48.7", GOLD),
            (319, -44.5, "Less reverberation", "-50.4 to -38.6", TEAL),
        ]:
            rect(481 + min(0, value * 8), y, abs(value) * 8, 49, color)
            text(500 if value > 0 else 386, y + 8, f"{value:+.1f}", 24, PAPER, True)
            x = 115 if value > 0 else 517
            text(x, y - 4, title, 20, INK, True)
            text(x, y + 25, "95% interval    " + interval, 16, MUTED)
        text(476, 388, "0", 16, MUTED)
        text(48, 451, "A pooled average hides the large changes in opposite directions.", 21)
    elif index == 11:
        page.header("VALIDATION    /    24 SPEAKERS", "Content and prosody reveal speaker identity")
        text(48, 156, "Speaker identification by representation, balanced accuracy", 19, MUTED)
        for i, (name, value) in enumerate([("Content", 37.5), ("Prosody", 55.8), ("Room", 5.0)]):
            y = 223 + 66 * i
            text(48, y, name, 20, INK, True)
            rect(192, y, 590, 30, PALE)
            rect(192, y, value * 5.9, 30, TEAL)
            text(804, y, f"{value:.1f}%", 21, INK, True)
        rect(192 + 4.2 * 5.9, 209, 2, 191, GOLD)
        text(192, 408, "Chance    4.2%", 17, GOLD, True)
        text(48, 465, "Room features were near chance. The two speech token streams retained identity.", 18)
    elif index == 12:
        page.header("FINAL-2    /    PAIRED COMPARISON", "Decay error fell below 0.15 seconds")
        text(48, 182, "Simulation   /   100 pairs", 17, TEAL, True)
        text(48, 216, "0.199 to 0.094 s", 28, INK, True)
        text(48, 290, "Measured   /   75 rooms", 17, TEAL, True)
        text(48, 324, "0.243 to 0.086 s", 28, INK, True)
        text(48, 395, "Measured range    0.2 to 1.8 s", 17)
        text(48, 437, "Error reached 3.934 s in the three", 16, GOLD)
        text(48, 461, "rooms outside that range.", 16, GOLD)
    elif index == 13:
        page.header("FINAL-2    /    LIMITATIONS", "Two limits were missed")
        text(48, 163, "Wet-mix error", 19, TEAL, True)
        text(48, 197, "0.037 to 0.052", 23, INK, True)
        text(48, 239, "Increase 0.015   /   Limit 0.010", 17)
        text(48, 294, "Estimated vs known room", 19, TEAL, True)
        text(48, 329, "+6.4 WER points", 23, INK, True)
        text(48, 370, "95% interval 3.8 to 9.2   /   Limit 3", 17)
        text(435, 165, "Caption lab example from one recording", 17, MUTED, True)
        page.crop("captions", (160, 110, 1170, 470), 435, 204, 477)
        text(435, 383, "The table shows individual captions.", 17, MUTED)
        text(48, 464, "The study did not measure classroom outcomes for participants.", 18)
    elif index == 15:
        rect(0, 0, 960, 540, INK)
        text(48, 44, "ROOMPROOF    /    FINAL-2    /    TEAM ABHIMANYU", 15, "79DDCA", True)
        text(48, 111, "Simulated decay error fell by more than half", 34, PAPER, True)
        text(48, 185, "0.199 s  to  0.094 s", 67, "79DDCA", True)
        text(48, 289, "Both models were tested on the same 100 previously unused pairs.", 21, PAPER)
        text(48, 363, "Measured rooms from 0.2 to 1.8 s", 18, "79DDCA", True)
        text(48, 397, "Error fell from 0.243 to 0.086 s across 75 rooms.", 21, PAPER)
        text(48, 474, "Wet-mix estimation and caption preservation remain open challenges.", 17, PAPER)


SLIDES = [
    ("RoomProof", "Team Abhimanyu | Samsung Innovation Campus Round 2",
     "Open with the question: what happens to an instruction when the room changes?"),
    ("Can we change one speech factor?", "Intervene on content, speaker, pitch or room. Compare the outcome with a matched control.",
     "Explain intended changes and preserved factors before playing a sample."),
    ("A classroom instruction", "Do not submit the assignment after 5 PM.",
     "Ask the audience which words determine whether the submission is late."),
    ("Four representations", "Zsem: content codes | Zspk: speaker vector\nZstyle: prosody codes and voiced F0 | Zbg: T60 and wet mix",
     "FACodec codes and WORLD pitch are separate signals."),
    ("System architecture", "Audio at 16 kHz -> frozen FACodec V2 and custom room encoder -> selected intervention -> playback and scoring",
     "Point to the pretrained and team-built components."),
    ("Why the first model missed the target", "Final-1 simulated decay error was 0.214 s [0.195, 0.232]. Training clips ended in silence. Removing that silence in validation exposed a systematic overestimate.",
     "Final-1 used its own 100 pairs. The 0.15 s goal motivated the revision. Use the new paired comparison to quantify improvement."),
    ("Train on more realistic endings", "We mixed natural and silent endings and widened the simulated room range. Validation selected CNN seed 23.",
     "The training loss compares reconstructed speech and paired features. Room labels support validation. The second test evaluates the combined changes."),
    ("A fresh test for both models", "We froze the candidate before testing both models on 100 unused pairs. Across 400 swaps, the intended factor moved closer to the donor in 87.5% of trials [84.25%, 90.5%].",
     "The final-2 pair bootstrap ignores repeated speakers. Room movement uses our own encoder. Independent applied-filter decay MAE was 0.095 s [0.078, 0.113]."),
    ("Listen to the room transfer", "Play A, then transfer the estimated room from B. Check the words before and after playback.",
     "Mean bias was +0.06 s for decay and +0.05 for wet mix. Existing source echoes remain."),
    ("The direction of a swap matters", "Adding reverberation raised word error rate by 42.1 points [35.5, 48.7]. Reducing it lowered the rate by 44.5 points [38.6, 50.4].",
     "There were 50 pairs in each direction. Compare estimated and known rooms to isolate the cost of estimation."),
    ("Speaker information still leaks", "Validation speaker identity was 37.5% for content, 55.8% for prosody and 5.0% for room features against 4.2% chance.",
     "On validation, speaker identification scored 37.5% for content, 55.8% for prosody and 5.0% for room features against 4.2% chance. Separately, Final-2 gender probes reached 77% on content, 67% on prosody and 63% on room features against 50% chance."),
    ("Decay error fell below 0.15 seconds", "Simulation improved from 0.199 to 0.094 s. Across 75 measured rooms in range, error fell from 0.243 to 0.086 s.",
     "Both models used exactly the same final-2 pairs. Paired changes were -0.105 s [-0.123, -0.087] and -0.157 s [-0.184, -0.128]. The measured range is 0.2 to 1.8 s. Three out-of-range rooms gave 3.934 s MAE."),
    ("Two limits were missed", "Wet-mix error rose from 0.037 to 0.052 (allowed rise 0.010). Estimated rooms cost 6.4 WER points versus known rooms (limit 3).",
     "Paired wet-mix change +0.015 [0.011, 0.019]. Estimated versus known room gap +6.4 points [3.8, 9.2]. No human outcomes were measured."),
    ("Pitch and speaker transfer",
     "Both original scores missed 0.85. Supplementary measures were defined after the final test.",
     "Source similarity was 0.782 against dry speech. Pitch correlation was 0.424 against the donor, "
     "whose own recording in the same room scored about 0.5 on validation. Both missed 0.85. "
     "Supplementary measures were defined after the final test. Source similarity in matched rooms "
     "was 0.983 versus 0.102 for another speaker. Time-aligned pitch scored 0.951 before echo "
     "and 0.759 after, versus 0.162 and 0.163 without a swap. Only frames voiced in both signals "
     "counted (87% before, 64% after). All scores use 100 pairs except the after-echo pitch control "
     "(99). Donor voice conversion remained weak at 0.372."),
    ("What RoomProof demonstrates", "Our custom encoder improved decay estimates in rooms up to 1.8 s. The caption lab exposes what changes when the estimated room replaces the known one.",
     "On the same Final-2 pairs, simulation MAE fell from 0.199 to 0.094 s. Short route includes slides 1, 3, 4, 5, 7, 9, 11, 12, 15, 16 and 18. The paired evidence is in comparison_with_first_model.csv."),
]



def reference_slide(slide, pdf, heading, explanation):
    """Lay out the paired comparisons in points in both output formats."""
    def label(x, y, text, size=16, color="102436", bold=False):
        right = 950
        if y == 194 and x == 48:
            right = 485
        elif 274 <= y <= 374:
            right = {48: 375, 375: 640, 640: 950}[x]
        box = slide.shapes.add_textbox(Inches(x / 72), Inches(y / 72),
                                      Inches((right - x) / 72), Inches((size + 9) / 72))
        frame = box.text_frame
        frame.margin_left = frame.margin_top = 0
        frame.word_wrap = False
        frame.text = text
        font = frame.paragraphs[0].font
        font.name, font.size, font.bold = "Arial", Pt(size), bold
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        font.color.rgb = RGBColor.from_string(color)
        pdf.setFillColor("#" + color)
        pdf.drawString(x, 540 - y - size, text)

    label(48, 25, "ROOMPROOF   /   FINAL-2   /   100 PAIRS   /   95% INTERVALS", 13, "087472", True)
    label(48, 58, heading, 32, bold=True)
    label(48, 115, explanation, 17)
    label(48, 162, "Original measures", 17, "087472", True)
    label(48, 194, "Source voice vs dry speech    0.782 [0.759, 0.805]")
    label(485, 194, "Pitch vs donor    0.424 [0.370, 0.475]")
    label(48, 226, "The donor's own recording in the same room scored about 0.5 for pitch on validation.", 15)
    for x, title in [(48, "Supplementary measure"), (375, "Score [95% interval]"), (640, "Control")]:
        label(x, 274, title, 16, "087472", True)
    rows = [
        ("Source voice, same room", "0.983 [0.978, 0.987]", "0.102, different speaker"),
        ("Time-aligned pitch before echo", "0.951 [0.933, 0.965]", "0.162, no swap"),
        ("Time-aligned pitch after echo", "0.759 [0.712, 0.801]", "0.163, no swap (99 pairs)"),
    ]
    for i, row in enumerate(rows):
        for x, text in zip((48, 375, 640), row):
            label(x, 308 + i * 33, text, bold=x == 375)
    label(48, 425, "Pitch counted only frames voiced in both signals (87% before echo, 64% after).")
    label(48, 470, "Conversion to the donor voice remained weak at 0.372 [0.352, 0.392].", 17, "874017", True)


IMPLEMENTATION = [
    "Our model has 454,722 trainable parameters. FACodec stays frozen. Pooling by mean and spread lets it accept clips of any length. "
    "We also built a CNN-GRU. It scored worse on validation, so we kept the simpler CNN.",
    "These are lines from fit() in experiment.py. The network never sees the true room values in the loss, only the sound they produce. "
    "Training knows the clean speech and the noise used by the simulator. At test time the encoder gets only the reverberant recording. "
    "Extra terms compare mel energy, waveform and envelope. Consistency and variance terms showed no measurable benefit.",
    "Show the repository here. The full evaluation resumes after interruptions because each pair is saved. "
    "Our trained encoder is in submission/model. setup_data.py downloads the public speech.",
]


# Titles and notes in presentation order, for the notes document.
NOTES = [(title, notes) for title, _, notes in SLIDES]
NOTES[5:5] = [(f"Implementation {i} of 3", notes) for i, notes in enumerate(IMPLEMENTATION, 1)]


def implementation_slide(page, number):
    """Hands-on slides between the architecture and the results."""
    text, rect = page.text, page.rect
    if number == 0:
        page.header("IMPLEMENTATION    /    1 OF 3", "Our room encoder: from echo to two numbers")
        for i, (title, line1, line2) in enumerate([
            ("Listen", "16 kHz waveform", "80 log-mel bands"),
            ("Find patterns", "4 convolution blocks", "32, 64, 128, 256 filters"),
            ("Summarize", "Mean and spread", "512 summary values"),
            ("Predict", "Two dense layers", "then two outputs"),
        ]):
            x = 48 + 222 * i
            rect(x, 170, 198, 128, TEAL if i == 3 else INK)
            text(x + 14, 186, title, 20, PAPER, True)
            text(x + 14, 224, line1, 16, PAPER)
            text(x + 14, 252, line2, 15, PAPER)
            if i < 3:
                rect(x + 198, 233, 24, 2, MUTED)
        page.row(330, "Decay time", "How long the echo lasts, from 0.1 to 3.0 seconds.")
        page.row(392, "Wet mix", "How much of the sound is echo, from 0 to 1.")
        text(48, 472, "454,722 trainable parameters, written in PyTorch and trained from scratch.", 18, MUTED)
    elif number == 1:
        page.header("IMPLEMENTATION    /    2 OF 3", "The training loop never uses the room labels")
        for i, (line, meaning) in enumerate([
            ("y=render(x,room,excitation)", "Put clean speech x in a random simulated room."),
            ("p,q=net(torch.cat([y,render(z,room,excitation)])).chunk(2)", "Estimate that room from two different sentences."),
            ("pred=render(x,p,excitation)", "Rebuild the sound from the estimate p."),
            ("loss=spectral(pred,y)", "Compare the sounds, not the room values."),
        ]):
            y = 156 + 66 * i
            rect(48, y, 5, 50, TEAL)
            text(68, y, line, 16, INK, code=True)
            text(68, y + 25, meaning, 17, MUTED)
        rect(48, 428, 864, 2, PALE)
        text(48, 442, "10 hours of speech, 2,776 clips. Batches of 16, 500 steps, Adam, three seeds.", 17)
        text(48, 472, "About 25 minutes on one CPU for all three seeds. No GPU was used.", 17)
    else:
        page.header("IMPLEMENTATION    /    3 OF 3", "The working solution, end to end")
        for i, (path, meaning) in enumerate([
            ("roomproof/models/", "Room encoder, room renderer and FACodec wrapper"),
            ("roomproof/inference/", "Swap words, voice, pitch or room"),
            ("experiment.py", "Self-supervised training with resumable checkpoints"),
            ("assess.py", "100-pair evaluation with controls and intervals"),
            ("app.py", "Gradio app: analyse, swap, test captions, export"),
        ]):
            text(48, 158 + 37 * i, path, 16, TEAL, code=True)
            text(312, 157 + 37 * i, meaning, 17)
        rect(48, 356, 864, 132, INK)
        for i, line in enumerate(["python -m pip install -r requirements.txt", "python setup_data.py",
                                  "python -m unittest discover -s tests", "python app.py"]):
            text(68, 369 + 28 * i, line, 16, "79DDCA", code=True)


def main():
    output = Path("reports/round2-final2")
    output.mkdir(parents=True, exist_ok=True)
    deck = Presentation()
    info = deck.core_properties
    info.author = info.last_modified_by = "Team Abhimanyu"
    info.title = "RoomProof, Samsung Innovation Campus Round 2"
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    pdf = Canvas(str(output / "RoomProof_Round2.pdf"), pagesize=(960, 540))
    pdf.setAuthor(info.author)
    pdf.setTitle(info.title)
    figures = Path("runs/handoff/final-2-cnn-23-f75642ce5227/figures")
    charts = {7: figures / "ablations.png", 12: figures / "decay_estimates.png"}
    def new_slide(notes):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("F2F7F7")
        pdf.setFillColor("#f2f7f7")
        pdf.rect(0, 0, 960, 540, stroke=0, fill=1)
        slide.notes_slide.notes_text_frame.text = notes
        return slide

    for index, (heading, body, notes) in enumerate(SLIDES, 1):
        slide = new_slide(notes)
        if index == 14:
            reference_slide(slide, pdf, heading, body)
        else:
            visual_slide(Page(slide, pdf), index)
        if index in charts:
            chart = charts[index]
            with Image.open(chart) as image:
                width, height = image.size
            scale = min(535 / width, 350 / height)
            w, h = width * scale, height * scale
            x, y = 642 - w / 2, 331 - h / 2
            slide.shapes.add_picture(str(chart), Inches(x / 72), Inches(y / 72),
                                     Inches(w / 72), Inches(h / 72))
            pdf.drawImage(str(chart), x, 540 - y - h, w, h)
        pdf.showPage()
        if index == 5:
            for number, notes in enumerate(IMPLEMENTATION):
                implementation_slide(Page(new_slide(notes), pdf), number)
                pdf.showPage()
    pdf.save()
    deck.save(output / "RoomProof_Round2.pptx")


if __name__ == "__main__":
    main()

