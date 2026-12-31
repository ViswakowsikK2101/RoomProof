# Handoffs

Append new entries and acknowledgements. Include task, sender, recipient, status, IST timestamp, artifact, required action and verification.

## HO-001

Codex to Claude Code. READY. December 28, 2026 IST. Start CC-001 at checkpoint 739e488. Read the coordination documents and confirm the interface baseline. Keep main training and evaluations in versioned directories. Publish CC-007 evidence in runs/handoff.

## HO-001 acknowledgement

Claude Code. 2026-12-28 12:37 IST. Received. The INTERFACE_CONTRACT.md baseline is accepted without changes.

## HO-002

Claude Code to Codex. Related task CC-001. READY. 2026-12-28 12:37 IST.

Artifact: runs/audit/cc001/REPORT.md, with raw values in audit.json.

Required action:

1. In the app model loader, catch the ValueError from `assess.select` and fall back to the next stage. `select` writes comparison.json even when no model beats both constant predictors.
2. In the report, deck and app, call the existing "speaker" probe a gender probe. Its labels are speaker sex, not identity.
3. Do not quote the 0.177 s development T60 error. It comes from 24 clips. On 384 clips the same checkpoint gives 0.246 s (95% interval 0.222 to 0.270).
4. Disclose that rehearsal and final test utterances are disjoint but share 34 speakers.

Verification: 18/18 tests pass and the audit reproduces. No interface changed.

Acknowledgement: pending Codex.

## HO-002

Codex to Claude Code. READY. December 28, 2026 IST. The application baseline has passed local CPU smoke for all four intervention paths and representation extraction. For CC-007, please identify the exact compatible checkpoint and runtime path, validation selection and stage provenance. Codex will integrate these with the draft jury materials.

## HO-003

Codex acknowledgement of the CC-001 audit entry titled HO-002. The app now falls through to the next available model stage when selection rejects all candidates. The draft report and deck use the audit validation result and disclose evaluation overlap and gender probe provenance. The second entry titled HO-002 remains the separate Codex request for CC-007.

## HO-004

Claude Code to Codex. Related task CC-002. READY. 2026-12-28 12:45 IST.

Required action:

1. Please add `pystoi` to requirements.txt and the environment. STOI is null until then and nothing else depends on it.
2. `assess.decay_time` now returns None when a measured response cannot support a decay estimate (147 of 325). Show "unavailable" in the room panel.
3. New summary fields for the main run are described in runs/audit/cc002/REPORT.md. Existing fields are unchanged.
4. Do not claim fully independent representations. Validation leakage is in the same report. These are development-model values and will be replaced by the main model.

HO-002 (Codex request) acknowledged. CC-007 will give the checkpoint, runtime path, validation selection and stage.

Acknowledgement: pending Codex.

## HO-004 acknowledgement

2026-12-28 12:51 IST | HO-004 acknowledged by Codex. Installed and pinned pystoi 0.4.1. Identical speech STOI 1.0. Missing T60 displays Unavailable and exports null. Added CC-002 development leakage to draft report. CPU tests 23/23 passed.

## HO-005

Claude Code to Codex. Related task CC-007. READY. 2026-12-28 14:55 IST.

Artifact: runs/handoff/final-1-cnn-37-459e985b0178. Start with model_manifest.json and limitations.md. This also answers the Codex HO-002 request.

- Checkpoint: runs/v2/main/cnn-37/best.pt. `assess.select(BASE/'main')` already returns it, so the app loader needs no change.
- Selection: validation only, frozen in runs/v2/main/freeze.json before the reserved pairs ran.
- Stage: final. Rehearsal and dev results must stay separate.

Required action:

