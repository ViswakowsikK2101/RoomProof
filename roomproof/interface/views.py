import csv
import hashlib
import json
import shutil
from pathlib import Path
from tempfile import mkdtemp

import matplotlib.pyplot as plt
import numpy as np
from jiwer import process_words

from roomproof import root
from roomproof.evaluation.verify import norm


def demo_file(source):
    """Stage a trusted demo asset when ROOMPROOF_HOME is outside the Gradio root."""
    if source.resolve().is_relative_to(Path.cwd()):
        return str(source)
    folder = Path(mkdtemp(prefix="roomproof-"))
    return str(shutil.copyfile(source, folder / source.name))


def export(name, data):
    path = Path(mkdtemp(prefix="roomproof-")) / name
    path.write_text(json.dumps(data, indent=2, allow_nan=False), encoding="utf-8")
    return str(path)


def caption_changes(reference, hypothesis):
    if not norm(reference):
        return "Enter the spoken words to compare captions."
    result = process_words(norm(reference), norm(hypothesis))
    changes = []
    labels = {"delete": "Omission", "insert": "Insertion", "substitute": "Substitution"}
    for chunk in result.alignments[0]:
        if chunk.type == "equal":
            continue
        expected = " ".join(result.references[0][chunk.ref_start_idx:chunk.ref_end_idx])
        actual = " ".join(result.hypotheses[0][chunk.hyp_start_idx:chunk.hyp_end_idx])
        changes.append(f"{labels[chunk.type]}: {expected or '[empty]'} -> {actual or '[empty]'}")
    return "\n".join(changes) or "No word differences."


def signal_figure(signal):
    fig, axes = plt.subplots(2, 1, figsize=(9, 4), layout="constrained")
    axes[0].plot(np.arange(len(signal)) / 16000, signal, linewidth=0.65)
    axes[0].set(ylabel="Amplitude", xlabel="Time (s)")
    axes[1].specgram(signal, Fs=16000, NFFT=256, noverlap=192, cmap="magma")
    axes[1].set(ylabel="Frequency (Hz)", xlabel="Time (s)")
    plt.close(fig)
    return fig


# Published with the repository, so a fresh clone has the model and its results.
FINAL_RUN = root / "submission/results"
MODEL = root / "submission/model"
FIRST_RUN = root / "runs/handoff/final-1-cnn-37-459e985b0178"


def released_model():
    """Load the frozen release without regenerating validation comparisons."""
    import torch
    from roomproof import device
    from experiment import build

    manifest_path = MODEL / "model_manifest.json"
    if not manifest_path.exists():
        return None
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checkpoint = MODEL / "best.pt"
    if not checkpoint.is_file():
        raise ValueError("Restore submission/model/best.pt from the repository.")
    with checkpoint.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != manifest["checkpoint_sha256"]:
            raise ValueError("The CNN checksum differs from the release. Restore the verified checkpoint.")
        stream.seek(0)
        state = torch.load(stream, map_location=device, weights_only=True)
    model = build("cnn")
    model.load_state_dict(state["net"])
    return model.eval()


def evidence():
    final = FINAL_RUN if (FINAL_RUN / "metrics.json").exists() else FIRST_RUN
    if (final / "metrics.json").is_file():
        data = json.loads((final / "metrics.json").read_text(encoding="utf-8"))
        columns = ["metric", "value", "low_95", "high_95", "n", "unit", "better", "target", "target_met", "note"]
        rows = [[item[key] for key in columns] for item in data["metrics"]
                if item["metric"] != "room_swap_wer_drift"]
        label = (
            f"**{data['stage']} evaluation** | {data['run_id']} | {data['interval']}. "
            "WER changes are fractions. Adding reverberation increased errors and reducing it decreased them. "
            "The pooled drift obscures these opposing effects. Speaker information leaked into other representations."
        )
        if final == FINAL_RUN:
            label += (
                "\n\n**Final-2 paired comparison** - 100 new pairs. Simulated decay MAE fell "
                "from 0.199 to 0.094 s. In 75 measured rooms within 0.2 to 1.8 s, it fell from "
                "0.243 to 0.086 s. Wet-mix MAE rose from 0.037 to 0.052, exceeding the "
                "allowed increase of 0.010. Estimated rooms cost 6.4 WER points versus known "
                "rooms (limit 3). Pitch correlation was 0.424. The donor's own recording in "
                "the same room scored about 0.5 on validation."
            )
        return label, columns, rows, demo_file(final / "metrics.csv")
    columns = ["Model", "Seed", "T60 MAE (s)", "Baseline T60 MAE (s)",
               "Wet-mix MAE", "Baseline wet-mix MAE"]
    source = root / "runs/v2/smoke/comparison.json"
    if not source.is_file():
        return "Rehearsal metrics are unavailable on this machine.", columns, [], None
    values = json.loads(source.read_text(encoding="utf-8"))
    rows = [[family, item["seed"], item["mae"], item["baseline"],
             item["mix_mae"], item["mix_baseline"]]
            for family, item in values.items() if isinstance(item, dict) and "mae" in item]
    path = Path(mkdtemp(prefix="roomproof-")) / "rehearsal-validation.csv"
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["Model", "Seed", "T60 MAE (s)", "Baseline T60 MAE (s)",
                         "Wet-mix MAE", "Baseline wet-mix MAE"])
        writer.writerows(rows)
    return "Rehearsal validation from runs/v2/smoke/comparison.json. Lower MAE is better.", columns, rows, str(path)
