# Second final test: results and limits

New model: runs/v2/revision-wide/cnn-23. First model: runs/v2/main/cnn-37. Same 100 unused pairs, rooms and excitation. Criteria were written first in PROTOCOL.md.

## Against the protocol

| Criterion | First model | New model | Change (95%) | Result |
|---|---:|---:|---:|---|
| Primary: simulated T60 MAE falls | 0.199 s | 0.094 s | -0.105 [-0.123, -0.087] | Pass |
| T60 MAE at most 0.15 s, simulated | 0.199 s | 0.094 s | | Pass |
| T60 MAE at most 0.15 s, 75 measured rooms from 0.2 to 1.8 s | 0.243 s | 0.086 s | -0.157 [-0.184, -0.128] | Pass |
| Wet mix MAE rises by at most 0.01 | 0.037 | 0.052 | +0.015 [0.011, 0.019] | **Fail** |
| Control WER rises by at most 0.03 | 31.1% | 29.5% | -1.6 points [-4.1, 0.9] | Pass |
| Room swap WER rises by at most 0.03 | 29.2% | 28.3% | -0.9 points [-3.5, 1.6] | Pass |
| Source similarity falls by at most 0.02 | 0.778 | 0.782 | +0.004 [-0.002, 0.010] | Pass |
| Room swap WER within 3 points of the known room | +7.4 points | +6.4 points [3.8, 9.2] | | **Fail** |

## Limits

1. **Wet mix got worse.** The new model estimates it 0.05 too high on average. Validation showed only a 0.001 rise, so validation missed this.
2. **Estimated rooms still cost captions.** Speech in the estimated room has 6.4 points more word errors than in the true target room. The first model had 7.4.
3. **Very reverberant rooms still fail.** 3 measured rooms outside 0.2 to 1.8 s have a 3.9 s error.
4. **Pitch correlation with the donor is 0.424 against the 0.85 target.** On validation, the donor's own recording in the same room scored about 0.5, so 0.85 is not a realistic goal after rendering. The method is unchanged from the first test.
5. **Speaker conversion is weak:** donor similarity 0.372, against about 0.81 for the donor's own recording on validation. Room swap source similarity is 0.782 against 0.85, the same as without a swap (0.780).
6. **Leakage remains.** Content and prosody codes reveal speaker identity on validation. In this test, gender could be read from content (77%), prosody (67%) and room (63%) with chance at 50%. The earlier validation study had room at chance.
7. **Room swap success (100%) is judged by our own encoder.** The independent check compares the decay measured from the applied filter with the known target: 0.095 s error [0.078, 0.113].
8. **Caption details have small counts.** Negations: 20/20 clean, 18/22 after a room swap. Counts include trials where either text has a negation. No clip contained a number. Time words appear in 1 to 5 trials, too few to interpret.
9. Many test-clean speakers also appeared in earlier stages. The recordings and measured rooms did not. Intervals ignore repeated speakers.
10. Test clips are up to 4.4 s here and 4.0 s in the first test, so compare models within this test, not across tests.
11. Measured rooms without a reliable decay (147 of 325) were excluded beforehand. No classroom recordings or participants are included.

## Rejected attempts

- Mixed endings with rooms up to 1.8 s: 0.127 s on validation against 0.113 s for the chosen model. The difference may be chance (-0.033 to +0.004).
- Six pitch and speaker variants. None met its rule. See runs/audit/cc011/REPORT.md.
