# RoomProof technical report

Team Abhimanyu · Samsung Innovation Campus Round 2 · Final evaluation | CNN seed 37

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

## Final results

The frozen CNN seed 37 was selected on validation before testing 100 reserved pairs and 400 interventions. Source: final-1-cnn-37-459e985b0178/metrics.json. Brackets give 95% bootstrap intervals. Pair resampling ignores repeated speakers. Rehearsal and final utterances share 34 speakers.

In 50 swaps toward more reverberation, caption WER rose 39.9 percentage points [31.6, 48.5]. In 50 swaps toward less, it fell 44.6 points [37.3, 52.2]. Opposing changes prevent an assessment of the three-point drift target.

The intended factor moved closer to the donor in 86.25% [83.0%, 89.5%] of interventions, exceeding the 80% target. The room encoder also judges room changes, so that check is partly circular. Speaker identity leaked through content and prosody codes on validation. The three-seed comparison found no measurable benefit from consistency or variance terms.

Simulated T60 MAE was 0.214 s [0.195, 0.232] versus a constant predictor at 0.337 s [0.300, 0.375]. In 91 measured rooms within training range it reached 0.248 s [0.221, 0.275]. Both estimates missed the 0.15 s target. In nine rooms outside that range it reached 3.531 s [2.702, 4.041]. Of 325 measured responses, 147 lacked reliable decay estimates. Removing trailing silence in a validation check exposed an upward bias of about 0.2 s.

Pitch correlation reached 0.473 [0.419, 0.529]. Room-swap speaker cosine reached 0.762 [0.739, 0.786], similar to the control at 0.759 [0.735, 0.782]. Both pitch and speaker targets were 0.85. The study used LibriSpeech and simulated or measured filters. Classroom and participant outcomes remain untested.

## Representation probes and donor similarity

On 240 validation recordings the room representation had the best balanced accuracy for decay quartile (66.25%) and wet-mix quartile (79.17%) against 25% chance. Speaker identity was near chance at 3.33% versus 4.17% (leakage_matrix.csv). On the final speaker swaps, cosine similarity to the donor was only 0.359 [0.336, 0.381]. Moving closer to a donor can still leave a weak voice match.

## Reproduction

Use Python 3.11, Git and FFmpeg. Install requirements.txt, run setup_data.py and run the tests with python -m unittest discover -s tests. Launch python app.py from the repository root. See README.md for pretrained weights, local checkpoint layout and split preparation. Use the LibriSpeech examples in Overview after installing test-clean. Preserve the pilot and rehearsal directories when reproducing main experiments.
