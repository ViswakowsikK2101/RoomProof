
# RoomProof — Codex and Claude Code Joint Execution Plan

**Team:** Abhimanyu  
**Competition:** Samsung Innovation Campus AI Hackathon 2026–27  
**Round:** 2 — Design & Prototype  
**Official deadline:** January 3, 2027  
**Internal submission deadline:** January 2, 2027  
**Available development time:** December 28 – January 2  
**Shared workspace:** `RoomProof`

## 1. Primary objective

Our objective is to maximize Team Abhimanyu's chances of qualifying for the next round by delivering a technically credible, reproducible and memorable working prototype.

According to the [SIC Hackathon overview](SIC_Hackathon_Overview.pdf), 10 teams out of 30 advance from Round 2.

I also reviewed the original [Problem Statement 3](Problem_Statement_3.pdf). It identifies several evaluation requirements that our current implementation has yet to fully address.

Both agents will prioritize five things:

1. Independently controllable audio representations.
2. A genuine custom machine learning contribution.
3. Measured evidence of representation independence.
4. A convincing interactive demonstration.
5. Professional documentation that the jury can understand and reproduce.

The accessibility application will demonstrate the practical value of our research.

---

## 2. Current project position

| Phase | Status |
|---|---|
| Phase 1 — Architecture and corrections | ✅ Complete |
| Phase 2 — Dataset preparation | ✅ Complete |
| Phase 3 — Controlled rehearsal | ✅ Complete |
| Phase 3.5 — Diagnostics and corrections | ✅ Complete |
| Phase 4 — Main training | 🔴 Pending |
| Phase 5 — Final evaluation | 🔴 Pending |
| Phase 6 — Accessibility testing | 🔴 Pending |
| Phase 7 — Final submission | 🔴 Pending |

**Latest verified Git checkpoint:** `739e488`

### Existing resources

