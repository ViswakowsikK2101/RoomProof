# RoomProof phase handoff

20 December 2026. Phase 2 complete. Phase 3 authorized up to the report checkpoint. See runs/STATUS.md for the latest verified block. Stop before Phase 4. Use the project root and .venv Python. Preserve runs, datasets/v2parts, checkpoints and the original evaluation directory.

## Saved state

- Original pilot archived in runs/pilot.zip. Keep its 400 interventions separate from V2.
- V2 development comparison finished. Twelve best checkpoints and matching latest states are under runs/v2/smoke. The selected CNN seed is 23.
- The active rehearsal is runs/v2/smoke/cnn-23/34a8f9156929. The earlier four-pair diagnostic is a separate design and must not be added.
- Phase 2 verified 2,776 training clips from 27 speakers (36,011.72 seconds), 501 validation clips from 40 speakers (3,604.94 seconds) and 325 measured responses. No shared speakers across train, validation and test. See runs/v2/main/data.json and data_checks.json. The 768 MiB training archive prefix is a bandwidth-limited sample.
- Three-page faculty PDF and editable Word file are in faculty. The consent and listening protocol is V2_PROTOCOL.md.

## Next sessions

1. Data preparation complete. Recheck with `.venv\Scripts\python.exe check_progress.py --data` if needed.
2. Resume the CPU rehearsal in blocks with `.venv\Scripts\python.exe assess.py --smoke --count 50`, then 60, 70, 80, 90 and 100. Counts are cumulative. Verify the same run ID, complete JSON and NPZ pairs and no duplicate IDs after each block. After 100 run `.venv\Scripts\python.exe v2_report.py smoke`.
3. Train the main models in limited blocks after reviewing the rehearsal. Use `.venv\Scripts\python.exe experiment.py --all --steps 25` and raise the cumulative limit by multiples of 25. Resume with unchanged manifests, mode, seed and validation interval. Verify checkpoint and validation loss after each block. Confirm a compute budget before premium GPU training.
4. Once a candidate beats both constant baselines, run `.venv\Scripts\python.exe assess.py --count 10` and increase the cumulative limit by 10 per block. Verify 100 final pairs, 400 swaps and 100 matched controls. Never pool these with rehearsal scores.
5. Collect consented classroom recordings and accessibility feedback. Keep human results separate until collected.
6. Run `.venv\Scripts\python.exe v2_report.py main`. Validate the report, deck, video, source archive and clean installation. Review public files before publishing a revision.

At each stopping point record model, seed, checkpoint path, completed count, failed checks, next command and compute used. No A100 run was launched during this revision.