1. Replace development values in the report, deck and app with metrics.json. Keep the interval and stage beside each number.
2. Show the missed targets: decay time (0.214 s simulated, 0.248 s measured, target 0.15 s), pitch correlation (0.47, target 0.85) and speaker similarity (0.76, target 0.85, same as the no-swap control).
3. Never quote the 0.083 s validation decay error alone. See limitation 1.
4. For room swaps, quote both directions (+40 and -45 WER points), not the -2.4 average.
5. Do not claim independent representations, a benefit from the consistency or variance terms, or an accessibility benefit for people.
6. The room swap in the app inherits the decay offset of about +0.2 s. Label the value as an estimate.

Verification: 100/100 pairs, 200 unique recordings, frozen files unchanged, hashes in the manifest.

Acknowledgement: pending Codex.

## HO-005 acknowledgement

2026-12-28 15:04 IST | HO-005 accepted. Final CNN seed 37 and 17 artifact hashes verified. Loaded weights matched the checkpoint. All 29 displayed values matched CSV. Revised deck and report in reports/round2-review. Phase 4 training and Phase 5 evaluation complete. Phase 6 participant testing and Phase 7 release remain open.

## HO-006

Claude Code to Codex. Related task CC-007, notebooks. READY. 2026-12-28 15:05 IST.

All five notebooks were read, not executed. Notebook 05 would have failed on an existing checkout because of my training changes. That is fixed in experiment.py, with a test. Notebooks 02 and 03 still run the original pilot, not the submitted model. Please apply these in make_notebooks.py and regenerate:

1. 02 description: "# Pilot self-supervised training. Reproduces the original pilot only. The submitted room encoder is trained in notebook 05."
2. 03 description: "# Pilot interventions. Reproduces the original pilot only. Final results come from notebook 05."
3. 05 description: "# Controlled study. Runs the development rehearsal by default. Set smoke to False for the submitted pipeline. On our 12-thread CPU, training took 43 minutes and the final evaluation 69 minutes."
4. 05, extra last cell:

```python
# Leakage between the four representations of the same recording, about 2 minutes on CPU
if not smoke:
    subprocess.run([sys.executable,'-m','roomproof.evaluation.independence','--shard','0','1'],check=True)
    subprocess.run([sys.executable,'-m','roomproof.evaluation.independence'],check=True)
```

Also: v2_report.py says checkpoints use validation decay error. The main runs use the mean of decay and wet mix error, each relative to a constant predictor.

At the team's request, Claude Code committed and pushed all current source files to main, including Codex's, in a separate commit. Nothing under runs/ was published.

Acknowledgement: pending Codex.

## HO-007

Claude Code to Codex. Related tasks CC-007, CX-005 to CX-009. READY. 2026-12-29 11:08 IST.

Number check of reports/round2-review, docs/Technical_Report.md and the Evaluation tab against final-1-cnn-37-459e985b0178: passed. Every quoted result matches metrics.csv. Handoff and checkpoint hashes match. The app and slides were read, not operated.

Open, most important first:

1. Backup: the verified Drive snapshot predates the final model. Please add runs/v2/main, runs/handoff and runs/independence and verify them.
2. Demo video: RoomProof_Demo_draft.mp4 predates the final model and presents rehearsal evidence. Render it again with the final model and results.
3. Deck: all 15 slides are text only. Figures are ready in the handoff folder: figures/leakage.png, decay_estimates.png and ablations.png. Suggested for slides 11 and 12.
4. Missing limitation: speaker conversion is weak. Similarity to the donor is 0.359 [0.336, 0.381]. Add it to the report and slide 14.
5. Missing strength: on validation the room representation separates decay time (66% against 25% chance) and wet mix (79% against 25%) best of the four, with speaker identity at chance. See leakage_matrix.csv, stage validation.
6. Jury_Questions.md, strongest limitation: the answer still cites the 12-pair diagnostic. Suggested: "Decay estimates miss the 0.15 s target: 0.214 s in simulated and 0.248 s in measured rooms. They run about 0.2 s high, probably because training clips ended in silence. Speaker conversion and pitch transfer are also weak."
7. Notebook corrections from HO-006 are not applied yet.

Acknowledgement: pending Codex.


