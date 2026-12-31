# CLAUDE tracker

The matching task in MASTER_PLAN.md defines priority and acceptance criteria. Ownership follows the plan.

## CC-001 — Audit the existing implementation

- Priority: P0
- Status: DONE
- Dependencies: None
- Files owned: roomproof/evaluation/audit.py
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/audit/cc001/REPORT.md and audit.json. 18/18 tests pass, 12/12 checkpoints reproduce, no speaker overlap. Findings D1 to D11. GPU used: 0 minutes.
- Updated: 2026-12-28 12:37 IST
- Next action: None. Corrections continue in CC-002 and CC-003.


## CC-002 — Complete missing evaluation requirements

- Priority: P0
- Status: DONE
- Dependencies: CC-001
- Files owned: roomproof/evaluation/, assess.py, report.py, tests/test_metrics.py
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/audit/cc002/REPORT.md, tests/test_metrics.py, 23/23 tests pass, pystoi installed by Codex. Main-model leakage in runs/independence.
- Updated: 2026-12-28 13:42 IST
- Next action: STOI needs pystoi (HO-004). Rerun independence.py with the main model.


## CC-003 — Improve training stability

- Priority: P0
- Status: DONE
- Dependencies: CC-001
- Files owned: experiment.py, assess.py
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/v2/tuning, CNN seed 23 on 384 validation clips. Batch 16 cosine: score 0.210, T60 0.072 s, mix 0.043 (best at step 500 of 500). Batch 16 constant: score 0.278, T60 0.105 s, mix 0.053 (best at step 175 of 300), stopped early to free memory. Batch 6 constant: score 0.334, T60 0.128 s, mix 0.062 (best at step 275 of 500). These are best-of-run validation values, so slightly optimistic. 23/23 tests pass.
- Updated: 2026-12-28 13:42 IST
- Next action: Confirm on three seeds in CC-004. Single-seed gaps are small against step-to-step variation.

## CC-004 — Conduct main GPU training

- Priority: P0
- Status: DONE
- Dependencies: CC-003
- Files owned: runs/v2/main/
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: 12/12 runs, 500 steps, exit 0, 43 min on local CPU. GPU used: 0 minutes. Three-seed means on 384 validation clips: CNN T60 0.083 s, mix 0.043. CNN-GRU 0.098 s, 0.056. Consistency and variance ablations are indistinguishable from CNN-GRU. Selected cnn-37, frozen in runs/v2/main/freeze.json.
- Updated: 2026-12-28 13:42 IST
- Next action: 12 runs, 500 steps. Resume with .venv\Scripts\python.exe runs/v2/main/logs/launch.py, then assess.select on validation.

## CC-005 — Validate four-factor independence

- Priority: P0
- Status: DONE
- Dependencies: CC-004
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/handoff/final-1-cnn-37-459e985b0178/limitations.md, leakage_matrix.csv and intervention_results.csv. Independence is partial, not complete.
- Updated: 2026-12-28 14:55 IST
- Next action: None.

## CC-006 — Final controlled evaluation

- Priority: P0
- Status: DONE
- Dependencies: CC-005
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/v2/main/cnn-37/459e985b0178: 100/100 pairs, 400 interventions, 100 controls, 100 measured rooms, 69 min CPU. Frozen files unchanged. T60 0.214 s simulated, 0.248 s measured in range: target missed. Intervention success 86.3%: target met.
- Updated: 2026-12-28 14:55 IST
- Next action: Optional revision: train with and without silent tails, then test on unused utterances. Needs the team to agree. Never overwrite this run.

## CC-007 — Deliver ML artifacts to Codex

- Priority: P0
- Status: DONE
- Dependencies: CC-006
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: runs/handoff/final-1-cnn-37-459e985b0178. Delivered in HO-005, notebook corrections in HO-006. Codex acknowledgement pending.
- Updated: 2026-12-28 15:06 IST
- Next action: Check final numbers in the app, report and slides after Codex integrates them.

## Day closed | 2026-12-28 15:06 IST

CC-001 to CC-007 are done. 24/24 tests pass. GPU used: 0 of 60 minutes. No jobs running.

Open for December 29 onwards:

