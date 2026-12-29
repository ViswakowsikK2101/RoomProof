# RoomProof technical report

Team Abhimanyu · Samsung Innovation Campus Round 2 · Final-2 | CNN seed 23

## Objective

RoomProof exposes the words, speaker, prosody and acoustic condition of an English speech clip. Factor interventions let reviewers listen to a change and inspect what the system preserved. Caption comparisons use the spoken reference to identify changes to instructions, time, numbers and negation.

## Architecture

```mermaid
flowchart LR
    A[Recording A or B] --> P[Mono 16 kHz]
    P --> F[Frozen FACodec V2]
    F --> S[Content codes]
    F --> V[Speaker embedding]
    F --> T[Prosody codes]
    P --> W[WORLD voiced pitch]
    P --> C[Custom room encoder]
    C --> R[T60 and wet mix]
```

## Contributions

| Component | Origin | Role |
|---|---|---|
| FACodec V2 | Amphion, frozen | Content and prosody tokenization, speaker embedding, waveform decoding |
| WORLD | Existing analysis and synthesis toolkit | F0 extraction and resynthesis for relative pitch transfer |
| CNN and CNN-GRU | Team | Blind prediction of T60 and wet fraction |
| Synthetic and measured room paths | Team integration | Controlled waveform rendering with selectable responses |
| Paired trials, dashboard and caption lab | Team | Reproducible comparisons and accessible inspection |
| Whisper, Wav2Vec2, ECAPA | Existing pretrained models | Word, caption and speaker checks |

## Data preparation

```mermaid
flowchart LR
    L[LibriSpeech] --> S[Speaker-separated train and validation manifests]
    L --> H[Reserved test-clean pairs]
    R[RIRS NOISES] --> Q[Measured response inventory]
    S --> C[2776 train and 501 validation clips]
    Q --> M[325 responses]
```

## Training

```mermaid
flowchart LR
    D[Paired dry crops] --> A[Simulate shared acoustics]
    A --> E[Encode acoustics from reverberant crops]
    E --> R[Render from known dry excitation]
    R --> L[Reconstruction + consistency + variance]
    L --> U[Update room encoder]
    U --> V[Validation against constant predictors]
```

Simulated parameters supply validation targets. Training compares waveform, envelope and multi-resolution spectra and encourages same-room consistency and variation across rooms.

## Inference and swapping

```mermaid
flowchart LR
    A[Source A] --> I[Extract factors]
    B[Donor B] --> I
    I --> C[Choose control or one intervention]
    C --> O[Decode or render]
    Q[Optional measured room response] --> O
    O --> P[Playback and export]
    O --> M[Transcript and speaker checks]
```

The room operation applies one filter directly to the source. Dry source speech helps isolate the intervention. The pitch operation transfers relative voiced F0 with source voicing boundaries.

## Evaluation

```mermaid
flowchart LR
    A[Freeze checkpoint on validation] --> B[Reserved pairs]
    B --> C[Four interventions and one control per pair]
    C --> D[Paired metrics, probes and uncertainty]
    E[Measured room responses] --> D
    D --> F[Versioned results and limitations]
```

## Final-1 | Diagnosing the first model

The original seed 37 CNN reached a simulated decay mean absolute error (MAE) of 0.214 s [0.195, 0.232] on the first 100 pairs. Its training clips ended in silence. Removing the silent ending during validation exposed an upward bias. The revision mixed natural and silent endings and widened the range of simulated rooms. We selected CNN seed 23 on validation and froze it before the next test.

## Final-2 | Paired test on unused recordings

Both models received the same 100 new recording pairs, room settings and excitation. All changes below compare the models within Final-2. Final-1 used different recordings and clip lengths. The tests are reported separately. Brackets give 95% bootstrap intervals. Resampling pairs ignores repeated speakers.

Simulated T60 MAE fell from 0.199 to 0.094 s, a change of -0.105 s [-0.123, -0.087]. In 75 previously unused measured rooms with decay between 0.2 and 1.8 s, error fell from 0.243 to 0.086 s, a change of -0.157 s [-0.184, -0.128]. Both met the 0.15 s target. The three rooms outside that range gave 3.934 s MAE [3.467, 4.546]. We excluded 147 of 325 available responses before sampling because their decay fits were unreliable.

## Two missed limits

Wet-mix MAE rose from 0.037 to 0.052. The increase of 0.015 [0.011, 0.019] exceeded the allowed 0.010. Estimates averaged 0.06 s high for decay and 0.05 high for wet mix.

Caption word error rate (WER) was 6.4 percentage points higher [3.8, 9.2] with estimated acoustics than with the known target room. The limit was 3 points. Separately, swaps adding reverberation raised WER by 42.1 points [35.5, 48.7] and swaps reducing it lowered WER by 44.5 points [38.6, 50.4]. Each direction covered 50 pairs.

## Factor movement and preservation

Across 400 interventions, the intended factor moved closer to the donor in 87.5% [84.25%, 90.5%]. The room movement check reuses the predictor. A separate measurement of the applied filter against the known target gave 0.095 s decay MAE [0.078, 0.113]. This checks the filter and leaves blind removal of existing room cues unresolved.

Pitch correlation was 0.424 [0.370, 0.475] against the 0.85 target. The donor's own recording in the same room scored about 0.5 on validation, an empirical reference for this measurement. Pitch transfer covers voiced F0. Source speaker cosine reached 0.782 [0.759, 0.805] after room swaps and 0.780 [0.758, 0.800] in controls. The target was 0.85. Speaker conversion remained weak at 0.372 [0.352, 0.392] donor cosine.

Final-2 gender probes achieved 77% on content, 67% on prosody and 63% on room features against 50% chance. Validation probes also recovered speaker identity from content and prosody. We cannot claim factor independence. The corpus included no classroom recordings or participant study. Caption robustness on these examples cannot establish a human accessibility benefit.

## Evidence and reproduction

Final-2 evidence comes from final-2-cnn-23-f75642ce5227, including metrics.json, comparison_with_first_model.csv, room_swap_preservation.csv, leakage_matrix.csv and protocol/VOICE_REPORT.md. The historical Final-1 result comes from final-1-cnn-37-459e985b0178/metrics.json. See REPRODUCE.md for the precise training and evaluation commands.

Use Python 3.11, Git and FFmpeg. Install requirements.txt, run setup_data.py and run the tests with python -m unittest discover -s tests. Launch python app.py from the repository root. See README.md for pretrained weights, local checkpoint layout and split preparation. Use the LibriSpeech examples in Overview after installing test-clean. Preserve the pilot and rehearsal directories when reproducing main experiments.
