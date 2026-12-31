# RoomProof room encoder, CNN seed 23

Estimates two room values from mono 16 kHz speech: decay time (T60, 0.1 to 3.0 s) and wet mix (0 to 1). 454,722 parameters, trained from scratch by Team Abhimanyu.

```python
from roomproof.interface.views import released_model
from roomproof.audio.preprocessing import read
decay, wet = released_model()(read("speech.wav")[None])[0]
```

- **Training:** 2,776 LibriSpeech train-clean-100 clips (CC BY 4.0), 27 speakers, simulated rooms from 0.2 to 2.6 s. Reconstruction loss, no room labels.
- **Selection:** median of three seeds on validation, frozen before the final test.
- **Test error:** decay 0.094 s in simulated rooms and 0.086 s in 75 measured rooms from 0.2 to 1.8 s. Wet mix 0.052.
- **Limits:** decay reads about 0.06 s high and wet mix 0.05 high in simulated rooms. Very echoey rooms are estimated badly. Tested on read English speech only.

`best.pt` is the exact file used in the final test. It also holds optimizer state and training history. Its SHA-256 is in `model_manifest.json`, whose other paths refer to the original experiment folder.