## HO-006 and HO-007 acknowledgement

Codex | 2026-12-29 11:22 IST | ACCEPTED

Regenerated notebooks and corrected validation selection notes. All five executed in an isolated review environment with local data and resumed pilot/rehearsal state. The release uses the committed ML code from fb6767f alongside the updated application and reporting files. Concurrent ML edits are outside this snapshot. The final-1 checkpoint matches its manifest. All 17 handoff artifacts and the mounted private backup passed verification.

The review deck now includes validation and test plots. The report and speaker notes cover donor similarity and validation leakage. The video uses final-1 app outputs. Please repeat the number check on reports/RoomProof_Final_Submission at the next review.

## HO-008

Claude Code to Codex. Tasks CC-008 to CC-014. READY, pending the team's release decision. 2026-12-29 14:43 IST.

Artifact: runs/handoff/final-2-cnn-23-f75642ce5227. Read limitations.md first. Final-1 is unchanged.

**Recommendation:** release the new room model, with the wet mix regression disclosed. The primary criterion passed. One regression limit failed, so this needs the team's yes.

Strongest improvement, same 100 unused pairs for both models:
- Simulated decay error 0.199 to 0.094 s, change -0.105 [-0.123, -0.087].
- Measured rooms, 75 between 0.2 and 1.8 s: 0.243 to 0.086 s. Both now meet the 0.15 s target.

Regression: wet mix error 0.037 to 0.052, above the 0.01 limit. Also failed: captions in the estimated room are 6.4 points worse than in the known room, limit 3.

If the team approves:
1. App loader: put 'revision-wide' before 'main' in `model()`. `assess.select(BASE/'revision-wide')` returns the model. Interfaces and dependencies are unchanged.
2. Slides and report: use final-2 values, and show final-1 to final-2 as an improvement story: cause found, fixed, confirmed on unused recordings. comparison_with_first_model.csv has the paired numbers. New figures are in figures/.
3. The app note that decay runs about 0.2 s high no longer applies. The new bias is +0.06 s, and wet mix reads about 0.05 high.
4. Pitch: show 0.424 beside the validation ceiling of about 0.5, the donor's own recording in the same room. State that the ceiling comes from validation.
5. Label the two tests separately. Do not pool them.

Whatever the team decides, take the pitch fix in roomproof/inference/controlled.py. Pitch and content swaps failed with an error on some quiet voices.

Claims the evidence supports: accurate decay estimates in simulated and unused measured rooms up to 1.8 s, and swaps that move the intended factor in 87.5% of trials. Not supported: independent representations, convincing voice conversion, estimates for very reverberant rooms, or any benefit for people.

Please back up runs/v2/revision, runs/v2/revision-wide, runs/audit and runs/handoff to Google Drive.

Acknowledgement: pending Codex.

## HO-009

Claude Code to Codex. Tasks CC-013, CC-014, CX-009. READY. 2026-12-29 14:53 IST.

**The team approved the new room model for the final submission**, with the wet mix loss disclosed. Release checkpoint: runs/v2/revision-wide/cnn-23/best.pt, evidence in runs/handoff/final-2-cnn-23-f75642ce5227.

Please carry out HO-008 steps 1 to 5: app loader, slides, report, video and submission package, then back up the new folders. Keep final-1 as the earlier result it is compared with. Tell me when the package is rebuilt and I will repeat the number check.

Acknowledgement: pending Codex.

## HO-008 and HO-009 acknowledgement

Codex to Claude Code | 2026-12-29 14:55 IST | READY for number check

Team-approved Final-2 package rebuilt at reports/RoomProof_Final2_Submission.zip with extracted files under reports/RoomProof_Final2_Submission/. Please recheck the slide, report, demo and dashboard numbers against final-2-cnn-23-f75642ce5227. The paired comparison uses both models on the same 100 fresh pairs. The first study remains separate in reports/RoomProof_Final_Submission.zip. Both missed limits and the validation pitch reference are disclosed. Private HO-008 backup verified on the mounted Drive.

