import unittest
from aggregate import distribution,cell
class Aggregate(unittest.TestCase):
    def test_endpoints_and_medians(self):
        x=list(range(32));self.assertEqual(distribution(x,31)['endpoints'],[0,31]);self.assertEqual(distribution(x,None,True)['median'],15);self.assertEqual(distribution(x)['median'],15.5)
    def test_unknown_floor(self):
        row={'onset':False,'closure_status':'UNKNOWN','doubles':0,'S2':0,'E8':None,'C6':1,'copy_fraction':0,'marginals':dict.fromkeys(('early_share','late_share','slope','ratio')),'hits':dict.fromkeys(('passages','extras','max_offsets','closures','noncommuting','triangle_agreements'),None)}
        row.update(dict.fromkeys(('flatness','b','bc','T_b','T_bc','EW_b'),0))
        z=cell([row]*32);self.assertIsNone(z['structure']['closures']['pass']);self.assertEqual(z['unknown'],32);self.assertFalse(z['v3'])
if __name__=='__main__':unittest.main()
