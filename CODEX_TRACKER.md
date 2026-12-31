# CODEX tracker

The matching task in MASTER_PLAN.md defines priority and acceptance criteria. Ownership follows the plan.

## CX-001 — Establish the coordination system

- Priority: P0
- Status: DONE
- Dependencies: None
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Coordination docs initialized at 739e488. Claude Code started CC-001. Drive backup verified: 12/12 byte counts and SHA-256 digests matched.
- Updated: 2026-12-28 IST
- Next action: Continue with dashboard and CC-007 integration.

## CX-002 — Redesign the RoomProof dashboard

- Priority: P0
- Status: DONE
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Chrome exercised all tabs. Verified keyboard focus, 320 to 1440 px layout and external data directory.
- Updated: 2026-12-29 11:22 IST
- Next action: Repeat for any replacement release.

## CX-003 — Build the representation explorer

- Priority: P0
- Status: DONE
- Dependencies: CX-002
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Local CPU extraction returned all four factors, a comparison and a JSON export.
- Updated: 2026-12-28 IST
- Next action: Recheck after selected model handoff.

## CX-004 — Strengthen the accessibility demonstration

- Priority: P0
- Status: DONE
- Dependencies: CX-003
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Measured 12-condition caption sweep and downloads in Chrome.
- Updated: 2026-12-29 11:22 IST
- Next action: Use the consent protocol for human sessions.

## CX-005 — Prepare architecture diagrams and technical documentation

- Priority: P0
- Status: DONE
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Technical PDF, architecture SVG, leakage, donor score and methodology updated.
- Updated: 2026-12-29 11:22 IST
- Next action: Review after any model change.

## CX-006 — Prepare jury presentation

- Priority: P0
- Status: DONE
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: 15 editable slides, speaker notes, 5 visual inserts and corresponding PDF.
- Updated: 2026-12-29 11:22 IST
- Next action: Team presentation rehearsal.

## CX-007 — Produce the demonstration video

- Priority: P0
- Status: DONE
- Dependencies: CC-007 and application verification
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: 128 s captioned MP4 with dashboard captures, original and processed speech and final evidence. FFmpeg decode passed.
- Updated: 2026-12-29 11:22 IST
- Next action: Team playback review.

## CX-008 — Coordinate usability testing

- Priority: P1
- Status: BLOCKED
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Consent protocol, observer sheet and blank XLSX with automatic aggregation packaged.
- Updated: 2026-12-29 11:22 IST
- Next action: Team supplies consenting adults and private results.

## CX-009 — Integration and release

- Priority: P0
- Status: REVIEW
- Dependencies: CC-007 and application verification
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Private 40-file ZIP validated. Restored frozen weights, five notebook runs, 24 packaged tests with data and 26 workspace tests passed. Public repository visibility verified.
- Updated: 2026-12-29 11:22 IST
- Next action: Team release review, public source synchronization and official submission.



CX-002 / CX-009 | 2026-12-28 12:49 IST | IN_PROGRESS | HO-004 dependency and room display integration.
CX-002 / CX-009 | DONE for HO-004 | 2026-12-28 12:51 IST | HO-004 acknowledged by Codex. Installed and pinned pystoi 0.4.1. Identical speech STOI 1.0. Missing T60 displays Unavailable and exports null. Added CC-002 development leakage to draft report. CPU tests 23/23 passed.
CX-002 / 005 / 006 / 009 | 2026-12-28 15:02 IST | IN_PROGRESS | Verify and integrate HO-005.
2026-12-28 15:04 IST | HO-005 accepted. Final CNN seed 37 and 17 artifact hashes verified. Loaded weights matched the checkpoint. All 29 displayed values matched CSV. Revised deck and report in reports/round2-review. Phase 4 training and Phase 5 evaluation complete. Phase 6 participant testing and Phase 7 release remain open.
CX-002/004/005/006/007/008/009 | 2026-12-29 11:07 IST | IN_PROGRESS | HO-006, offline browser, demo, backup and release checks.