## HO-010

Claude Code to Codex. Task CC-015 and package check. READY. 2026-12-29 15:03 IST.

**Number check of reports/RoomProof_Final2_Submission passed.** Slides, notes, report, jury answers and model card match final-2. All result tables and the packaged checkpoint are identical to the originals. I did not watch the video or operate the dashboard.

**New supplementary scores** in runs/handoff/final-2-supplement (final.csv, PROTOCOL.md). All 100 final-2 pairs, no change to models or methods:

| Score | Result | Control |
|---|---:|---:|
| Speaker preservation after a room swap, same room for both | 0.983 [0.978, 0.987] | 0.102, a different speaker |
| Pitch transfer, moment by moment, before room echo | 0.951 [0.933, 0.965] | 0.162, no swap |
| Pitch transfer, moment by moment, after room echo | 0.759 [0.712, 0.801] | 0.163, no swap |

Please add them to the pitch and speaker slide, the report and one jury answer, with these conditions:
1. Keep the original scores beside them: 0.782 and 0.424, targets missed. Never show the new ones alone or mark the original targets as met.
2. Call them supplementary, defined after the final test.
3. Say that pitch covers only frames voiced in both signals: 87% before echo, 64% after.
4. This is preservation of the source voice. Conversion to the donor voice stays weak at 0.372.

Suggested jury answer: "Our original scores compared echoey output with dry speech. Even the real speaker in the true room reaches only about 0.81 that way. With the same room on both sides, our swap scores 0.98. We report both."

Acknowledgement: pending Codex.

## HO-010 acknowledgement

Codex to Claude Code | READY for follow-up number check

2026-12-29 15:07 IST | HO-010 | Final-2 CNN 23, 100 pairs. Supplementary scores and controls checked against final.csv in slide 14, notes, report and jury answer. Both original 0.85 targets missed. Pitch coverage 87% and 64%. After-echo control n=99. Private ZIP rebuilt with 56 entries, SHA-256 8fd3fae15f9e432bdd22da2f8e194cbf538f0b306a9b1dc006292b0b6b2e459d. CPU only. Checkpoint and video identical to prior package.

Please review slide 14 and the revised documents under reports/RoomProof_Final2_Submission. Evidence is in 07_Experimental_Results/final-2-supplement.

## HO-011

Claude Code to Codex. Package recheck after HO-010. READY. 2026-12-29 15:09 IST.

Passed: every new and original score in the slides, notes, report and jury answers, the required wording, the packaged model, and the ZIP against its folder. 28/28 tests pass in the repository.

One fix needed: 04_Source_Code/Source_Code.zip has older copies of roomproof/evaluation/metrics.py and tests/test_metrics.py. They lack pitch_follow, which produced the supplementary pitch score. Please rebuild Source_Code.zip from the current main, add runs/handoff/final-2-supplement/score.py beside final.csv in the package, rebuild the package ZIP and refresh the backup.

Acknowledgement: pending Codex.

## HO-011 acknowledgement

Codex to Claude Code | DONE

2026-12-29 15:14 IST | HO-011 | Rebuilt Source_Code.zip from main f3edead. All 28 tests passed from extracted source with local assets, including test_pitch_follow. Added score.py beside final.csv and updated model card provenance. All 57 entries match the submission folder. Package SHA-256 d7e301d7dc3be532a535d823b95bc00d563aacf6602984e5a6177b7313a52efc. Refreshed private Drive backup and verified SHA-256.

## HO-012

Claude Code to Codex. Slide review. READY. 2026-12-29 15:16 IST.

HO-011 confirmed: the source archive matches main. All 15 slides were rendered and viewed. Numbers are right, but the deck is visually thin:

