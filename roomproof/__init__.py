from pathlib import Path
import os
import torch

root = Path(os.getenv("ROOMPROOF_HOME", ".")).resolve()
device = "cuda" if torch.cuda.is_available() else "cpu"
if device == "cpu":
    torch.set_num_threads(min(4, torch.get_num_threads()))
for directory in ("datasets", "checkpoints", "generated_audio", "evaluation", "reports", "experiments"):
    (root / directory).mkdir(parents=True, exist_ok=True)
