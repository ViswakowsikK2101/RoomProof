# Interface contract

Proposed baseline for Claude Code review. Append agreement or change requests in HANDOFF.md before changing application-facing behavior.

| Operation | Baseline |
|---|---|
| Audio | Mono float waveform at 16 kHz via preprocessing.read |
| Codec | Codec.encode returns Factors(ids, speaker, length). Preserve codebook ordering and include any proposed changes in the handoff. |
| Room | Model accepts a batched waveform and returns T60 in seconds and wet mix in [0, 1]. |
| Swap | Existing controlled speech_swap, apply_room and measured_room returns a tensor. App records operation and source roles. |
| Verification | Structured scores with metric names, comparable conditions, units and reference provenance. Missing values use JSON null. |
| Model | Configurable local checkpoint. Handoff identifies model version, architecture, seed, data split and SHA-256 hashes. |
| Evaluation | Versioned files described in MASTER_PLAN.md under runs/handoff/<run-id>. Include stage, units and optimization direction. |

Keep training independent of Gradio. Preserve the existing interfaces through adapters if contracts change. Label pilot, rehearsal, diagnostics and final results individually.
