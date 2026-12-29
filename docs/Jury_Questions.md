# Jury questions

**What did the team train?** The room encoder is a custom CNN or CNN-GRU trained using rendering and reconstruction. FACodec and the speech verification models are pretrained.

**Which data enter the loss?** Paired waveform and spectral reconstruction, consistency and variance. Synthetic acoustic labels are used for validation and baselines.

**How is factor independence tested?** Compare four interventions with matched controls, measure intended changes and preservation, and use cross-representation probes. The final study covered 100 pairs. Validation probes detected speaker information in content and prosody.

**What happens with an already reverberant source?** Applying a new filter preserves the input reverberation. Dry source speech helps isolate the applied room.

**Does the prosody operation transfer an entire speaking style?** The implemented operation changes relative voiced F0. FACodec prosody tokens are exposed separately.

**Why release the revised encoder?** In Final-2 we tested both models on the same 100 new pairs. Simulated decay error fell from 0.199 to 0.094 s. Across 75 in-range measured rooms it fell from 0.243 to 0.086 s. We mixed natural and silent endings and widened the training range.

**Where did the revision fall short?** Wet-mix error rose 0.015 against a 0.010 limit. Estimated rooms cost 6.4 WER points against a 3-point limit. Pitch correlation was 0.424, compared with about 0.5 for the donor's own recording in the same room on validation. Donor speaker cosine was only 0.372.

**Why do the speaker and pitch scores change with the reference?** Our original source-voice score was 0.782 against dry speech and pitch was 0.424. Both missed 0.85. We defined supplementary comparisons after the final test. With the same room on both sides, source similarity reached 0.983 versus 0.102 for a different speaker. Conversion to the donor voice stayed weak at 0.372. Time-aligned pitch scored 0.951 before echo and 0.759 after, versus 0.162 and 0.163 without a swap. We counted only frames voiced in both signals, covering 87% before echo and 64% after.

**What does the caption lab measure?** Word and character errors against known words and preservation of critical words, negation, numbers and time.

**Where is human evidence?** The five-person protocol is prepared. Report observations only after consented sessions.