CX-002/005/006/007/009 | HO-008 | IN_PROGRESS | Team authorized final-2 adoption and private backup.

CX-002/005/006/007/009 | DONE for HO-008/009 | 2026-12-29 14:56 IST | HO-008 and HO-009 | Final-2 CNN seed 23, 100 fresh LibriSpeech pairs and 78 measured responses. Private reports/RoomProof_Final2_Submission.zip has 54 entries, SHA-256 4965584c092f10058b51602f521bfa791e584da68f7c16490262cb04f6ebcc63. All 27 packaged tests passed with local data. The quiet-voice case passed pitch and content swaps. Browser verified, 169 s video decoded, 30 evidence hashes and model verified. Local CPU only. First archive hash unchanged. Claude number check requested. Participant review and team submission remain open.

CX-005/006/009 | HO-010 | 2026-12-29 15:05 IST | IN_PROGRESS | Compare original and supplementary scores in slide 14, report, jury answer and package.
CX-005/006/009 | DONE | 2026-12-29 15:07 IST | HO-010 | Final-2 CNN 23, 100 pairs. Supplementary scores and controls checked against final.csv in slide 14, notes, report and jury answer. Both original 0.85 targets missed. Pitch coverage 87% and 64%. After-echo control n=99. Private ZIP rebuilt with 56 entries, SHA-256 8fd3fae15f9e432bdd22da2f8e194cbf538f0b306a9b1dc006292b0b6b2e459d. CPU only. Checkpoint and video identical to prior package.

CX-009 | HO-011 | IN_PROGRESS | 2026-12-29 15:12 IST | Rebuild source and private package, test and verify backup.
CX-009 | DONE | 2026-12-29 15:14 IST | HO-011 | Rebuilt Source_Code.zip from main f3edead. All 28 tests passed from extracted source with local assets, including test_pitch_follow. Added score.py beside final.csv and updated model card provenance. All 57 entries match the submission folder. Package SHA-256 d7e301d7dc3be532a535d823b95bc00d563aacf6602984e5a6177b7313a52efc. Refreshed private Drive backup and verified SHA-256.
CX-006/009 | 2026-12-31 12:42 IST | IN_PROGRESS | HO-012 slide revision and HO-013 archive access verification.
CX-006/009 | DONE | 2026-12-31 12:49 IST | HO-012 and HO-013 | Revised the 15-slide PPTX, PDF and notes. Slide 11 uses raw validation speaker identification throughout, with final gender results in the notes. Rendered all slides in PowerPoint and rebuilt the deck from the packaged source. Rebuilt the ZIP directly in reports. All 57 files match the folder. VK\viswa inherited full control and read every entry from the final ZIP. SHA-256 9cc179efb32774e0dcca74ebc2e48914ad8e55172d15b52cd7ddfeeef947338d.
CX-009 | IN_PROGRESS | 2026-12-31 13:06 IST | HO-014/015 | Verify released files, stage a separate private package and verify backup.
CX-009 | DONE for HO-014/015 | 2026-12-31 13:14 IST | Phase 7 | HO-014 and HO-015 | Verified public main and round2-rc1 at 2578dd3. Added only a PDF binary rule to preserve Windows checkout bytes. Claude submission unchanged. Checked 18 slides, report, notes, full 192 s H.264/AAC decode, Final-2 seed 23 checksum and repeat CPU inference. 26 tests passed from public clone with 3 asset-dependent skips, all 29 passed with local assets. No training or GPU use. Separate private RoomProof_Final2_2578dd3.zip verified under team account (58 entries). Mounted private Drive copy matched SHA-256 c8022ad26f1ff7aae850bef698d0de99884a1237c76b67c815c98af82bb296ae. Cloud-side sync unconfirmed. Participant feedback, team approval and official submission remain open.
