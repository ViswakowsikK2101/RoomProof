# Tools and AI usage

Team Abhimanyu used AI assistants extensively in this project. This page states where, so that reviewers can judge the work fairly.

## AI assistants used during development

| Assistant | Used for |
|---|---|
| Claude Code (Anthropic) | Code audit, room encoder training and fixes, evaluation metrics, running the experiments and final tests, automated tests, implementation slides, demo video, README and this page |
| Codex (OpenAI) | Gradio dashboard, slide deck, technical report, notebooks, packaging and release checks |
| ChatGPT (OpenAI) | Earlier project planning discussions |

From December 28 to 31, 2026, these assistants wrote most of the code and documents under the team's direction.

## What the team decided

- Set the project goal, priorities and compute limits.
- Approved retraining the room encoder after the first final test missed its target.
- Approved the final model, knowing that its wet mix error was worse.
- Chose what to publish, and is responsible for the submission.

## AI models inside RoomProof

| Model | Origin | Role |
|---|---|---|
| Room encoder (CNN, 454,722 parameters) | **Trained from scratch for this project** | Estimates decay time and wet mix |
| FACodec V2 | Pretrained, unchanged | Words, speaker and prosody codes, speech decoding |
| Whisper Small.en | Pretrained, unchanged | Transcript checks |
| Wav2Vec2 base 960h | Pretrained, unchanged | Captions |
| ECAPA-TDNN | Pretrained, unchanged | Speaker similarity |

## Synthetic media

- **For privacy, the demo video uses AI-generated avatars and voices instead of our real faces and voices.** The three cartoon avatars represent the team members but are not likenesses. The voices come from Kokoro (Apache 2.0) and are not copies of ours. The video says this on screen and in its closing words.
- The two example recordings in the video also use Kokoro voices. The echo in recording B was measured in a real room.
- The audio examples contain real LibriSpeech recordings changed by RoomProof. All reported test results use human speech. No participant voices were recorded.

## How the results were kept honest

- Reported results come from saved experiment runs, not from text written by an assistant.
- The model, code and success criteria were fixed before the second final test, which ran once on unused recordings. See the [protocol](../submission/results/PROTOCOL.md).
- Missed targets are reported in the [limitations](../submission/results/limitations.md). Scores added after the test are labelled as supplementary.
- No user study was done, and no human feedback was simulated.

## Other tools

Python 3.11, PyTorch, torchaudio, WORLD (pyworld), scikit-learn, SciPy, pystoi, jiwer, Gradio, Matplotlib, python-pptx, ReportLab, FFmpeg, Git and GitHub. Speech from LibriSpeech and room responses from RIRS_NOISES. The final models were trained and tested on a local CPU.
