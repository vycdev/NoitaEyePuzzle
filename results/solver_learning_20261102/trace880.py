"""Fixed-point state fingerprints on complete tiny catalogues and full-size anchors."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study880 import *
def build(arm):
 s=(D/(arm+'.cpp')).read_text().replace('#include <tuple>','#include <tuple>\n#include <array>\n#include <cstdlib>')
 s=s.replace('struct Solver {','struct Solver {\n vector<array<uint64_t,2>> fixedpoint_trace;')
 s=s.replace('int propagate(Query &choice){','int propagate_core(Query &choice){')
 wrapper=''' int propagate(Query &choice){
  int state=propagate_core(choice);uint64_t h=1469598103934665603ULL,g=0x243f6a8885a308d3ULL;
  auto add=[&](uint64_t x){h^=x;h*=1099511628211ULL;g^=x+0x9e3779b97f4a7c15ULL+(g<<6)+(g>>2);};
  add(state);for(int x:T)add(x);for(auto m:dom){add((uint64_t)m);add((uint64_t)(m>>64));}
  for(auto &b:plain){add(b.size());for(int x:b)add(x);}add(choice.a);add(choice.p);add(choice.b);add(choice.step);add(choice.target);for(int x:choice.values)add(x);
  fixedpoint_trace.push_back({h,g});return state;
 }
'''
 s=s.replace(' double rank(){',wrapper+' double rank(){')
 s=s.replace('if(now>=cap)','if(getenv("TRACE_NODE_LIMIT")?nodes>=strtoull(getenv("TRACE_NODE_LIMIT"),nullptr,10):now>=cap)')
 s=s.replace('set<vector<vector<int>>> uniqueplain(allplain.begin(),allplain.end());','''ofstream tf(path+".trace.json");tf<<"[";for(size_t j=0;j<fixedpoint_trace.size();j++){if(j)tf<<",";tf<<"[\\\""<<fixedpoint_trace[j][0]<<"\\\",\\\""<<fixedpoint_trace[j][1]<<"\\\"]";}tf<<"]\\n";
  set<vector<vector<int>>> uniqueplain(allplain.begin(),allplain.end());''')
 path=G/(arm+'_TRACE.cpp');path.write_text(s);subprocess.run(['clang++','-std=c++17','-O2',str(path),'-o',str(G/(arm+'_TRACE'))],check=True)
def run():
 clock('fixedpoint_audit_before');build('P');build('PI');rows=[]
 cases=[(read(G/'inputs'/f'tiny{j}.json'),1,True,None) for j in range(8)]+[(read(G/'inputs'/f'unlock{j}.json'),4,False,945 if j==1 else None) for j in range(4)]
 for p,k,en,limit in cases:
  if limit:os.environ['TRACE_NODE_LIMIT']=str(limit)
  else:os.environ.pop('TRACE_NODE_LIMIT',None)
  items=[solve(p,a+'_TRACE',k,600,tag=f'fixed_{p["id"]}_{a}',extra=dict(enumerate=en)) for a in ('P','PI')]
  aa,bb=[i['z'] for i in items];ta,tb=[read(str(i['op'])+'.trace.json') for i in items]
  write(D/'FIXEDPOINT_OUTPUT_SEAL.json',dict(before_grade=True,outputs=[filepin(i['op']) for i in items]))
  for z in (aa,bb):
   if z['status']=='SAT':
    assert decode(p,z['T'])==z['plaintext']
    assert [PH.encrypt(recovered_key(p,z['T']),body) for body in z['plaintext']]==p['cipher']
  assert ta==tb,(p['id'],'fixedpoint fingerprint mismatch')
  for f in ('status','nodes','T','plaintext','domain_cuts','path_passes','conflicts','branches','all_T'):assert aa[f]==bb[f],(p['id'],f)
  rows.append(dict(id=p['id'],k=k,enumerate=en,limit=limit,nodes=aa['nodes'],fixedpoints=len(ta),fingerprints_agree=True,P_seconds=aa['seconds'],PI_seconds=bb['seconds'],traces=[filepin(str(i['op'])+'.trace.json') for i in items]));print(rows[-1],flush=True)
 os.environ.pop('TRACE_NODE_LIMIT',None);write(D/'FIXEDPOINT_AUDIT.json',dict(passed=True,rows=rows,coverage='Two independent64-bit fingerprints of all T/dom/plain/query states after every real propagation, including conflicts; complete tiny catalogues and all four full-size k4anchors. No production arm changed.'))
 checkpoint('fixedpoint_audit_complete',passed=True)
if __name__=='__main__':run()
