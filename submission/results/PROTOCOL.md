# CC-013 second final test

Written 2026-12-29 13:23 IST, before any fresh recording was rendered or scored.

- Candidate room model: runs/v2/revision-wide, seed chosen by validation (cnn-23). Baseline: runs/v2/main/cnn-37, the first final model.
- Pitch and speaker methods: those left standing by runs/audit/cc011/RULE.md. Recorded in freeze.json.
- Data: 100 pairs from test-clean utterances of 1.5 to 4.375 s that the pilot, rehearsal and first final test did not use. Their speakers did appear in earlier stages. 78 measured rooms not used in the first test, one per pair for the first 78 pairs.
- Both room models see the same recordings, rooms and excitation.

Primary question: does the candidate lower T60 MAE in the simulated rooms? Answer yes only if the paired 95% interval of candidate minus baseline is below 0.
Secondary: T60 MAE at most 0.15 s, measured rooms in range (0.2 to 1.8 s) and out of range separately, wet mix MAE, STOI, SI-SNR.
Regression limits, candidate minus baseline: wet mix MAE +0.01, control and room swap WER +0.03, source similarity -0.02.
Room swap preservation: WER of the estimated room against the known target room, limit 0.03. This replaces the drift target that the first design could not test.
Also reported: each swap's target movement and non-target sides, every WER and CER condition, and negation, number, time and keyword counts with denominators.

The test runs once. Every result is reported, including failures. Nothing is tuned afterwards. Release choice stays with the team.
Interval: bootstrap over pairs, ignoring repeated speakers.
