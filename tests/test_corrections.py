import unittest
import numpy as np
import torch

class Corrections(unittest.TestCase):
    def test_matched_rooms(self):
        from roomproof.inference.controlled import matched_swap
        from roomproof.models.room_renderer import render
        x=torch.randn(16000)
        p=torch.tensor([[.3,.25],[.8,.6]])
        for j,name in enumerate(['control','room']):
            y=matched_swap(None,[x,x],None,p,name,42)
            torch.testing.assert_close(y,render(x[None],p[[j]],42)[0])

    def test_pitch_center(self):
        from roomproof.inference.controlled import contour
        x=np.full(10,110.)
        donor=np.full(20,200.)
        self.assertAlmostEqual(contour(x,donor,True)[0],200.)
        self.assertAlmostEqual(contour(x,donor)[0],110.)

    def test_measured_room(self):
        from roomproof.inference.controlled import measured_room
        x=torch.randn(300)
        h=torch.tensor([1.,0.,.5])
        y=measured_room(x,h)
        self.assertEqual(len(y),302)
        self.assertAlmostEqual(float(y[-1]),float(.5*x[-1]/h.norm()),places=5)
        with self.assertRaises(ValueError):
            measured_room(x,h*0)

    def test_no_room_on_speech_swaps(self):
        from roomproof.inference.controlled import speech_swap
        x=torch.randn(16000)
        self.assertTrue(torch.equal(speech_swap(None,x,None,'control'),x))
        with self.assertRaises(ValueError):
            speech_swap(None,x,x,'room')

    def test_transfer_follows_relative_pitch(self):
        from roomproof.inference.controlled import transfer_pitch,analyze
        t=torch.arange(16000)/16000
        x=torch.sin(2*torch.pi*150*t)
        z=torch.sin(2*torch.pi*(200*t+40*t*t))
        y=transfer_pitch(x,z)
        self.assertEqual(x.shape,y.shape)
        track=analyze(y)[1]
        self.assertGreater(np.median(track[-50:]),np.median(track[:50]))

    def test_pitch_alignment(self):
        from roomproof.inference.controlled import contour
        src=np.array([100.,0.,110.,120.,130.,140.,150.])
        donor=np.linspace(230.,170.,13)
        y=contour(src,donor)
        self.assertEqual(y[1],0.)
        self.assertGreater(y[0],y[-1])
        with self.assertRaises(ValueError):
            contour(src,donor*0)

    def test_exact_control_and_tail(self):
        from roomproof.inference.controlled import apply_room
        x=torch.zeros(16000)
        x[-1]=1.
        self.assertTrue(torch.equal(apply_room(x,torch.tensor([.7,0.])),x))
        y=apply_room(x,torch.tensor([.7,.5]))
        self.assertGreater(float(y[16000:].norm()),.45)

    def test_reference_fit(self):
        from roomproof.inference.controlled import fit_reference
        from roomproof.models.room_renderer import render
        x=torch.randn(16000)
        p=torch.tensor([.8,.48])
        y=render(x[None],p[None],64)[0]
        torch.testing.assert_close(fit_reference(x,y,64),p,atol=.025,rtol=0)

    def test_pitch_fallback(self):
        from unittest import mock
        import pyworld
        from roomproof.inference.controlled import analyze
        # Harvest needs overtones, like a voice.
        x=sum(torch.sin(2*torch.pi*150*k*torch.arange(16000)/16000)/k for k in range(1,9))
        t=np.arange(201)*.005
        with mock.patch.object(pyworld,'dio',return_value=(np.zeros(201),t)):
            f0=analyze(x)[1]
        self.assertAlmostEqual(np.median(f0[f0>0]),150,delta=3)
