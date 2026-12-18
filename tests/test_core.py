import unittest
import torch
from roomproof.models.room_encoder import RoomEncoder
from roomproof.models.room_renderer import render


class Core(unittest.TestCase):
    def test_gradient(self):
        x = torch.randn(2,16000)
        p = torch.tensor([[.3,.2],[1.4,.7]],requires_grad=True)
        y = render(x,p)
        self.assertEqual(y.shape,x.shape)
        y.square().mean().backward()
        self.assertTrue(torch.isfinite(p.grad).all() and (p.grad.abs()>0).all())
        torch.testing.assert_close(render(x,torch.tensor([[1.,0.],[1.,0.]])),x,atol=1e-5,rtol=1e-5)

    def test_bounds(self):
        out = RoomEncoder()(torch.randn(2,16000))
        self.assertTrue(((out[:,0]>=.1)&(out[:,0]<=3)).all())
        self.assertTrue(((out[:,1]>=0)&(out[:,1]<=1)).all())
