"""Same exact engine, budgeted tri-state prefix scheduling for first-death calls."""
from mf1188_common import *
def source():
 s=(ROOT/'scripts/mf1188_solver.cpp').read_text();a=s.index('  int target=min(64,n);while(true)');b=s.index('\n }\n ofstream out',a)
 s=s[:a]+'''  // A capped probe is only a computational ceiling, never an UNSAT bound.
  // Divide time across horizons to retain finer SAT certificates when a
  // distant exponential target is hard. Only a literal UNSAT sets hi.
  auto global=e.deadline;int ceiling=n+1,target=min(64,n);double quota=min(15.0,max(.05,e.seconds/6));int probes=0;
  r.status=2;
  while(chrono::steady_clock::now()<global&&probes++<128){
   e.deadline=min(global,chrono::steady_clock::now()+chrono::milliseconds((long)(1000*quota)));
   auto z=e.run(cut(data,target),cut(crib,target));e.deadline=global;trace.emplace_back(target,z.status,z.nodes);
   if(z.status==1){lo=max(lo,target);last=z;if(ceiling<=lo)ceiling=n+1;if(target==n){r=z;break;}}
   else if(z.status==0){hi=min(hi,target);r.status=0;}
   else ceiling=min(ceiling,target);
   if(hi<=n){
    if(hi-lo<=1)break;
    // Try the exact UNSAT/SAT bisection first. A capped midpoint can
    // lower a temporary computational ceiling without changing hi.
    int top=min(hi,ceiling);
    if(top<=lo+1){target=lo+1;quota=max(.001,chrono::duration<double>(global-chrono::steady_clock::now()).count());}
    else target=(lo+top)/2;
   }else if(ceiling<=n){
    if(ceiling-lo<=1){target=ceiling;quota=max(.001,chrono::duration<double>(global-chrono::steady_clock::now()).count());}
    else target=(lo+ceiling)/2;
   }else target=min(n,max(lo+1,lo*2));
  }
  e.deadline=global;
''' +s[b:]
 return s
if __name__=='__main__':
 p=ROOT/'scripts/mf1188_probe.cpp';p.write_text(source());os.execv('/usr/bin/clang++',['clang++','-std=c++17','-O3',str(p),'-o',str(G/'mf1188_probe')])
