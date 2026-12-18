from typing import NamedTuple
import torch
import torch.nn.functional as F
from huggingface_hub import hf_hub_download
from vendor.models.codec.ns3_codec import FACodecEncoderV2, FACodecDecoderV2
from roomproof import root, device


class Factors(NamedTuple):
    ids: torch.Tensor
    speaker: torch.Tensor
    length: int


class Codec:
    def __init__(self):
        self.enc = FACodecEncoderV2(out_channels=256)
        self.dec = FACodecDecoderV2(vq_dim=256, upsample_initial_channel=1024,
            use_gr_x_timbre=True, use_gr_residual_f0=True, use_gr_residual_phone=True)
        for kind, model in [('encoder', self.enc), ('decoder', self.dec)]:
            name = f'ns3_facodec_{kind}_v2.bin'
            path = root/'checkpoints'/name
            if not path.exists():
                hf_hub_download('amphion/naturalspeech3_facodec', name, local_dir=path.parent)
            model.load_state_dict(torch.load(path, map_location='cpu', weights_only=True))
            model.eval().requires_grad_(False).to(device)

    @torch.inference_mode()
    def encode(self, x):
        wav = F.pad(x, (0, -len(x)%200))[None,None]
        _, ids, _, _, speaker = self.dec(self.enc(wav), self.enc.get_prosody_feature(wav),
                                         eval_vq=False, vq=True)
        return Factors(ids, speaker, len(x))

    @torch.inference_mode()
    def decode(self, a, b=None, swap="reconstruction"):
        b = b or a
        content = b if swap=="content" else a
        style = b if swap=="prosody" else a
        speaker = b if swap=="speaker" else a
        ids = content.ids.clone()
        ids[:1] = F.interpolate(style.ids[:1].float(), size=ids.size(-1), mode="nearest").long()
        z = self.dec.vq2emb(ids, use_residual=swap=="reconstruction")
        return self.dec.inference(z, speaker.speaker).flatten()[:content.length]
