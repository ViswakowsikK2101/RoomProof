# RoomProof

**How does a room change what captions say?** One lost word can turn "Do not submit the assignment after 5 PM" into the opposite instruction. RoomProof splits a speech recording into words, speaker, prosody and room, changes one of them at a time, and measures what survives.

**Team Abhimanyu:** Karthick Raja K, Prasanna R D, Viswakowsik K  
Christ (Deemed to be University), Bangalore Kengeri Campus

Samsung Innovation Campus AI Hackathon 2026-27, Round 2

## Submission

| Item | File |
|---|---|
| Presentation, architecture and hands-on implementation. Open the PowerPoint file to play the sound and video | [RoomProof_Round2.pptx](submission/RoomProof_Round2.pptx) ([PDF](submission/RoomProof_Round2.pdf)) |
| Video demonstration, under 3 minutes, presented by three team avatars | [RoomProof_Demo.mp4](submission/RoomProof_Demo.mp4) |
| Technical report | [Technical_Report.pdf](submission/Technical_Report.pdf) |
| Results and limitations | [submission/results](submission/results), [limitations](submission/results/limitations.md) |
| Trained room encoder | [submission/model](submission/model) |
| Audio examples | [submission/audio](submission/audio) |
| Working code | This repository. See [Run it](#run-it) |
| Tools and AI usage | [docs/Tools_and_AI_Usage.md](docs/Tools_and_AI_Usage.md) |

## How it works

```mermaid
flowchart LR
    A[Recording A] --> F[Frozen FACodec V2]
    B[Recording B] --> F
    A --> R[Our room encoder]
    B --> R
    F --> S[Words, speaker, prosody]
    R --> T[Decay time and wet mix]
    S --> X[Swap one factor]
    T --> X
    X --> P[Playback, captions and scores]
```

**What we built:** the room encoder (a CNN with 454,722 parameters), the differentiable room renderer, the training method, the swap operations, the evaluation and the app.
**What we reuse:** FACodec V2, Whisper, Wav2Vec2, ECAPA and WORLD, all unchanged.

The encoder learns by reconstruction. It hears speech in a simulated room, estimates the room, and is trained on how closely the sound can be rebuilt from that estimate. The true room values are never part of the training loss.

## Results

Both room models were tested once on the same 100 pairs of unused LibriSpeech recordings.

| Measure | First model | Final model | Target |
|---|---:|---:|---|
| Decay time error, simulated rooms | 0.199 s | **0.094 s** | 0.15 s, met |
| Decay time error, 75 measured rooms (0.2 to 1.8 s) | 0.243 s | **0.086 s** | 0.15 s, met |
| Swaps that move the intended factor | | 87.5% | 80%, met |
| Wet mix error | 0.037 | 0.052 | rise of at most 0.010, **missed** |
| Extra word errors against the true room | 7.4 points | 6.4 points | 3 points, **missed** |
| Pitch correlation with the donor | | 0.424 | 0.85, **missed** |
| Speaker similarity after a room swap | 0.778 | 0.782 | 0.85, **missed** |

More echo raised caption word errors by 42.1 points, and less echo lowered them by 44.5.

**Known limits:** voice conversion to another speaker is weak (0.372), the four representations still share some information, and very echoey rooms are estimated badly. No classroom study with participants has been done. The [limitations](submission/results/limitations.md) explain each one, and [supplementary scores](submission/results/supplementary_scores.csv) add fairer pitch and speaker comparisons defined after the test.

![Estimated against true decay time](submission/figures/decay_estimates.png)

## Run it

Python 3.11, Git and FFmpeg. Everything runs on a CPU. Setup downloads public speech and pretrained models and needs several GB.

```sh
python -m pip install -r requirements.txt
python setup_data.py
python -m unittest discover -s tests
python app.py
```

The app loads the trained room encoder from [submission/model](submission/model) and checks it against the published hash. No training is needed.

To train it yourself:

```sh
python subset.py
python experiment.py --revision --wide --mode cnn --seed 23
```

Seeds 11 and 37 work the same way. In parallel, all three took about 25 minutes on our 12-thread CPU. [Development notes](docs/Development.md) cover data preparation, all experiments and the evaluation commands.

## Repository

| Path | Contents |
|---|---|
| `app.py`, `roomproof/interface/` | Gradio app: analyse, swap, test captions, export |
| `roomproof/models/` | Room encoder, room renderer, FACodec wrapper |
| `roomproof/inference/` | Word, speaker, pitch and room swaps |
| `roomproof/evaluation/` | Metrics, leakage probes, result export |
| `experiment.py`, `assess.py` | Training and the 100-pair evaluation |
| `notebooks/` | Five step-by-step notebooks |
| `tests/` | 29 automated tests |
| `docs/` | Technical report, development notes, AI usage |

## Credits

AI assistants (Claude Code, Codex and ChatGPT) were used extensively in development. [Tools and AI usage](docs/Tools_and_AI_Usage.md) explains where.

Speech from [LibriSpeech](https://www.openslr.org/12/) (CC BY 4.0). The audio examples are modified excerpts. For privacy, the video uses AI-generated avatars and [Kokoro](https://huggingface.co/hexgrad/Kokoro-82M) voices instead of our own. Room responses from [RIRS_NOISES](https://www.openslr.org/28/). Pretrained models: [FACodec V2](https://huggingface.co/amphion/naturalspeech3_facodec), [Whisper](https://huggingface.co/openai/whisper-small.en), [Wav2Vec2](https://huggingface.co/facebook/wav2vec2-base-960h) and [ECAPA-TDNN](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb), each under its own terms.
