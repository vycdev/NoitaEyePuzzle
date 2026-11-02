import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common883 import *
import subprocess
clock('pilot_build_before')
s=(ROOT/'results/solver_learning_20261102/PI.cpp').read_text()
s=s[:s.index('int main(')]+r'''
int main(int argc,char**argv){try{
 if(argc!=5)return 2;Solver s;s.readinput(argv[1]);s.start=chrono::steady_clock::now();
 ifstream f(argv[2]);vector<int> truth(s.N*s.A);for(int &x:truth)f>>x;if(!f)throw runtime_error("truth file");
 ofstream out(argv[3]);out<<"{\"decisions\":[";bool sep=false;int steps=0;
 while(true){Query q;int state=s.propagate(q);if(state<0)throw runtime_error("true path conflict");
  if(state==1)break;if(++steps>100000)throw runtime_error("true path loop");
  if(sep)out<<",";sep=true;out<<"{\"a\":"<<q.a<<",\"p\":"<<q.p<<",\"b\":"<<q.b<<",\"step\":"<<q.step<<",\"target\":"<<q.target<<",\"events\":"<<s.events.size()<<",\"values\":[";
  for(size_t i=0;i<q.values.size();i++){if(i)out<<",";out<<q.values[i];}out<<"],\"lengths\":[";
  for(int b=0;b<s.B;b++){if(b)out<<",";out<<s.plain[b].size();}out<<"],\"row\":[";
  for(int p=0;p<s.N;p++){if(p)out<<",";out<<s.T[q.a*s.N+p];}out<<"],\"domains\":[";
  for(int p=0;p<s.N;p++){if(p)out<<",";out<<"[";auto m=s.dom[q.a*s.N+p];bool z=false;while(m){int v=first(m);m&=m-1;if(z)out<<",";z=true;out<<v;}out<<"]";}out<<"]}";
  int v=truth[q.a*s.N+q.p];if(find(q.values.begin(),q.values.end(),v)==q.values.end()||!s.assign(q.a,q.p,v))throw runtime_error("truth excluded");
 }
 out<<"],\"event_order\":[";for(size_t i=0;i<s.events.size();i++){if(i)out<<",";out<<s.events[i].b;}out<<"],\"plaintext\":[";
 for(int b=0;b<s.B;b++){if(b)out<<",";out<<"[";for(size_t t=0;t<s.plain[b].size();t++){if(t)out<<",";out<<s.plain[b][t];}out<<"]";}out<<"],\"seconds\":"<<s.elapsed()<<"}\n";
 return 0;
}catch(const exception&e){cerr<<e.what()<<"\n";return 3;}}
'''
(G/'trace883.cpp').write_text(s)
subprocess.run(['clang++','-std=c++17','-O2',str(G/'trace883.cpp'),'-o',str(G/'TRACE')],check=True)
write(D/'BUILD.json',dict(source=pin(ROOT/'results/solver_learning_20261102/PI.cpp'),derived=pin(G/'trace883.cpp'),binary=pin(G/'TRACE')))
checkpoint('pilot_build_complete')
