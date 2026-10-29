import unittest
from physical import Machine,gates

class Physical(unittest.TestCase):
    def test_noncommuting_reset_and_assignment(self):
        # Both actions eject their active read site from the next bank.
        k={'deck':[2,4,0,1,3],'read':[0,2], 'F':[0,1,2], 'N':[3,4],
           'actions':[[1,0,3,2,4],[3,1,0,4,2]]}
        m=Machine('TB3',k,1,[1,0]); word=[0,1,0,0,1,1,0]
        ciphertext=m.run(word)
        self.assertEqual(ciphertext,[0,1,3,4,0,1,2])
        self.assertEqual(m.run(ciphertext,True),word)
        self.assertEqual(m.run(word),ciphertext)
        a,b=k['actions'];self.assertNotEqual([a[b[i]] for i in range(5)],[b[a[i]] for i in range(5)])
    def test_gx_orientation(self):
        A=3;g=gates(A,236100000)
        self.assertEqual(len(g),8)
        self.assertTrue(any(((i*(A+1)+j) in g)!=((j*(A+1)+i) in g) for i in range(A+1) for j in range(A+1)))

if __name__=='__main__':unittest.main()

class ContextPhysical(unittest.TestCase):
    def test_context_and_relabelled_roundtrip(self):
        k={'deck':[2,4,0,1,3],'read':[0,2], 'F':[0,1,2], 'N':[3,4], 'actions':[[1,0,3,2,4],[3,1,0,4,2]]}
        word=[0,1,1,0,1,0,0,1,1]
        for kind in ('DP2','GX'):
            m=Machine(kind,k,268000001,[1,0]);c=m.run(word)
            self.assertEqual(m.run(c,True),word)
            self.assertTrue(all(a!=b for a,b in zip(c,c[1:])))
            self.assertEqual(m.run(word),c)
        self.assertNotEqual(m.get((2,0),1),m.get((0,2),1))