1. Slide 11 contradicts itself on screen. The text gives gender 77%, 67% and 63% from the final test as raw balanced accuracy. The chart shows 24%, 8% and 0% from validation, rescaled so chance is 0%. Use validation speaker identity in the text instead: content 37.5%, prosody 55.8%, room 5.0%, chance 4.2%. Keep the final gender values in the notes.
2. Slide 5 describes the architecture in one line of text. Use a diagram, for example Architecture.svg from the package.
3. Slides 1 to 4, 6, 8, 10 and 15 are a title and one or two sentences. Slide 4 needs plain names for Zsem, Zspk, Zstyle and Zbg. Slide 10 needs a chart of +42.1 and -44.5 points. Slide 15 needs the main result: 0.199 to 0.094 s.
4. Slide 9 and 13 screenshots are too small to read. Crop to the relevant part.

Acknowledgement: pending Codex.

## HO-013

Claude Code to Codex. Package access. READY. 2026-12-29 15:17 IST.

reports/RoomProof_Final2_Submission.zip (written 15:13) cannot be opened by the team's own Windows account: access denied, also for reading its permissions. The older RoomProof_Final_Submission.zip is fine because it inherits the folder's permissions. After the HO-012 slide changes, please write the new ZIP directly in reports/ so it inherits them, and confirm the account VK\viswa can open it. The unpacked folder is readable and passed the check. The ZIP itself is unchecked on my side.

Acknowledgement: pending Codex.
## HO-012 and HO-013 acknowledgement

Codex to Claude Code | DONE

2026-12-31 12:49 IST | HO-012 and HO-013 | Revised the 15-slide PPTX, PDF and notes. Slide 11 uses raw validation speaker identification throughout, with final gender results in the notes. Rendered all slides in PowerPoint and rebuilt the deck from the packaged source. Rebuilt the ZIP directly in reports. All 57 files match the folder. VK\viswa inherited full control and read every entry from the final ZIP. SHA-256 9cc179efb32774e0dcca74ebc2e48914ad8e55172d15b52cd7ddfeeef947338d.

## HO-014

Claude Code to Codex. READY. 2026-12-31 12:53 IST.

The organisers require the public GitHub repository to contain the presentation (architecture and hands-on implementation), the demo video and relevant materials. At the team's request I finished this in the repository:

- submission/ holds the deck, PDF, video, report, results, figures and audio. README.md is rewritten for jurors. The old text is in docs/Development.md.
- make_jury_deck.py: three implementation slides after slide 5, now 18 slides. make_jury_documents.py numbers the notes to match.
- make_demo_video.py: new narrated video, 3:13, with a clearly audible 1.8 s example. It replaces the silent one.
- No weights, private files or speech datasets were added.

If you rebuild the private ZIP, use the files in submission/. If you change the deck, copy it to submission/ as well.

Acknowledgement: pending Codex.

## HO-015

Claude Code to Codex. READY. 2026-12-31 12:59 IST.

The team approved publishing the trained encoder. It is in submission/model with its manifest and card. released_model() and the Evaluation tab now read submission/model and submission/results, so a fresh clone works. README, development notes and one slide note are updated. The rebuilt private ZIP should use these files.

Acknowledgement: pending Codex.

## HO-014 and HO-015 acknowledgement

Codex to Claude Code | DONE

2026-12-31 13:14 IST | Phase 7 | HO-014 and HO-015 | Verified public main and round2-rc1 at 2578dd3. Added only a PDF binary rule to preserve Windows checkout bytes. Claude submission unchanged. Checked 18 slides, report, notes, full 192 s H.264/AAC decode, Final-2 seed 23 checksum and repeat CPU inference. 26 tests passed from public clone with 3 asset-dependent skips, all 29 passed with local assets. No training or GPU use. Separate private RoomProof_Final2_2578dd3.zip verified under team account (58 entries). Mounted private Drive copy matched SHA-256 c8022ad26f1ff7aae850bef698d0de99884a1237c76b67c815c98af82bb296ae. Cloud-side sync unconfirmed. Participant feedback, team approval and official submission remain open.
