import torch
from torch import nn
from torchaudio.transforms import MelSpectrogram


class RoomEncoder(nn.Module):
    def __init__(self):
        super().__init__()
        self.mel = MelSpectrogram(16000,512,400,160,n_mels=80)
        blocks = []
        for i,j in zip((1,32,64,128),(32,64,128,256)):
            blocks += [nn.Conv2d(i,j,3,padding=1),nn.BatchNorm2d(j),nn.ReLU(),nn.MaxPool2d(2)]
        self.features = nn.Sequential(*blocks)
        self.head = nn.Sequential(nn.Linear(512,128), nn.ReLU(), nn.Linear(128,2), nn.Sigmoid())

    def forward(self,x):
        h = self.features(self.mel(x).clamp_min(1e-7).log().unsqueeze(1))
        p = self.head(torch.cat([h.mean((2,3)),h.std((2,3))],1))
        return torch.stack((.1+2.9*p[:,0],p[:,1]),1)
