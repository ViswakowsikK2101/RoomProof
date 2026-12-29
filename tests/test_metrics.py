import unittest
import numpy as np
import torch
from roomproof.evaluation import metrics as m
from roomproof.models.room_renderer import impulse


class Metrics(unittest.TestCase):
    def test_si_snr(self):
        rng = np.random.default_rng(0)
        x, n = rng.normal(size=(2, 160000))
        self.assertAlmostEqual(m.si_snr(x, 3*(x+.1*n)), 20, delta=.2)
        self.assertGreater(m.si_snr(x, -.5*x), 100)
        self.assertIsNone(m.si_snr(x, x*0))
        with self.assertRaises(ValueError):
            m.si_snr(x, x[1:])

    def test_decay_time(self):
        for t in (.3, .8, 1.8):
            h = impulse(torch.tensor([[t, .6]]))[0]
            self.assertAlmostEqual(m.decay_time(h), t, delta=.1*t)
            noisy = h+1e-5*torch.randn(len(h), generator=torch.Generator().manual_seed(1))
            self.assertAlmostEqual(m.decay_time(noisy), t, delta=.15*t)
        self.assertIsNone(m.decay_time(torch.randn(48000)))
        self.assertIsNone(m.decay_time(impulse(torch.tensor([[.8, 0.]]))[0]))

    def test_responses(self):
        a, b = impulse(torch.tensor([[.5, .5], [1.2, .5]]))
        self.assertEqual(m.rir_nmse(a, a), 0)
        self.assertEqual(m.edr_mae(a, a)['mean'], 0)
        near = impulse(torch.tensor([[.6, .5]]))[0]
        self.assertLess(m.edr_mae(a, near)['mean'], m.edr_mae(a, b)['mean'])

    def test_swap_consistency(self):
        right = dict(content=(1, 0), speaker=(0, 1), prosody=(1, 0), room=(1, 0))
        self.assertEqual(m.swap_consistency(right, 'speaker')['swap_consistency'], 1)
        self.assertEqual(m.swap_consistency(right, 'room')['swap_consistency'], .5)
        self.assertFalse(m.swap_consistency(right, 'room')['target_moved'])
        right['prosody'] = (None, 0)
        self.assertIsNone(m.swap_consistency(right, 'prosody')['target_moved'])

    def test_leakage_finds_only_real_information(self):
        rng = np.random.default_rng(3)
        speakers = np.repeat(np.arange(20), 8)
        room = rng.integers(0, 2, 160)
        blocks = dict(room=room[:, None]+.1*rng.normal(size=(160, 1)), content=rng.normal(size=(160, 5)))
        rows = m.leakage(blocks, dict(t60=room), speakers)
        found = {r['representation']: r for r in rows}
        self.assertGreater(found['room']['balanced_accuracy'], .95)
        self.assertLess(found['content']['information'], .1)
        gap = m.gaps(rows, dict(content='no labels'))
        self.assertEqual(gap['t60']['mig_top'], 'room')
        self.assertGreater(gap['t60']['mig'], .7)
        self.assertGreater(gap['t60']['sap'], .7)
        self.assertIsNone(gap['content']['mig'])

    def test_pitch_follow(self):
        from roomproof.inference.controlled import transfer_pitch
        def voice(start, end):
            phase = 2*torch.pi*torch.cumsum(torch.linspace(start, end, 24000), 0)/16000
            return sum(torch.sin(k*phase)/k for k in range(1, 9))
        falling, rising = voice(180, 130), voice(200, 280)
        self.assertGreater(m.pitch_follow(falling, rising, transfer_pitch(falling, rising))[0], .95)
        self.assertLess(m.pitch_follow(falling, rising, falling)[0], 0)