1. Team decision, on hold: retrain the CNN with and without silent endings, then a second, separately labelled final test on about 97 unused pairs. About 1 h 40 min on CPU. Decide by December 30. Do not start without the team's go-ahead, and never overwrite the first final run.
2. Codex: back up runs/v2/main, runs/handoff and runs/independence to Google Drive. They exist only on the local computer.
3. Codex: acknowledge HO-005 and HO-006, integrate the final results and regenerate the notebooks.
4. Claude Code: final number check after item 3, January 1 to 2.

## Progress | 2026-12-29 11:08 IST

- Final number check passed for the current slides, report and Evaluation tab. Gaps sent to Codex in HO-007. Repeat the check if those materials change.
- HO-005 was accepted by Codex (recorded in PHASES.md). HO-006 and the Drive backup are still open.
- Retraining is still on hold for the team's decision.

# Improvement phase | authorized by the team 2026-12-29

Scope and acceptance criteria: runs/Claude_Improvement_Brief.md. The retraining hold is lifted. GPU used: 0 of 60 minutes.

## CC-008 — Reconcile the revision

- Priority: P0
- Status: DONE
- Dependencies: None
- Evidence: runs/audit/cc009/REPORT.md
- Updated: 2026-12-29 11:47 IST
- Next action: None.

## CC-009 — Correct the room estimation error

- Priority: P0
- Status: DONE
- Dependencies: CC-008
- Evidence: runs/audit/cc009, runs/v2/revision-wide/decision.json. Validation T60 MAE 0.185 to 0.113 s on natural endings.
- Updated: 2026-12-29 14:43 IST
- Next action: None.

## CC-010 — Verify independence and room transfer

- Priority: P0
- Status: DONE
- Dependencies: CC-009
- Evidence: runs/handoff/final-2-cnn-23-f75642ce5227/leakage_matrix.csv. Room representation separates decay at 76% (was 66%). FACodec leakage unchanged. Filter check independent of the encoder: 0.095 s.
- Updated: 2026-12-29 14:43 IST
- Next action: None.

## CC-011 — Improve pitch and voice transfer

- Priority: P0
- Status: DONE
- Dependencies: None
- Evidence: runs/audit/cc011/REPORT.md. No variant met its rule, current methods kept. Pitch tracker failure fixed.
- Updated: 2026-12-29 14:43 IST
- Next action: None.

## CC-012 — Caption robustness and fair comparison

- Priority: P0
- Status: DONE
- Dependencies: CC-011
- Evidence: runs/handoff/final-2-cnn-23-f75642ce5227/caption_conditions.csv and room_swap_preservation.csv. Estimated room 6.4 WER points worse than the known room, limit 3: failed.
- Updated: 2026-12-29 14:43 IST
- Next action: None.

## CC-013 — Freeze and evaluate once

- Priority: P0
- Status: DONE
- Dependencies: CC-009 to CC-012
- Evidence: runs/handoff/final-2-cnn-23-f75642ce5227. 100 unused pairs, run once, frozen files unchanged. T60 0.199 to 0.094 s simulated, 0.243 to 0.086 s measured in range. Wet mix limit failed (+0.015).
- Updated: 2026-12-29 14:43 IST
- Next action: None. The team approved release on 2026-12-29, recorded in HO-009.

## CC-014 — Return the evidence to Codex

- Priority: P0
- Status: DONE
- Dependencies: CC-013
- Evidence: runs/handoff/final-2-cnn-23-f75642ce5227, HO-008.
- Updated: 2026-12-29 14:43 IST
- Next action: Codex acknowledges. Recheck numbers after integration.

## CC-015 — Diagnose the pitch and speaker preservation targets

- Priority: P1
- Status: DONE
- Dependencies: CC-013
- Evidence: runs/audit/cc015, runs/handoff/final-2-supplement. Matched-room speaker similarity 0.983, time-locked pitch 0.951 dry and 0.759 after the room, controls 0.10 to 0.16. Original targets remain missed.
- Updated: 2026-12-29 15:03 IST
- Next action: Check the slides again after Codex adds the scores. The Final2 package passed its number check.

- 2026-12-29 15:09 IST: package recheck passed for all numbers. Source_Code.zip is out of date, reported in HO-011.
- 2026-12-29: unpacked package passed again and Source_Code.zip is current. Open with Codex: slide review (HO-012) and package ZIP permissions (HO-013).

- 2026-12-31: GitHub submission folder, implementation slides, narrated video and juror README done (HO-014).
- 2026-12-31: trained encoder published with team approval (HO-015). 29/29 tests pass.
