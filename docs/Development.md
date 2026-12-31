# Development notes

Detailed commands, pilot history and evaluation notes. Start with the [README](../README.md).

RoomProof tests how simulated rooms affect English speech captions. It reconstructs speech with frozen FACodec V2, changes one factor at a time and scores the generated audio against a control. The final study evaluated 100 reserved pairs. Cross-factor leakage remains. See [final metrics and limitations](Technical_Report.md).

## Revised experiment

See [Phase 3.5 diagnostics](../DIAGNOSTICS.md) for the controlled comparison and outstanding targets. Run `python diagnose.py` after the full original rehearsal to reproduce the paired diagnostics. The rehearsal retains the original decoder. The main evaluation uses a separate run identifier and the corrected speech and rendering path.

Use Python 3.11.4+ in the 3.11 series. Create the environment and install the requirements below. The original notebooks and pilot commands remain available for reproduction. Notebook 05 runs the revised pipeline. Use a fresh directory for new data or changes to training settings.

```sh
python setup_data.py
python -m unittest discover -s tests
python experiment.py --smoke --all
python assess.py --smoke
python subset.py
python experiment.py --all
python assess.py
python v2_report.py main
python faculty_plan.py
```

The rehearsal uses a speaker split of 30 minutes of dev-clean-2. The main study selects ten hours from train-clean-100 and one hour from dev-clean. Use fetch_v2.py for complete archives. For the bandwidth-limited path, download dev-clean with fetch_v2.fetch('12/dev-clean.tar.gz') before subset.py. This path samples an ordered prefix of the archive, which limits speaker diversity. These experiments train from scratch. Test-clean exclusions are reconstructed from the original pilot seed. Rehearsal and final samples exclude those clips and use separate utterances. The test set still represents the same corpus and may include speakers from the original pilot evaluation.

Runs are saved under runs/v2 with separate manifests, optimizer snapshots and per-pair results. The training objective uses matching excitation, multi-resolution spectra, Mel energy, waveform and envelope reconstruction, then consistency and variance terms. Labels are used for validation. Main checkpoints use the mean of validation T60 and wet-mix errors relative to their constant predictors. Model selection averages three seeds and requires improvement over both constant predictors. The median seed represents the winning family.

V2 estimates rooms on reverberant references and decodes speech from the corresponding clean recordings. This isolates rendering but does not demonstrate blind room removal. The residual test measures late energy after inserting silence. Schroeder decay is measured on the applied impulse response, not inferred independently from generated speech. T60 and mix contrasts have separate paired bootstrap intervals. WER and CER preserve written digits. Number and time comparisons are literal and may count spoken equivalents as different. The dashboard checks the frozen CNN seed 23 weights against the handoff manifest when present. Otherwise it tries eligible revision-wide, main and rehearsal models, then pilot weights.

## Run locally

Use Python 3.11, Git and FFmpeg. The tested CPU build uses torch and torchaudio 2.6.0. For GPU use a matching CUDA pair. Run commands from the repository root in an activated virtual environment.

```sh
python -m pip install -r requirements.txt
python setup_data.py
python milestone.py
python -m unittest discover -s tests
```

