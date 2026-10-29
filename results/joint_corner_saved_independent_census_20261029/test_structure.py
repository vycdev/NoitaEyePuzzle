import unittest
from structure import structure
class Structure(unittest.TestCase):
    def test_empty_and_two_edge_cycle(self):
        s=[[0]*50,[1]*50]
        z=structure(s,[])
        self.assertEqual(z['closures'],0);self.assertEqual(z['closure_status'],'EXACT');self.assertFalse(z['hits']['passages'])
        def hit(at,off):return {'i':0,'j':1,'start':at,'end':at+24,'other_start':at+off,'other_end':at+off+24,'offset':off,'length':24,'arrows':[[0,1]]}
        z=structure(s,[hit(0,1),hit(1,1)])
        self.assertEqual(z['passages'],2);self.assertEqual(z['max_offsets'],1);self.assertGreaterEqual(z['closures'],1)
if __name__=='__main__':unittest.main()

class Oracle(unittest.TestCase):
    def test_independent_graph(self):
        from graph_oracle import audit
        s=[[0]*50,[1]*50]
        def h(at):return {'i':0,'j':1,'start':at,'end':at+24,'other_start':at+1,'other_end':at+25,'offset':1,'length':24,'arrows':[[0,1]]}
        hs=[h(0),h(1)];a=structure(s,hs);b=audit(s,hs)
        self.assertEqual({k:a[k] for k in b},b)
