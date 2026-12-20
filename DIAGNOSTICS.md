# RoomProof | Phase 3.5 diagnostic results

20 December 2026 · Local CPU · Development CNN, seed 23

We reused the first 12 of the 100 Phase 3 rehearsal pairs and the exact same estimated room settings, noise seeds and scoring durations. Each row compares the same clips. These exploratory results do not replace the original 400 interventions or establish generalization.

| Condition | Previous mean WER | Revised mean WER | Previous speaker cosine | Revised speaker cosine |
|---|---:|---:|---:|---:|
| Content, dry | 34.19% | 11.97% | 0.475 | 0.378 |
| Pitch, dry | 30.83% | 10.42% | 0.492 | 0.759 |
| Content, rendered | 79.31% | 55.19% | 0.434 | 0.334 |
| Pitch, rendered | 72.93% | 53.60% | 0.396 | 0.598 |
| Room, equal duration | 30.37% | 27.15% | 0.616 | 0.750 |

Lower word error rate (WER) and higher source speaker similarity are preferable. Paired bootstrap 95% intervals for the rendered WER change were −39.93 to −9.98 percentage points for content, −29.61 to −9.51 for pitch and −13.54 to +5.12 for room. Room WER improvement is uncertain.

## Decisions

- Content transfer keeps B's words aligned to B's timing, decodes with A's speaker vector and transfers A's relative voiced pitch. This improves intelligibility but loses some source identity. Using A's absolute pitch instead gave 58.58% rendered WER and 0.344 speaker similarity. Keep relative pitch and report the limitation.
- Pitch transfer uses WORLD to preserve the source's voicing boundaries and applies B's relative pitch over voiced frames. Dry voiced pitch correlation rose from 0.296 to 0.745. This is pitch transfer, not full rhythm transfer.
- The room path renders the source once without a codec round trip. Keep equal-duration scoring. Including the full three-second tail gave 28.61% WER and 0.514 cosine. The dashboard exposes this as an optional playback setting. Use dry sources because existing reverb is not removed.
- For matched controls, enabling residual codes gave 41.01% WER versus 37.55% without them. Keeping the unencoded source gave 43.33% WER but improved cosine from 0.631 to 0.786. The raw control isolates room processing without a speech codec.
- A simulator check using a known dry waveform and excitation recovered decay within 0.001 s on average. The blind CNN had 0.255 s error on these 12 pairs against a 0.15 s target. The known-input check validates simulator behavior only.

## Before making claims

Blind room estimation, speaker preservation and high rendered speech errors require more work. Phase 4 should compare training checkpoints on validation data only. Phase 5 must test the changed methods on reserved utterances and measured rooms. Human evaluation remains pending. A room response selected directly in the app is a measured filter, not a blind model prediction.

The local evidence is in runs/phase35/summary.json and voice.json. Rehearsal files and the main test split were left unchanged.
