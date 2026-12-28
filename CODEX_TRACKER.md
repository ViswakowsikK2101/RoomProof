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
- Status: REVIEW
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Gradio dashboard built. CPU smoke exercised all four swaps and control.
- Updated: 2026-12-28 IST
- Next action: Review keyboard navigation and responsiveness.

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
- Status: REVIEW
- Dependencies: CX-003
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Offline caption sweep passed during the draft demo run. Word alignment and JSON export generated.
- Updated: 2026-12-28 IST
- Next action: Review keyboard navigation and confirm participant workflow.

## CX-005 — Prepare architecture diagrams and technical documentation

- Priority: P0
- Status: REVIEW
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Technical report and diagrams under docs; draft report PDF and Architecture.svg generated.
- Updated: 2026-12-28 IST
- Next action: Review final PDF layout.

## CX-006 — Prepare jury presentation

- Priority: P0
- Status: REVIEW
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Generated an editable 15-slide draft with notes and corresponding PDF.
- Updated: 2026-12-28 IST
- Next action: Review slide layout and speaker notes.

## CX-007 — Produce the demonstration video

- Priority: P0
- Status: IN_PROGRESS
- Dependencies: CC-007 and application verification
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Draft offline video rendered from real app outputs.
- Updated: 2026-12-28 IST
- Next action: Capture final dashboard footage and replace development results after CC-007.

## CX-008 — Coordinate usability testing

- Priority: P1
- Status: BLOCKED
- Dependencies: CX-001
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Worksheet, participant instructions, observer tasks and aggregation template prepared.
- Updated: 2026-12-28 IST
- Next action: Team supplies consenting participants.

## CX-009 — Integration and release

- Priority: P0
- Status: IN_PROGRESS
- Dependencies: CC-007 and application verification
- Files owned: See MASTER_PLAN.md ownership and task scope.
- Acceptance criteria: See matching MASTER_PLAN.md task.
- Evidence: Release checklist and jury questions drafted.
- Updated: 2026-12-28 IST
- Next action: Final model verified. Complete browser checks, notebook execution and release packaging.



CX-002 / CX-009 | 2026-12-28 12:49 IST | IN_PROGRESS | HO-004 dependency and room display integration.
CX-002 / CX-009 | DONE for HO-004 | 2026-12-28 12:51 IST | HO-004 acknowledged by Codex. Installed and pinned pystoi 0.4.1. Identical speech STOI 1.0. Missing T60 displays Unavailable and exports null. Added CC-002 development leakage to draft report. CPU tests 23/23 passed.
CX-002 / 005 / 006 / 009 | 2026-12-28 15:02 IST | IN_PROGRESS | Verify and integrate HO-005.
2026-12-28 15:04 IST | HO-005 accepted. Final CNN seed 37 and 17 artifact hashes verified. Loaded weights matched the checkpoint. All 29 displayed values matched CSV. Revised deck and report in reports/round2-review. Phase 4 training and Phase 5 evaluation complete. Phase 6 participant testing and Phase 7 release remain open.
