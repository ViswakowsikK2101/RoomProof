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


class Temporal(nn.Module):
    def __init__(self):
        super().__init__()
        self.mel = MelSpectrogram(16000,512,400,160,n_mels=80)
        self.features = nn.Sequential(
            nn.Conv2d(1,16,3,(2,2),1),nn.BatchNorm2d(16),nn.ReLU(),
            nn.Conv2d(16,32,3,(2,2),1),nn.BatchNorm2d(32),nn.ReLU(),
            nn.Conv2d(32,48,3,(2,1),1),nn.BatchNorm2d(48),nn.ReLU())
        self.gru = nn.GRU(48,48,batch_first=True,bidirectional=True)
        self.shared = nn.Sequential(nn.Linear(192,64),nn.ReLU())
        self.decay = nn.Linear(64,1)
        self.mix = nn.Linear(64,1)

    def forward(self,x):
        m = self.mel(x).clamp_min(1e-7).log()
        h = self.features(m[:,None]).mean(2).transpose(1,2)
        seq,_ = self.gru(h)
        z = self.shared(torch.cat([seq.mean(1),seq.std(1)],1))
        return torch.cat([.1+2.9*self.decay(z).sigmoid(),self.mix(z).sigmoid()],1)
