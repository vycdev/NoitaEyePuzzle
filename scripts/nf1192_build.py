"""Naming-first MRV branching for the Noita phase puzzle; no candidates pruned."""
from nf1192_common import *
def source():
 s=(ROOT/'scripts/pp1191_solver.cpp').read_text()
 s=s.replace('int phaseOff=0,overA=-1;', 'int naming=0,reverseOrder=0;long long namingBranches=0;vector<int> valueOrder,occ;int phaseOff=0,overA=-1;')
 marker='  int b=-1,bc=K+1,sc=1000;for(int z=0;z<F;z++)if(s[z].pos<end[z]){'
 block=r'''
  // q[g] names a public ring coordinate, not a plaintext letter. The
  // training unigram order induces a complete public-chart coordinate order.
  // Every available coordinate is tried; frequency affects ordering only.
  if(naming){
   int g=-1,c=N+1;
   for(int z=0;z<N;z++)if(pc(q[z])>1){int n=pc(q[z]);
    if(n<c||(n==c&&(g<0||occ[z]>occ[g]))){g=z;c=n;}
   }
   if(g>=0){
    namingBranches++;
    for(int x:valueOrder)if(q[g]&(Bits(1)<<x)){
     Mark m=mark();setq(g,Bits(1)<<x);
     if(propagate()&&dfs(depth+1))return true;undo(m);
    }
    return false;
   }
  }
'''
 assert s.count(marker)==1;s=s.replace(marker,block+marker)
 s=s.replace('  ct=data;crib=cr;B=ct.size();', '  occ.assign(N,0);for(auto&r:data)for(int g:r)occ[g]++;\n  ct=data;crib=cr;B=ct.size();')
 s=s.replace('e.overA;e.prior=rv(in);','e.overA>>e.naming>>e.reverseOrder;e.valueOrder=rv(in);if(e.reverseOrder)reverse(e.valueOrder.begin(),e.valueOrder.end());e.prior=rv(in);')
 s=s.replace(' out<<",\\\"phase_calls', ' out<<",\\\"naming_branches\\\":"<<e.namingBranches;\n out<<",\\\"phase_calls')
 return s
if __name__=='__main__':
 p=ROOT/'scripts/nf1192_solver.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-O3','-std=c++17',str(p),'-o',str(G/'nf1192_solver')])
