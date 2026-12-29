"""Build editable jury slides and their PDF from the same final evidence."""
from pathlib import Path
from textwrap import wrap

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt
from reportlab.pdfgen.canvas import Canvas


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
    ("Speaker information still leaks", "With chance at 50%, gender probes reached 77% on content, 67% on prosody and 63% on room features.",
     "Final-2 leakage matrix. Validation also showed speaker identity in both token streams. The representations remain correlated."),
    ("Decay error fell below 0.15 seconds", "Simulation improved from 0.199 to 0.094 s. Across 75 measured rooms in range, error fell from 0.243 to 0.086 s.",
     "Both models used exactly the same final-2 pairs. Paired changes were -0.105 s [-0.123, -0.087] and -0.157 s [-0.184, -0.128]. The measured range is 0.2 to 1.8 s. Three out-of-range rooms gave 3.934 s MAE."),
    ("Two limits were missed", "Wet-mix error rose from 0.037 to 0.052 (allowed rise 0.010). Estimated rooms cost 6.4 WER points versus known rooms (limit 3).",
     "Paired wet-mix change +0.015 [0.011, 0.019]. Estimated versus known room gap +6.4 points [3.8, 9.2]. No human outcomes were measured."),
    ("Pitch and speaker transfer", "Pitch correlation was 0.424 [0.370, 0.475]. The donor's own recording in the same room scored about 0.5 on validation. Room-swap source cosine was 0.782 [0.759, 0.805]. Speaker conversion reached 0.372 [0.352, 0.392] donor cosine.",
     "The validation reference is an empirical ceiling for this measurement. Both original 0.85 targets remain unmet. No-swap source cosine was 0.780."),
    ("What RoomProof demonstrates", "Our custom encoder improved decay estimates in rooms up to 1.8 s. The caption lab exposes what changes when the estimated room replaces the known one.",
     "Short route: slides 1, 3, 4, 6, 8, 9, 12, 13 and 15. The paired evidence is in comparison_with_first_model.csv."),
]


def main():
    output = Path("reports/round2-final2")
    output.mkdir(parents=True, exist_ok=True)
    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    pdf = Canvas(str(output / "RoomProof_Round2.pdf"), pagesize=(960, 540))
    figures = Path("runs/handoff/final-2-cnn-23-f75642ce5227/figures")
    charts = {7: figures / "ablations.png", 9: Path("runs/demo-final2/pair.png"),
              11: figures / "leakage.png", 12: figures / "decay_estimates.png",
              13: Path("runs/demo-final2/captions.png")}
    for index, (heading, body, notes) in enumerate(SLIDES, 1):
        stage = "FINAL-2   /   CNN 23   /   95% INTERVALS"
        if index == 6:
            stage = "FINAL-1   /   CNN 37   /   95% INTERVALS"
        elif index == 7:
            stage = "VALIDATION"
        chart = charts.get(index)
        if chart and not chart.is_file():
            chart = None
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("F2F7F7")
        pdf.setFillColor("#f2f7f7")
        pdf.rect(0, 0, 960, 540, stroke=0, fill=1)
        for value, y, size, color in [
            ("ROOMPROOF   /   TEAM ABHIMANYU   /   " + stage, 0.58, 14, "087472"),
            (heading, 1.18, 34, "102436"),
            (body, 2.4, 20 if chart else 25, "102436"),
        ]:
            frame = slide.shapes.add_textbox(Inches(0.7), Inches(y), Inches(4.65 if chart and size == 20 else 11.9), Inches(4.8 if size == 20 else 3)).text_frame
            frame.word_wrap = True
            frame.text = value
            for paragraph in frame.paragraphs:
                paragraph.font.name = "Arial"
                paragraph.font.size = Pt(size)
                paragraph.font.color.rgb = RGBColor.from_string(color)
            pdf.setFont("Helvetica-Bold" if size == 34 else "Helvetica", size)
            pdf.setFillColor("#" + color)
            line_y = 540 - y * 72 - size
            for paragraph in value.splitlines():
                for line in wrap(paragraph, 29 if size == 20 else 60 if size == 25 else 100):
                    pdf.drawString(52, line_y, line)
                    line_y -= size * 1.4
        if chart:
            from PIL import Image
            with Image.open(chart) as image:
                width, height = image.size
            scale = min(485 / width, 330 / height)
            w, h = width * scale, height * scale
            x, y = 675 - w / 2, 311 - h / 2
            slide.shapes.add_picture(str(chart), Inches(x / 72), Inches(y / 72),
                                     Inches(w / 72), Inches(h / 72))
            pdf.drawImage(str(chart), x, 540 - y - h, w, h)
        slide.notes_slide.notes_text_frame.text = notes
        pdf.showPage()
    pdf.save()
    deck.save(output / "RoomProof_Round2.pptx")


if __name__ == "__main__":
    main()

