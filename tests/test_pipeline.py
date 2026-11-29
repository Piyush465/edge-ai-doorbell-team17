import sys,unittest,zlib,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
from pipeline import *
class Checks(unittest.TestCase):
    def test_quantisation(self):
        for fmt,lim in [('i8',127),('i16',32767)]:
            x=np.linspace(-1,1,1001);y=unpack(pack(x,fmt),fmt)
            self.assertLessEqual(np.max(abs(x-y)),.501/lim)
    def test_gap_labels(self):
        # Frame grid stays on original source timeline; invalidate windows intersecting missing packets.
        first=np.arange(7199)*320;missing=[(i*320,(i+1)*320) for i in (10,11,200)]
        valid=np.ones(len(first),bool)
        for a,b in missing: valid &= ~((first<b)&(first+480>a))
        keep,ids,lab=labels(first[valid],16000,480)
        self.assertEqual(first[valid][np.searchsorted(first[valid],64000)],64320)
        self.assertTrue(np.all(ids==first[valid][keep]//16000))
        self.assertEqual(int((~valid).sum()),5)
    def test_reference_counts(self):
        first=np.arange(7199)*320;keep,ids,lab=labels(first,16000,480)
        self.assertEqual(int(keep.sum()),7056)
        self.assertTrue(np.all(np.unique(lab,return_counts=True)[1]==1176))
    def test_zero_floor(self): self.assertTrue(np.all(features(np.zeros(16000))==-100))
if __name__=='__main__':unittest.main()
