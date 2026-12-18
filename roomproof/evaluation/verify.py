from functools import lru_cache
import re
import torch
from jiwer import wer
from roomproof import root, device


@lru_cache
def recognizer(caption):
    from transformers import pipeline
    repo = 'facebook/wav2vec2-base-960h' if caption else 'openai/whisper-small.en'
    path = root/'checkpoints'/repo.split('/')[1]
    return pipeline("automatic-speech-recognition", model=str(path) if path.exists() else repo,
                    device=device)


def transcribe(x, caption=False):
    return recognizer(caption)(x.cpu().numpy(), chunk_length_s=25)["text"].strip()


def error(ref, hyp):
    def norm(s):
        return re.sub("[^a-z' ]", " ", s.lower()).strip()
    return wer(norm(ref), norm(hyp))


@lru_cache
def ecapa():
    from speechbrain.lobes.features import Fbank
    from speechbrain.lobes.models.ECAPA_TDNN import ECAPA_TDNN
    from huggingface_hub import hf_hub_download
    net = ECAPA_TDNN(80, channels=[1024]*4+[3072], lin_neurons=192)
    path = root/'checkpoints/spkrec-ecapa-voxceleb/embedding_model.ckpt'
    if not path.exists():
        path = hf_hub_download('speechbrain/spkrec-ecapa-voxceleb',path.name)
    net.load_state_dict(torch.load(path, weights_only=True, map_location="cpu"))
    return Fbank(n_mels=80).to(device), net.eval().to(device)


@torch.inference_mode()
def embedding(x):
    bank, model = ecapa()
    features = bank(x[None])
    return model(features-features.mean(1,keepdim=True)).flatten()


def verify(x, y, reference=""):
    original, reconstructed = transcribe(x), transcribe(y)
    return dict(original=original, reconstructed=reconstructed, reference=reference,
                transcript_disagreement=error(original,reconstructed),
                original_wer=error(reference,original) if reference else None,
                reconstructed_wer=error(reference,reconstructed) if reference else None,
                speaker_cosine=float(torch.cosine_similarity(embedding(x),embedding(y),dim=0)))
