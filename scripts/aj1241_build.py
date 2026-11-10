"""Rebuild b002da3ae; only budget/beam growth, clock, RSS and partial diagnostics change."""
from aj1241_common import *

def main():
 clock('build');disk('build')
 s=(G/'pinned_solver_r1.cpp').read_text()
 s=s.replace('#include <vector>','#include <vector>\n#include <sys/resource.h>')
 s=s.replace('State solution;','State solution;unique_ptr<State> deepest;')
 s=s.replace('if((nodes&127)!=0)return stopped;','')
 s=s.replace('widths[2]=8192;}','widths[2]=8192;}if(cap>301){int scale=cap>1201?16:4;for(int&w:widths)w*=scale;}')
 s=s.replace('maxdepth=max(maxdepth,done);','if(done>maxdepth||(done==maxdepth&&(!deepest||s.rank>deepest->rank))){maxdepth=done;deepest=make_unique<State>(s);}')
 s=s.replace('if(e.solved){for(int x:e.solution_sig)', 'struct rusage usage;getrusage(RUSAGE_SELF,&usage);ofstream meta(string(argv[2])+".meta");meta<<usage.ru_maxrss<<\' \'<<sizeof(State)<<\'\\n\';if(e.deepest){ofstream part(string(argv[2])+".partial");for(auto p:e.deepest->pos)part<<int(p)<<\' \';part<<\'\\n\';for(int j=0;j<e.nvar;++j)part<<int(e.deepest->val[j])<<\' \';part<<\'\\n\';}if(e.solved){for(int x:e.solution_sig)')
 assert 'usage.ru_maxrss'in s and 'int scale=cap>1201?16:4'in s
 (ROOT/'scripts/aj1241_solver.cpp').write_text(s)
 for src,dst in [(G/'pinned_solver.cpp',G/'baseline'),(ROOT/'scripts/aj1241_solver.cpp',G/'solver')]:
  subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(dst)],env=os.environ.copy(),check=True,stdout=subprocess.DEVNULL,stderr=(G/'tmp'/(dst.name+'_compile.log')).open('w'))
 subprocess.run([str(G/'solver'),'selftest'],check=True)
 dump('BUILD1241',dict(utc=utc(),base_commit='b002da3ae',sources=[pin(G/'pinned_solver.cpp'),pin(G/'pinned_solver_r1.cpp'),pin(ROOT/'scripts/aj1241_solver.cpp')],binaries=[pin(G/'baseline'),pin(G/'solver')],change='Pinned r1 engine, variant1. Widths512/2048/8192 at300;2048/8192/32768 at1200;8192/32768/131072 at3600. Same15/30/55percent restarts. Poll clock at every state; save deepest partial; getrusage RSS. No changed model or propagation. Approx2GiB live state upper bound atlargestwidth, under6GB/worker.'))
if __name__=='__main__':main()
