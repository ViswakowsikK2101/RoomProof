"""Export the technical report and jury notes for the final evaluation package."""
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, Preformatted, SimpleDocTemplate, Spacer

from make_jury_deck import SLIDES


def pdf(input_path, output_path):
    styles = getSampleStyleSheet()
    styles["Normal"].leading = 15
    styles["Heading1"].textColor = colors.HexColor("#102436")
    styles["Heading2"].textColor = colors.HexColor("#087472")
    story = []
    in_diagram = False
    for line in input_path.read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("```"):
            in_diagram = not in_diagram
        elif in_diagram:
            story.append(Preformatted(line, styles["Code"]))
        elif line.startswith("# "):
            story.append(Paragraph(escape(line[2:]), styles["Title"]))
        elif line.startswith("## "):
            story.append(Paragraph(escape(line[3:]), styles["Heading2"]))
        elif line.strip() and not re.fullmatch(r"[|\- :]+", line):
            body = line.strip("|").replace("|", " / ").replace("**", "")
            story.extend([Paragraph(escape(body), styles["Normal"]), Spacer(1, 5)])
    SimpleDocTemplate(str(output_path), title=input_path.stem).build(story)


def main():
    from matplotlib import pyplot as plt

    output = Path("reports/round2-review")
    output.mkdir(parents=True, exist_ok=True)
    pdf(Path("docs/Technical_Report.md"), output / "Technical_Report.pdf")
    pdf(Path("docs/Jury_Questions.md"), output / "Expected_Questions.pdf")
    notes = output / "Presentation_Notes.md"
    notes.write_text("# Speaker notes\n\n" + "\n\n".join(
        f"## {i}. {title}\n{note}" for i, (title, _, note) in enumerate(SLIDES, 1)), encoding="utf-8")
    pdf(notes, output / "Presentation_Notes.pdf")

    fig, ax = plt.subplots(figsize=(10, 4))
    ax.set(xlim=(0, 10), ylim=(0, 4))
    ax.axis("off")
    nodes = [
        (1.1, 2, "A and B\n16 kHz speech"), (4, 3, "Frozen FACodec V2\nContent, speaker, prosody"),
        (4, 2, "WORLD\nVoiced pitch"), (4, 1, "Custom encoder\nT60 and wet mix"),
        (7, 2, "Selected\nintervention"), (9.2, 2, "Playback\nand metrics"),
    ]
    for destination_y in (1, 2, 3):
        ax.annotate("", (2.7, destination_y), (1.95, 2), arrowprops={"arrowstyle": "->"})
        ax.annotate("", (6.35, 2), (5.3, destination_y), arrowprops={"arrowstyle": "->"})
    ax.annotate("", (8.4, 2), (7.7, 2), arrowprops={"arrowstyle": "->"})
    for x, y, label in nodes:
        ax.text(x, y, label, ha="center", va="center", color="#102436", size=11,
                bbox={"facecolor": "#e3f3ef", "edgecolor": "#087472", "pad": 8})
    fig.savefig(output / "Architecture.svg", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()

