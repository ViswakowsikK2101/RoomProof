# RoomProof phase handoff

20 December 2026, 15:55 IST. **Phases 1–3 and diagnostic phase 3.5 complete. Paused before Phase 4 of 7.** No active jobs. Local CPU only for this revision. No Colab credits used. Preserve runs, datasets/v2parts, checkpoints and the original evaluation directory.

| Phase | Work | Status |
|---|---|---|
| 1 | Correct training and scoring | Complete |
| 2 | Prepare and validate datasets | Complete |
| 3 | Rehearse the controlled study | Complete |
| 3.5 | Diagnose transfer and correct inference | Complete, accuracy targets open |
| 4 | Train the main models | Next, not started |
| 5 | Evaluate on reserved utterances and measured responses | Pending |
| 6 | Test with consenting participants | Pending |
| 7 | Finalize and verify all deliverables | Pending |

## Saved state

- Original pilot archived in runs/pilot.zip. Keep its 400 interventions separate from V2.
- V2 development comparison finished. Twelve best checkpoints and matching latest states are under runs/v2/smoke. The selected CNN seed is 23.
- The active rehearsal is runs/v2/smoke/cnn-23/34a8f9156929. The earlier four-pair diagnostic is a separate design and must not be added.
- Phase 2 verified 2,776 training clips from 27 speakers (36,011.72 seconds), 501 validation clips from 40 speakers (3,604.94 seconds) and 325 measured responses. No shared speakers across train, validation and test. See runs/v2/main/data.json and data_checks.json. The 768 MiB training archive prefix is a bandwidth-limited sample.
- Three-page faculty PDF and editable Word file are in faculty. The consent and listening protocol is V2_PROTOCOL.md.

## Phase 3 findings

All 100 rehearsal pairs have metrics and features. Verified 400 interventions, 100 matched controls, the four-page PDF, four-slide deck, demo audio/video and ZIP. Results are in the active rehearsal directory above. The checkpoint is runs/v2/smoke/cnn-23/best.pt. The rehearsal uses synthetic rooms and a development model. It does not use the main training split or measured responses.

The model ranked decay correctly on 43/50 pairs and wet mix on 50/50. Room-swap T60 MAE was 0.281 s against the 0.15 s target. Mean caption WER was 34.85% for controls and 36.31% for room swaps. The paired 95% intervals for decay and mix both include zero. Content and prosody swaps still have high WER (78.93% and 73.28%). Avoid claims of independent transfer or accessibility benefit until validated.

## Phase 3.5 checkpoint

All 12 paired comparisons and 12 pitch checks completed on the first 12 rehearsal pairs. See DIAGNOSTICS.md and runs/phase35. The selected CNN seed 23 was unchanged. No main training or final test audio was used. The original rehearsal remains reproducible. The dashboard and future main evaluation now use the corrected inference path. All 18 tests passed.

Next is Phase 4, starting with a bounded training block after reviewing the diagnostics. Blind decay estimation and speaker retention remain below target. Keep the final test locked until Phase 5. Do not launch paid compute without a confirmed budget.

## Next sessions

1. Data preparation complete. Recheck with `.venv\Scripts\python.exe check_progress.py --data` if needed.
2. Rehearsal complete. No need to repeat. See runs/STATUS.md and the verified V2_results.zip.
3. Train the main models in limited blocks after reviewing the rehearsal. Use `.venv\Scripts\python.exe experiment.py --all --steps 25` and raise the cumulative limit by multiples of 25. Resume with unchanged manifests, mode, seed and validation interval. Verify checkpoint and validation loss after each block. Confirm a compute budget before premium GPU training.
4. Once a candidate beats both constant baselines, run `.venv\Scripts\python.exe assess.py --count 10` and increase the cumulative limit by 10 per block. Verify 100 final pairs, 400 swaps and 100 matched controls. Never pool these with rehearsal scores.
5. Collect consented classroom recordings and accessibility feedback. Keep human results separate until collected.
6. Run `.venv\Scripts\python.exe v2_report.py main`. Validate the report, deck, video, source archive and clean installation. Review public files before publishing a revision.

At each stopping point record model, seed, checkpoint path, completed count, failed checks, next command and compute used. No A100 run was launched during this revision.

## Joint execution | December 28, 2026 IST

Phases 1, 2, 3 and 3.5 complete at 739e488. Phases 4 through 7 pending at kickoff. See MASTER_PLAN.md and the owner trackers. Next scientific checkpoint is the CC-001 audit. No main GPU compute recorded at kickoff.

Claude Code completed CC-001 and started CC-002. The audit reproduced all 12 development checkpoints and identified validation and metric corrections. See HANDOFF.md. Main training, final evaluation and integration remain pending. The Codex dashboard, backup check and development jury artifacts are available for review.
2026-12-28 15:04 IST | HO-005 accepted. Final CNN seed 37 and 17 artifact hashes verified. Loaded weights matched the checkpoint. All 29 displayed values matched CSV. Revised deck and report in reports/round2-review. Phase 4 training and Phase 5 evaluation complete. Phase 6 participant testing and Phase 7 release remain open.


## Phase 6 and 7 review | 2026-12-29 11:22 IST

Five-person worksheet prepared, zero human responses recorded. Private review archive at reports/RoomProof_Final_Submission.zip contains 40 entries with SHA-256 439521a0d649b17754f7f0069f38450bd2f4f3005da4c127887087a2a4f36faa. Final-1 CNN seed 37, LibriSpeech, local CPU, zero GPU minutes for this block. Five notebooks ran from saved checkpoints. Restored source passed 24/24 tests with data. The public repository was accessible at review. Team sign-off, usability observations, public release synchronization and submission remain open.

## Phase 7 | Final-2 release review

2026-12-29 14:56 IST | HO-008 and HO-009 | Final-2 CNN seed 23, 100 fresh LibriSpeech pairs and 78 measured responses. Private reports/RoomProof_Final2_Submission.zip has 54 entries, SHA-256 4965584c092f10058b51602f521bfa791e584da68f7c16490262cb04f6ebcc63. All 27 packaged tests passed with local data. The quiet-voice case passed pitch and content swaps. Browser verified, 169 s video decoded, 30 evidence hashes and model verified. Local CPU only. First archive hash unchanged. Claude number check requested. Participant review and team submission remain open.

## Phase 7 | Round 2 release candidate

2026-12-31 13:14 IST | Phase 7 | HO-014 and HO-015 | Verified public main and round2-rc1 at 2578dd3. Added only a PDF binary rule to preserve Windows checkout bytes. Claude submission unchanged. Checked 18 slides, report, notes, full 192 s H.264/AAC decode, Final-2 seed 23 checksum and repeat CPU inference. 26 tests passed from public clone with 3 asset-dependent skips, all 29 passed with local assets. No training or GPU use. Separate private RoomProof_Final2_2578dd3.zip verified under team account (58 entries). Mounted private Drive copy matched SHA-256 c8022ad26f1ff7aae850bef698d0de99884a1237c76b67c815c98af82bb296ae. Cloud-side sync unconfirmed. Participant feedback, team approval and official submission remain open.