- Python 3.11 environment and 18 passing tests.
- Frozen FACodec V2 integration.
- Custom CNN and CNN-GRU architectures.
- Twelve development training checkpoints.
- Ten hours of training speech and one hour of validation speech.
- 325 measured room impulse responses.
- Two previous experimental studies and Phase 3.5 diagnostics.
- Functional Gradio prototype.
- Five notebooks.
- Preliminary reports, presentation and demonstration video.
- [Public GitHub repository](https://github.com/ViswakowsikK2101/RoomProof).

The main training directory currently contains the dataset manifests only. Main training has not started.

The twelve private backup files are visible on the personal Google Drive mount. Complete checksum verification remains pending.

---

## 3. Division of responsibilities

As requested, Claude Code will own machine learning and evaluation. Codex will own the application, demonstration, jury materials and integration.

| Responsibility | Codex | Claude Code |
|---|:---:|:---:|
| Project coordination | ✅ | |
| Dataset integrity and ML preprocessing | | ✅ |
| Model architecture | | ✅ |
| Training and optimization | | ✅ |
| Colab GPU management | | ✅ |
| Acoustic renderer | | ✅ |
| Factor manipulation algorithms | | ✅ |
| Evaluation metrics | | ✅ |
| Ablation studies | | ✅ |
| Leakage analysis | | ✅ |
| Dashboard development | ✅ | |
| Audio visualizations | ✅ | |
| Caption accessibility interface | ✅ | |
| Application integration | ✅ | |
| Human usability test coordination | ✅ | |
| Architecture diagrams | ✅ | |
| Technical report | ✅ | |
| PowerPoint presentation | ✅ | |
| Demonstration video | ✅ | |
| Jury questions and answers | ✅ | |
| GitHub release management | ✅ | |
| Google Drive backup verification | ✅ | |
| Final submission packaging | ✅ | |

Neither agent will independently implement the other agent's responsibilities.

---

## 4. Shared Markdown coordination system

The first implementation step will create the following files inside the existing RoomProof directory.

```text
RoomProof/
├── AGENTS.md
├── CLAUDE.md
├── PROJECT_CONTEXT.md
├── MASTER_PLAN.md
├── CODEX_TRACKER.md
├── CLAUDE_TRACKER.md
├── HANDOFF.md
├── INTERFACE_CONTRACT.md
├── PHASES.md
├── DIAGNOSTICS.md
├── V2_PROTOCOL.md
└── runs/
    └── STATUS.md
```

### Purpose of each file

| File | Purpose | Owner |
|---|---|---|
| `CLAUDE.md` | Claude Code's automatic startup instructions | Codex initializes, Claude maintains |
| `AGENTS.md` | Codex's persistent working instructions | Codex |
| `PROJECT_CONTEXT.md` | Complete project explanation for both agents | Codex |
| `MASTER_PLAN.md` | Schedule, dependencies, priorities and overall progress | Codex |
| `CODEX_TRACKER.md` | Dedicated Codex task progress | Codex exclusively |
| `CLAUDE_TRACKER.md` | Dedicated Claude task progress | Claude exclusively |
| `HANDOFF.md` | Requests, dependencies and completed handoffs | Both, append-only |
| `INTERFACE_CONTRACT.md` | Agreed ML, application and artifact interfaces | Codex maintains after agreement |
| `PHASES.md` | Long-term project recovery and phase history | Codex |
| `runs/STATUS.md` | Generated experimental checkpoint status | Automated verification |

### Contents of PROJECT_CONTEXT.md

This will be a self-contained technical briefing for Claude Code covering:

- Competition details and team information.
- Original problem statement and success criteria.
- Why RoomProof exists.
- Accessibility motivation.
- Original architecture and subsequent revisions.
- Technical justification for FACodec V2.
- Custom CNN and CNN-GRU implementation.
- Self-supervised learning requirements.
- Dataset composition and locations.
- Completed experiments and measured results.
- Diagnosed failures and unsuccessful approaches.
- Existing model checkpoint locations.
- Outstanding research challenges.
- Available hardware and compute budget.
- Directory structure and execution commands.
- Submission requirements and deadline.
- Strict ownership boundaries between both agents.

Claude Code should be able to understand the project without reading our previous ChatGPT conversations.

The shared files will exclude private credentials, Google account details, consent records and sensitive file identifiers. A private recovery note under `runs/` will contain account-specific backup information.

---

## 5. Rules preventing duplicate work

Both agents will follow the same coordination procedure.

### Before beginning a session

1. Read the project context.
2. Read the master plan.
3. Read both agents' trackers.
4. Read pending handoffs.
5. Inspect Git status and existing changes.
6. Claim an assigned task in the agent's own tracker.
7. Verify its dependencies are complete.

### During execution

Every task will have a unique identifier.

| Identifier | Responsibility |
|---|---|
| `CX-001` onward | Codex |
| `CC-001` onward | Claude Code |

Each tracker will use the following fields:

| Field | Description |
|---|---|
| Task ID | Unique identifier |
| Task | Work to complete |
| Priority | P0, P1 or P2 |
| Status | TODO, IN_PROGRESS, BLOCKED, REVIEW, DONE |
| Dependencies | Required preceding tasks |
| Files owned | Files the agent may modify |
| Acceptance criteria | Conditions for completion |
| Evidence | Test results and generated artifacts |
| Updated | Date and time in IST |
| Next action | Exact restart point |

### File ownership

**Claude Code exclusively owns:**

- `roomproof/models/`
- `roomproof/training/`
- `roomproof/audio/`
- `roomproof/evaluation/`
- `roomproof/inference/`
- Training and evaluation scripts, including `experiment.py`, `assess.py`, `report.py`, `diagnose.py` and data preparation.
- ML-specific tests and experimental outputs.
- Training, inference and evaluation notebook content.

**Codex exclusively owns:**

- `app.py`
- `roomproof/interface/`
- Dashboard and accessibility tests.
- Presentation and report generation.
- Demo assets and documentation.
- Release packaging.
- Repository-level dependency configuration.
- Notebook generation and integration, with ML cells supplied by Claude.
- Coordination and project recovery documents.

### Shared repository protection

- Both agents use the existing RoomProof project directory.
- No duplicate repository or competing project implementation.
- No simultaneous edits to the same file.
- Agents stage explicit file paths only.
- Neither agent uses `git add .`, destructive resets or automatic cleanup of the other agent's work.
- Claude records dependency-change requests in `HANDOFF.md`. Codex applies them.
- Codex alone manages public pushes and final releases.
- Experimental outputs use separate versioned directories.
- Existing pilot and rehearsal results remain immutable.
- A task requiring another agent's file becomes a handoff request.
- Only one agent performs resource-intensive model execution at a time.

### Handoff example

```markdown
## HO-001

From: Claude Code
To: Codex
Related task: CC-006
Status: READY
Timestamp: 29 December 2026, 16:30 IST

Completed:
Main CNN checkpoint selected through validation.

Artifact:
runs/v2/main/<model-seed>/best.pt

Required action:
Integrate the selected model into the dashboard.

Verification:
Model loading and reference inference passed.

Acknowledgement:
Pending Codex review.
```

The receiving agent appends an acknowledgement. It does not rewrite the originating agent's entry.

---

# 6. Claude Code — Machine learning and research tasks

## CC-001 — Audit the existing implementation

**Priority:** P0  
**Target:** December 28

- Read the original problem statement and project context.
- Verify all existing checkpoints and dataset manifests.
- Review training losses, feature extraction and model selection.
- Identify differences between the rehearsal and corrected inference paths.
- Confirm training and validation speaker separation.
- Preserve the existing 18-test baseline.

**Completion criteria:** A reproducible ML audit with identified defects, proposed corrections and verification results.

## CC-002 — Complete missing evaluation requirements

**Priority:** P0  
**Target:** December 28–29

The official problem statement explicitly identifies evaluation methods that require additional implementation.

| Metric | Current position | Required action |
|---|---|---|
| Speaker classification accuracy | Partial | Complete |
| Speaker macro-F1 | Implemented | Validate |
| Cross-representation leakage | Partial | Strengthen |
| WER and CER | Implemented | Validate |
| RIR NMSE | Pilot implementation | Integrate into revised evaluation |
| T60 MAE | Implemented | Improve |
| Energy decay comparison | Partial | Add frequency-dependent EDR |
| SI-SNR | Missing | Implement |
| STOI | Missing | Add if dependency permits |
| MIG | Missing | Implement where valid labels exist |
| SAP | Missing | Implement where valid labels exist |
| Swap consistency | Partial | Define and calculate |
| Confidence intervals | Partial | Extend |

Use the same input recording when extracting all four representations for the primary independence evaluation. Keep the existing dry-speech controlled experiment as a separate diagnostic.

For MIG and SAP, document factor labels, representation aggregation and estimator assumptions. Use synthetic acoustic labels and available evaluation metadata. Report unsupported factors as unavailable when legitimate ground truth is absent.

## CC-003 — Improve training stability

**Priority:** P0  
**Target:** December 29

- Investigate T60 regression towards average values.
- Validate temporal information preservation.
- Review consistency and variance loss weighting.
- Verify non-collapsed prediction distributions.
- Improve checkpoint selection and early stopping.
- Preserve the self-supervised learning constraint.
- Avoid feeding explicit room labels into the proposed model's training loss.

Use the existing CNN as the primary candidate. Retain CNN-GRU and the existing ablations for comparison.

## CC-004 — Conduct main GPU training

**Priority:** P0  
**Target:** December 29

Maximum authorized GPU budget is **60 minutes of Colab GPU runtime in total**.

| Allocation | Purpose |
|---|---|
| 5 minutes | Runtime and throughput verification |
| 30 minutes | Main CNN training |
| 15 minutes | CNN-GRU and ablation comparisons |
| 5 minutes | Validation and checkpoint selection |
| 5 minutes | Checkpoint synchronization and disconnection |

Prepare dependencies and data before GPU allocation wherever possible.

- Prefer A100 if available, with L4 or T4 as fallback.
- Record the actual accelerator and elapsed GPU time.
- Save checkpoints at each validation interval and at least every five minutes.
- Begin with a 25-update diagnostic block.
- Continue in resumable blocks.
- Preserve three-seed comparisons where the available compute permits.
- At minute 55, stop starting new training work.
- Disconnect before the 60-minute limit.
- Continue unfinished comparisons on CPU if necessary.

The approved duration does not authorize purchasing additional credits.

## CC-005 — Validate four-factor independence

**Priority:** P0  
**Target:** December 29–30

- Demonstrate that changing content changes the intended words.
- Measure speaker preservation and donor similarity.
- Verify pitch-contour transfer independently of word preservation.
- Quantify room-transfer accuracy.
- Test residual source-room leakage.
- Validate the measured-room pathway.
- Compare reconstructed and original audio.
- Document remaining limitations of pitch-only manipulation and blind room estimation.

## CC-006 — Final controlled evaluation

**Priority:** P0  
**Target:** December 30–31

- Freeze the selected checkpoint before final evaluation.
- Use the reserved 100 recording pairs.
- Complete 400 interventions and 100 matched controls.
- Run measured-room evaluation.
- Generate cross-probe metrics and confidence intervals.
- Report all model comparisons.
- Save intermediate results after every pair.
- Verify progress every ten pairs.

If no candidate beats both constant predictors, preserve that finding and deliver the strongest validated prototype with its limitations clearly disclosed.

## CC-007 — Deliver ML artifacts to Codex

**Priority:** P0  
**Target:** December 31

Claude must provide a versioned handoff containing:

```text
runs/handoff/<run-id>/
├── model_manifest.json
├── metrics.json
├── metrics.csv
├── training_history.csv
├── ablations.csv
├── leakage_matrix.csv
├── intervention_results.csv
├── environment.json
├── examples/
├── figures/
└── limitations.md
```

The manifest must identify the selected checkpoint, architecture, seed, dataset, model version, evaluation split and SHA-256 hashes.

All numerical claims must be traceable to these artifacts.

---

# 7. Codex — Application, presentation and integration tasks

## CX-001 — Establish the coordination system

**Priority:** P0  
**Target:** December 28

- Create all shared Markdown documents.
- Initialize both task trackers.
- Establish ownership boundaries and interface contracts.
- Record the current Git checkpoint and experimental state.
- Prepare Claude Code's startup instructions.
- Complete private Google Drive backup verification and record the verified outcome.

## CX-002 — Redesign the RoomProof dashboard

**Priority:** P0  
**Target:** December 28–29

Build a professional research demonstration using the existing Gradio implementation.

### Proposed application sections

| Section | Function |
|---|---|
| Overview | Project purpose and interactive introduction |
| Audio analyser | Recording, upload, waveform and spectrogram |
| Representation explorer | Inspect all four extracted representations |
| Factor manipulation | Controlled swapping between recordings |
| Caption robustness lab | Compare caption failures under acoustic changes |
| Evaluation dashboard | Display real experimental results |
| Export | Download audio, metrics and comparison data |

The dashboard should communicate the central idea within the first 30 seconds of use.

Include:

- Clearly labelled input recordings.
- Original and modified playback.
- Visible indication of the selected factor.
- Before-and-after transcripts.
- Highlighted caption differences.
- Acoustic parameter visualization.
- Clear warnings about unsupported or unreliable operations.
- Keyboard navigation and readable contrast.
- Loading states and actionable error messages.
- A reliable demonstration mode using approved example recordings.

Development will initially use existing local checkpoints and rehearsal results. Claude's main checkpoint will be integrated after its handoff.

## CX-003 — Build the representation explorer

**Priority:** P0  
**Target:** December 29

The original problem statement requires the system to output four representations.

The application must expose them directly.

| Representation | User-facing visualization |
|---|---|
| Zsem | Semantic token sequence and transcript |
| Zspk | Speaker embedding and similarity comparison |
| Zstyle | Pitch contour and prosody tokens |
| Zbg | Estimated T60, wet mix and decay visualization |

Provide downloadable representations and explain why discrete or continuous representations were selected.

The current implementation's pitch-transfer mechanism must be clearly distinguished from FACodec's prosody token representation.

## CX-004 — Strengthen the accessibility demonstration

**Priority:** P0  
**Target:** December 29–30

Develop a memorable classroom scenario using sentences such as:

> Do not submit the assignment after 5 PM.

Demonstrate how captioning errors can alter important instructions.

Display:

- Original and generated captions.
- Insertions, substitutions and omissions.
- Word and character error rates.
- Number and time preservation.
- Negation preservation.
- Critical keyword accuracy.

Show measured outcomes even when a selected example produces no caption error.

## CX-005 — Prepare architecture diagrams and technical documentation

**Priority:** P0  
**Target:** December 30

Create:

- System architecture diagram.
- Training pipeline diagram.
- Inference and factor-swapping diagram.
- Dataset preparation workflow.
- Evaluation methodology diagram.
- Pretrained versus custom model contribution table.
- Reproducible installation instructions.

The technical report will distinguish:

- Existing pretrained technology.
- Team-developed components.
- Experimental methodology.
- Measured improvements.
- Unresolved technical limitations.

## CX-006 — Prepare jury presentation

**Priority:** P0  
**Target:** December 30–31

Prepare an editable presentation and corresponding PDF.

### Proposed presentation structure

| Slide | Content |
|---|---|
| 1 | RoomProof and Team Abhimanyu |
| 2 | Problem statement and motivation |
| 3 | Real-world classroom example |
| 4 | Four interpretable representations |
| 5 | Proposed architecture |
| 6 | Custom room encoder |
| 7 | Self-supervised learning methodology |
| 8 | Dataset and experimental design |
| 9 | Live prototype demonstration |
| 10 | Factor intervention experiments |
| 11 | Disentanglement and leakage analysis |
| 12 | Model comparisons and ablations |
| 13 | Accessibility application |
| 14 | Limitations and future development |
| 15 | Contributions and conclusion |

Include speaker notes and a shorter presentation route if the official presentation time requires it.

## CX-007 — Produce the demonstration video

**Priority:** P0  
**Target:** December 31

Produce a concise two-to-three-minute demonstration with:

1. Problem introduction.
2. Two authorized speech recordings.
3. Representation extraction.
4. Controlled factor manipulation.
5. Audible room-transfer example.
6. Caption comparison.
7. Measured evaluation results.
8. Team contribution summary.

Use real application recordings and experimental outputs. Include captions and maintain a locally playable backup.

## CX-008 — Coordinate usability testing

**Priority:** P1  
**Target:** December 30–31

Use the existing consent protocol and prepare:

- Participant information and consent instructions.
- Five-person testing worksheet.
- Task completion measurements.
- Accessibility feedback form.
- Results aggregation template.

The team will need to provide consenting participants and recordings. Neither agent will fabricate human evaluation results.

## CX-009 — Integration and release

**Priority:** P0  
**Target:** January 1–2

- Integrate Claude's selected model and metrics.
- Verify all application pages.
- Check all notebooks in a clean environment.
- Validate CPU operation and offline demonstration readiness.
- Update README and dependency configuration.
- Review the public repository for sensitive information.
- Verify Google Drive recovery artifacts.
- Produce the final submission archive.
- Prepare the public GitHub link and submission checklist.
- Prepare anticipated jury questions and answers.

The final submission form remains under the team's control.

---

# 8. Interface contract between Claude and Codex

Claude Code must preserve the existing application-facing interfaces wherever possible.

| Operation | Expected output |
|---|---|
| Audio preprocessing | Mono 16 kHz floating-point waveform |
| Representation extraction | Content tokens, speaker embedding, prosody tokens and acoustic parameters |
| Room prediction | T60 in seconds and wet mix between 0 and 1 |
| Factor swap | Generated waveform and selected operation |
| Verification | Structured metrics with reference source and units |
| Model loading | Validated checkpoint and model metadata |
| Evaluation export | Machine-readable JSON and CSV |

Additional requirements:

- Keep training code independent from dashboard code.
- Return missing metrics as explicit unavailable values.
- Record metric units and whether higher or lower is preferable.
- Distinguish pilot, rehearsal, diagnostics and final results.
- Preserve backward compatibility through adapters when interfaces change.
- Require a contract handoff before breaking existing interfaces.
- Keep model paths configurable and portable.

Codex will build the interface against the existing implementation while Claude improves the underlying models.

---

# 9. Daily execution schedule

| Date | Claude Code | Codex | Required checkpoint |
|---|---|---|---|
| **Dec 28** | ML audit, missing metrics, training preparation | Coordination files, backup verification, dashboard foundation | Responsibilities and interfaces frozen |
| **Dec 29** | Main training and model comparisons | Dashboard, representation explorer and accessibility interface | Candidate checkpoint and working demonstration |
| **Dec 30** | Model validation and controlled evaluation | Architecture diagrams, technical report and presentation | Validated model and complete application |
| **Dec 31** | Complete final experiments and evidence handoff | Integrate results, demonstration video and usability aggregation | Research and application freeze |
| **Jan 1** | Reproducibility checks and technical review | Complete presentation, GitHub release and jury preparation | Release candidate |
| **Jan 2** | Final ML verification | Submission package, link validation and final rehearsal | Submission-ready project |
| **Jan 3** | Emergency corrections only | Emergency corrections only | Official deadline |

All deadlines and tracker timestamps will use Indian Standard Time.

---

# 10. Acceptance criteria

The original engineering targets remain research objectives.

| Metric | Target |
|---|---:|
| Speaker probe macro-F1 | ≥ 0.80 |
| Non-target gender leakage | Within 5 percentage points of chance |
| T60 MAE | ≤ 0.15 s |
| Room-swap WER drift | ≤ 3 percentage points |
| Speaker preservation similarity | ≥ 0.85 |
| Pitch correlation | ≥ 0.85 |
| Controlled intervention success | ≥ 80% |
| Evaluation pairs | ≥ 100 |
| Intervention trials | ≥ 400 |
| Usability assessment | At least 4 of 5 participants |

Missing an engineering target will be reported transparently. It will not be disguised through cherry-picked examples or silently modified evaluation conditions.

### Mandatory software checks

- Existing tests continue to pass.
- All four representations can be extracted.
- All four manipulation operations execute.
- Invalid audio receives meaningful feedback.
- Repeated inference works without restarting.
- Checkpoint recovery works after interruption.
- Dashboard values match exported metrics.
- Public repository contains no private recordings or credentials.
- Demonstration works without relying on a live Colab connection.
- Every published result identifies its experimental source.

---

# 11. Credit preservation and recovery strategy

Both agents will operate in checkpointed sessions.

- Complete one assigned work block at a time.
- Save training state every five minutes or validation interval.
- Save evaluation results after every recording pair.
- Update the owning tracker after every completed task.
- Record cumulative compute consumption.
- Preserve previous experimental checkpoints.
- Keep private model weights and experimental results outside the public repository.
- Resume incomplete tasks from verified artifacts.
- Avoid repeating experiments solely because a conversation ended.
- Stop the GPU runtime within the agreed 60-minute budget.

If either agent exhausts its usage limit, the other agent can continue its independent responsibilities. Taking ownership of unfinished work requires an explicit tracker reassignment.

---

# 12. Final submission structure

```text
RoomProof_Final_Submission/
├── 01_Presentation/
│   ├── RoomProof_Round2.pptx
│   └── RoomProof_Round2.pdf
├── 02_Demonstration/
│   ├── RoomProof_Demo.mp4
│   └── Audio_Examples/
├── 03_Technical_Report/
│   ├── Technical_Report.pdf
│   └── Architecture.svg
├── 04_Source_Code/
│   ├── README.md
│   ├── requirements.txt
│   └── Source_Code.zip
├── 05_Notebooks/
├── 06_Model_Artifacts/
│   ├── Model_Card.md
│   └── Checkpoint_Manifest.json
├── 07_Experimental_Results/
│   ├── Metrics.csv
│   ├── Ablation_Results.csv
│   ├── Leakage_Analysis.csv
│   └── Figures/
├── 08_Jury_Preparation/
│   ├── Expected_Questions.pdf
│   └── Presentation_Notes.pdf
└── Submission_Checklist.md
```

Trained custom weights will be provided through an appropriately authorized artifact location, with tested retrieval instructions. Pretrained components will be documented according to their respective terms.

---

# 13. Instructions for starting Claude Code

Once the coordination documents have been created, open Claude Code in:

```text
RoomProof
```

Give Claude Code the following initial instruction:

> Read CLAUDE.md, PROJECT_CONTEXT.md, MASTER_PLAN.md, INTERFACE_CONTRACT.md, CODEX_TRACKER.md, CLAUDE_TRACKER.md and HANDOFF.md before performing any work.
>
> You are responsible for the machine learning, acoustic modelling, training and scientific evaluation of RoomProof for Samsung Innovation Campus Round 2.
>
> Codex is simultaneously responsible for the dashboard, demonstration, presentation, documentation and final integration.
>
> Work exclusively within your assigned files. Start with CC-001. Preserve existing checkpoints, maintain your dedicated tracker, communicate dependencies through HANDOFF.md and follow the approved compute budget.
>
> Our objective is to qualify for the next round through a technically rigorous, reproducible and convincing prototype. Every performance claim must be supported by actual evidence.

---

# 14. Immediate implementation order

When this plan is executed, the first actions will be:

1. Create the shared Markdown coordination documents.
2. Populate Claude Code's complete project context.
3. Initialize both agents' dedicated trackers.
4. Establish interface contracts and ownership boundaries.
5. Verify the pending Google Drive backup.
6. Begin Codex's dashboard and demonstration work.
7. Allow Claude Code to begin its independent ML work using the same repository.

The first checkpoint will be reached when both agents have clear, non-overlapping responsibilities and can independently resume their assigned work.

**The project will remain checkpoint-driven throughout the remaining six days, with January 2 designated as the submission-ready date.**


