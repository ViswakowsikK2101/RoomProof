import unittest
import torch
from roomproof.evaluation.verify import error
from roomproof.models.room_renderer import render

class V2(unittest.TestCase):
    def test_pair_exclusion(self):
        from roomproof import root
        if not (root/'datasets/LibriSpeech/test-clean').exists():
            self.skipTest('Requires LibriSpeech')
        from assess import pairs
        from trials import pairs as pilot
        def ids(items):
            return {p.stem for pair in items for p,t in pair}
        self.assertEqual(len(ids(pilot())|ids(pairs(100,True))|ids(pairs(100,False))),600)

    def test_room_manifest(self):
        from assess import real_rirs
        from roomproof import root
        if (root/'datasets/RIRS_NOISES/real_rirs_isotropic_noises/rir_list').exists():
            self.assertGreaterEqual(len(real_rirs()),100)

    def test_design(self):
        from assess import conditions, decay_time, paired_ci
        from roomproof.models.room_renderer import impulse
        for i in range(100):
            pair=conditions(i)
            self.assertEqual(int((pair[0]!=pair[1]).sum()),1)
        self.assertAlmostEqual(decay_time(impulse(torch.tensor([[.8,.6]]))[0]),.8,delta=.1)
        self.assertEqual(paired_ci([1,1,1]),[1,1,1])

    def test_captions(self):
        from roomproof.evaluation.verify import accessibility
        row=accessibility('do not sit at 5:30','do sit at 5:40',['sit'])
        self.assertFalse(row['negations'])
        self.assertFalse(row['time_date'])
        self.assertEqual(row['keyword_recall'],1)

    def test_digits(self):
        self.assertGreater(error("take 5","take 9"),0)
        with self.assertRaises(ValueError):
            error("...","five")

    def test_loss(self):
        from roomproof.training.trainer import reconstruction
        x=torch.randn(2,16000)
        p=torch.tensor([[.4,.3],[1.,.6]])
        y=render(x,p,78)
        self.assertLess(reconstruction(x,y,p,78),1e-6)
        for delta in [[.2,0],[0,.1]]:
            self.assertGreater(reconstruction(x,y,p+torch.tensor(delta),78),.001)

    def test_temporal(self):
        from roomproof.models.room_encoder import Temporal
        self.assertEqual(Temporal()(torch.randn(2,16000)).shape,(2,2))

    def test_data(self):
        from experiment import check_splits
        with self.assertRaises(ValueError):
            check_splits([['1-2-3'],['1-4-5']])

    def test_saved_runs_stay_resumable(self):
        import json
        from experiment import BASE,run_key
        for stage,interval in [('smoke',5),('main',25)]:
            path=BASE/stage/'cnn-23/best.pt'
            if not path.exists():
                self.skipTest('Requires saved runs')
            data=json.loads((BASE/stage/'data.json').read_text())
            key=torch.load(path,map_location='cpu',weights_only=True)['key']
            self.assertEqual(key,run_key(data,'cnn',23,interval,stage=='smoke'))

    def test_mixed_endings(self):
        from unittest import mock
        import experiment
        with mock.patch.object(experiment,'crop',lambda path,rng:torch.ones(32000)):
            old=experiment.batch(['a'],5,32)
            new=experiment.batch(['a'],5,32,mixed=True)
        self.assertEqual(float(old[0][:,-6400:].abs().sum()),0)
        silent=(new[0][:,-1]==0).sum()
        self.assertTrue(5<silent<27)
        torch.testing.assert_close(old[2],new[2])

    def test_second_test_is_unused(self):
        from roomproof import root
        if not (root/'datasets/LibriSpeech/test-clean').exists():
            self.skipTest('Requires LibriSpeech')
        from assess import fresh_pairs,pairs
        from trials import pairs as pilot
        def ids(items):
            return {p.stem for pair in items for p,t in pair}
        fresh=ids(fresh_pairs())
        self.assertEqual(len(fresh),200)
        self.assertFalse(fresh&(ids(pilot())|ids(pairs(100,True))|ids(pairs(100,False))))

    def test_published_model(self):
        from roomproof.interface.views import evidence,released_model
        with torch.no_grad():
            decay,wet=released_model()(torch.randn(1,32000))[0].tolist()
        self.assertTrue(.1<=decay<=3 and 0<=wet<=1)
        self.assertIn('final-2',evidence()[0])
