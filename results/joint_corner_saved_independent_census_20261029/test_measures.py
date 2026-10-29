import unittest
from fractions import Fraction as F
from measures import flat,ranks,returns,onset,provenance

class Measures(unittest.TestCase):
    def test_thresholds(self):
        self.assertTrue(onset(F(110904,1000),66,F(325091324,10000000),F(227,1000)))
        self.assertFalse(onset(F(110904,1000),67,F(325091324,10000000),F(227,1000)))
        self.assertFalse(onset(F(110904,1000),66,F(325091324,10000000),None))
        self.assertFalse(onset(F(110904,1000),66,F(325091324,10000000),F(15,66)))
    def test_zero_unequal_opportunities(self):
        r=returns([[1,2,3,4,5],[1,9,3,8]])
        self.assertEqual(r['S2'],1);self.assertEqual(r['lag_counts'][:3],[1,0,0]);self.assertEqual(r['opportunities'][:3],[1,1,0]);self.assertEqual(r['E8'],1)
        self.assertIsNone(returns([[1,2],[1,3]])['E8'])
    def test_ties(self):
        self.assertEqual(ranks([2,1,2]),[F(3,2),F(0),F(3,2)])
        self.assertEqual(flat([1,1,2,2],2),0)
    def test_copy_overwrite(self):
        q={'pt':[[0]*27], 'events':[{'body':0,'at':24,'tokens':[1,2]},{'body':0,'at':25,'tokens':[3,4]}], 'edits':[{'members':[0],'at':25,'L':1}]}
        q['pt'][0][24]=1;q['pt'][0][26]=4
        self.assertEqual(provenance(q),(3,2))

if __name__=='__main__':unittest.main()

class LatePlant(unittest.TestCase):
    def test_late_return_changes_n32_onset(self):
        from measures import card
        # Only the first two rows share an opening. Other rows start uniquely.
        common=[(i%2) for i in range(60)]
        a=[40,41]+common; b=[40,42]+[2+i%2 for i in range(60)]
        rest=[[50+j]+common[:] for j in range(7)]
        null=[a,b]+rest
        plant=[s[:] for s in null]
        for pos in range(18,34): plant[1][pos]=plant[0][pos]
        def decision(S):
            c=card(S,[]);r=returns(S);return r['S2'],onset(c['b'],r['S2'],c['C6'],r['E8'])
        def relabel(S,k):return [[(v+k)%83 for v in row] for row in S]
        self.assertEqual(len({str(relabel(plant,k)) for k in range(32)}),32)
        self.assertEqual([decision(relabel(null,k)) for k in range(32)],[(0,False)]*32)
        self.assertEqual([decision(relabel(plant,k)) for k in range(32)],[(16,True)]*32)
