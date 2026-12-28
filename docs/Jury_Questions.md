# Jury questions

**What did the team train?** The room encoder is a custom CNN or CNN-GRU trained using rendering and reconstruction. FACodec and the speech verification models are pretrained.

**Which data enter the loss?** Paired waveform and spectral reconstruction, consistency and variance. Synthetic acoustic labels are used for validation and baselines.

**How is factor independence tested?** Compare four interventions with matched controls, measure intended changes and preservation, and use cross-representation probes. The final study covered 100 pairs. Validation probes detected speaker information in content and prosody.

**What happens with an already reverberant source?** Applying a new filter preserves the input reverberation. Dry source speech helps isolate the applied room.

**Does the prosody operation transfer an entire speaking style?** The implemented operation changes relative voiced F0. FACodec prosody tokens are exposed separately.

**What is the strongest limitation in the current evidence?** The diagnostic subset showed better intelligibility for content and pitch intervention, with reduced source speaker similarity for content. Blind T60 error exceeded the target.

**What does the caption lab measure?** Word and character errors against known words and preservation of critical words, negation, numbers and time.

**Where is human evidence?** The five-person protocol is prepared. Report observations only after consented sessions.

