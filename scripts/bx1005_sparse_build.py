"""1003 comparison with only explicit non-prefix supplied letter constraints."""
from bx1005_common import *
s=(ROOT/'scripts/mo1003_engine.cpp').read_text()
s=s.replace('double cap;vector<int>','vector<array<int,3>> sparse;\ndouble cap;vector<int>')
s=s.replace(' for(int k=0;k<=B;k++){iota(s.track[k].deck.begin()', ' for(auto x:sparse){int id=classes[off[x[0]]+x[1]];if(s.val[id]>=0&&s.val[id]!=x[2]){finished++;return;}s.val[id]=x[2];}\n for(int k=0;k<=B;k++){iota(s.track[k].deck.begin()')
s=s.replace('if(!cin)return 8;init_cl();','int ns;cin>>ns;while(ns--){array<int,3>x;cin>>x[0]>>x[1]>>x[2];sparse.push_back(x);}\n if(!cin)return 8;init_cl();')
(ROOT/'scripts/bx1005_middle_sparse.cpp').write_text(s)
subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/bx1005_middle_sparse.cpp'),'-o',str(G/'middle_sparse')],check=True)
clock('sparse_comparison_built')
