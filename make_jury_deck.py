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
    ("Custom acoustic encoder", "80-bin log-Mel input -> CNN or CNN-GRU -> room decay and wet fraction",
     "Explain why the two outputs are interpretable and where predictions fail."),
    ("Training without room labels in the loss", "Simulate shared acoustics for paired speech. Render from known dry excitation and optimize reconstruction, consistency and variance.",
     "Synthetic room labels are reserved for validation."),
    ("Final evaluation", "100 reserved recording pairs, 400 interventions. The intended factor moved closer to the donor in 86.25% of trials [83.0%, 89.5%].",
     "Source: final-1-cnn-37-459e985b0178/metrics.json. Pair bootstrap ignores repeated speakers. Room success uses the same encoder."),
    ("Live comparison", "Load A and B. Choose room transfer and listen to both recordings. Check captions against the spoken reference.",
     "Distinguish direct measured filtering from estimation. The CNN can overestimate decay by about 0.2 s."),
    ("Reverberation changes caption errors", "More echo increased WER by 39.9 percentage points [31.6, 48.5]. Less echo reduced WER by 44.6 points [37.3, 52.2].",
     "Each direction has 50 pairs. The opposing changes prevent assessment of the pooled drift target."),
    ("What leaks across factors?", "Validation room features separated decay and wet mix best (66% and 79% vs 25% chance). Content and prosody leaked identity.",
     "Explain that target movement alone cannot establish factor independence."),
    ("Room decay error exceeds the target", "Target 0.15 s. Simulated MAE 0.214 s [0.195, 0.232]. In-range measured MAE 0.248 s [0.221, 0.275]. Constant baseline in simulation 0.337 s [0.300, 0.375].",
     "91 measured rooms in range. Three-seed ablations found no measurable benefit from consistency or variance."),
    ("Caption robustness", "Use reference words to check negation, deadlines and numbers. The study covers recorded speech. Participant testing remains open.",
     "Show the observed outcome including zero errors."),
    ("Pitch and speaker targets remain open", "Pitch correlation 0.473 [0.419, 0.529]. Room-swap speaker cosine 0.762 [0.739, 0.786]. Control cosine 0.759 [0.735, 0.782]. Both targets were 0.85. Speaker conversion reached only 0.359 [0.336, 0.381] donor cosine.",
     "Pitch transfer covers voiced F0 only. Speaker preservation is similar to the matched control."),
    ("Team contributions", "Custom acoustic encoder, controlled experiments and an interactive caption robustness lab.",
     "Short route: slides 1, 3, 4, 6, 9, 10, 14 and 15."),
]


def main():
    output = Path("reports/round2-review")
    output.mkdir(parents=True, exist_ok=True)
    deck = Presentation()
    deck.slide_width = Inches(13.333)
    deck.slide_height = Inches(7.5)
    pdf = Canvas(str(output / "RoomProof_Round2.pdf"), pagesize=(960, 540))
    figures = Path("runs/handoff/final-1-cnn-37-459e985b0178/figures")
    charts = {7: figures / "ablations.png", 9: Path("runs/pair.png"),
              11: figures / "leakage.png", 12: figures / "decay_estimates.png",
              13: Path("runs/captions.png")}
    for index, (heading, body, notes) in enumerate(SLIDES, 1):
        chart = charts.get(index)
        if chart and not chart.is_file():
            chart = None
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = RGBColor.from_string("F2F7F7")
        pdf.setFillColor("#f2f7f7")
        pdf.rect(0, 0, 960, 540, stroke=0, fill=1)
        for value, y, size, color in [
            ("ROOMPROOF   /   TEAM ABHIMANYU   /   " + ("VALIDATION" if index in (7, 11) else "FINAL STUDY   /   CNN 37   /   95% INTERVALS"), 0.58, 14, "087472"),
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