Setup fetches [Amphion](https://github.com/open-mmlab/Amphion) at a fixed commit, [LibriSpeech test-clean](https://www.openslr.org/12/) and [dev-clean-2](https://www.openslr.org/31/). The speech corpus is distributed under CC BY 4.0. The main experiment also uses [RIRS_NOISES](https://www.openslr.org/28/). Model downloads require network access and several GB of free space. Upstream model terms apply separately. Keep weights and voice data local.

To use your own authorized clips, run `python milestone.py a.wav b.wav`. Audio is downmixed and resampled to 16 kHz. Listen to the four files in `generated_audio` or run notebook 01 for inline playback. Read `evaluation/reconstruction.json`. When a transcript is missing, the score measures disagreement between original and reconstructed Whisper text.

## Train and evaluate

Run notebooks 01 through 04 in order. For Colab place the repository contents directly under MyDrive/RoomProof and select a T4. Monitor compute usage and disconnect when done. The training loop has a 20-minute shared budget in notebook 02. Other notebook steps are outside that timer. Set ROOMPROOF_HOME before importing the package to isolate another experiment. Start new runs in a fresh directory to avoid resuming existing state.

The pilot uses 30 Adam updates per model with batches of four paired two-second crops. The CNN predicts T60 and wet fraction from 80-bin log-Mel features. An exponential noise tail and direct path form an impulse response for FFT convolution. Training compares spectra and encourages agreement across utterances in the same room. The two ablations drop consistency or variance regularization. Simulated room parameters never enter the loss as labels. For a larger run call `setup_data.setup(full=True)` and select train-clean-100 in notebook 02.

```sh
python trials.py 1
python trials.py
python report.py
python deliver.py
python app.py
```

Each completed pair is saved atomically. Run the same command to resume. The fixed seed selects 200 distinct short test utterances in 100 different-speaker pairs. Each pair gets a no-swap control and content, speaker, prosody and room interventions. Content sets duration. Prosody codes use nearest-frame alignment. The swap path drops residual codes. The room path can retain acoustic cues from the source and may double reverberation. The two synthetic test conditions are 0.25 s with 20% wet mix and 1.50 s with 65% wet mix. T60 and mix therefore covary.

Mean utterance WER uses the intended transcript. Speaker scores compare against both clean sources. Pitch MAE uses equal-length pitch tracks. Synthetic impulse response NMSE includes random reflection differences. Estimated output T60 reuses the trained network and cannot independently validate transfer. Logistic probes use five speaker-disjoint folds with the corpus metadata labels. Balanced accuracy is a diagnostic. The experiment provides no evidence about human usability.

The local Gradio app accepts clips up to 30 seconds. The caption tab varies decay or wet mix while holding the other parameter fixed. Use only authorized speech and disclose synthetic audio. The report generator expects the milestone, three training logs, at least one complete trial pair and FFmpeg. It produces a PDF, slides, curves and an audiovisual example under `reports`. The video contains modified excerpts of LibriSpeech test-clean with utterance identifiers on screen.

## Models

- [FACodec V2](https://huggingface.co/amphion/naturalspeech3_facodec) supplies token streams and a speaker embedding.
- [Whisper Small.en](https://huggingface.co/openai/whisper-small.en) checks linguistic preservation.
- [SpeechBrain ECAPA-TDNN](https://huggingface.co/speechbrain/spkrec-ecapa-voxceleb) checks speaker similarity.
- [Wav2Vec2 base 960h](https://huggingface.co/facebook/wav2vec2-base-960h) generates captions.

The public repository omits recordings, checkpoints, speaker features and local account data.

## Research dashboard

Launch the app with `python app.py`. From Overview, load two installed LibriSpeech test-clean examples or upload authorized recordings. The Audio analyser plots the input signal. Representation explorer exports the complete four-factor representation as JSON. Factor manipulation compares the selected output against the supplied reference or the corresponding input transcript and supports local audio download. The caption lab exports the displayed comparisons and word edits. The Evaluation tab loads final-2-cnn-23-f75642ce5227 from runs/handoff when installed and otherwise labels the available earlier results. The full CSV includes pooled WER drift, which obscures opposing directional effects.

The example button uses locally installed LibriSpeech audio. For local inference, keep FACodec, Whisper, Wav2Vec2, ECAPA and the selected room checkpoint available before disconnecting. See [submission checklist](Submission_Checklist.md), [technical report](Technical_Report.md), and the [usability worksheet](Usability_Worksheet.md). Generate the editable final-study deck and accompanying PDF with `python make_jury_deck.py`.

## Offline review package

The source archive omits weights and private data. For the frozen final model, use the checkpoint and model card in the private evaluation package. Set up the speech dependencies and data before disconnecting. Launch from the extracted source root. Notebooks 02 and 03 reproduce the pilot. Notebook 05 defaults to the rehearsal and provides the original main pipeline. For Final-2 use the handoff REPRODUCE.md commands with --revision --wide and --second.

To regenerate the jury materials run python make_jury_deck.py and python make_jury_documents.py. The slide generator uses the final handoff figures and local dashboard captures when available. The review video and presentation use LibriSpeech test-clean excerpts (CC BY 4.0) with modified audio identified in the video.
