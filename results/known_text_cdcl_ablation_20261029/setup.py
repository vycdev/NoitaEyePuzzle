from pathlib import Path
import hashlib,json,datetime,shutil
O=Path(__file__).resolve().parent; R=O.parents[1]; G=O/'generated'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2)+'\n')
start='2026-10-29T19:58:31+00:00'
freeze=json.loads((R/'results/known_text_propagator_rung_20261029/DEVELOPMENT_PROTOCOL.json').read_text())
pins=[]
for pin in freeze['inputs']:
 p=R/pin['path'];assert sha(p)==pin['sha256'] and p.stat().st_size==pin['bytes'];shutil.copyfile(p,G/p.name);pins.append(pin)
for pin in freeze['code_pins']:
 p=R/'results/known_text_propagator_rung_20261029'/pin['path'];assert sha(p)==pin['sha256']
shutil.copyfile(R/'results/known_text_propagator_rung_20261029/solver.cpp',O/'solver_v2.cpp')
s=(O/'solver_v2.cpp').read_text();body=s.split(' string run(){',1)[1].split('\n void output(',1)[0];body=body.rsplit(' }',1)[0]
body=body.replace('build();','build();\n  for(int i=0;i<(int)fixedR.size();i++)restrictTo(R[i],bit(fixedR[i]));\n  for(int i=0;i<(int)fixedS.size();i++)restrictTo(S[i],bit(fixedS[i]));',1)
wrapper='''// Only input plumbing differs. Search body copied verbatim from frozen v2.
#define main old_main
#include "solver_v2.cpp"
#undef main
struct FixedSolver:Solver{vector<int>fixedR,fixedS;string runFixed(){'''+body+'''\n}};
int main(int argc,char**argv){
 if(argc!=5)return 2;FixedSolver s;s.start=s.lastReceipt=chrono::steady_clock::now();
 ifstream f(argv[1]),k(argv[2]);int en,B,nr,ns;
 f>>s.n>>s.A>>s.m>>s.cycle>>s.cap>>en>>s.restartBase>>B;s.enumerate=en;
 for(int j=0;j<B;j++){int len;f>>len;Body b;b.pt.resize(len);b.ct.resize(len);for(int&x:b.pt)f>>x;for(int&x:b.ct)f>>x;s.bodies.push_back(b);}
 k>>nr>>ns;s.fixedR.resize(nr);s.fixedS.resize(ns);for(int&x:s.fixedR)k>>x;for(int&x:s.fixedS)k>>x;
 if(!f||!k)return 3;s.progressPath=argv[4];string status=s.runFixed();s.output(argv[3],status);return s.reason.empty()?0:5;
}
'''
(O/'ablation.cpp').write_text(wrapper)
save(O/'STAGE0.json',dict(start_utc=start,verified_inputs=pins,verified_frozen_code=freeze['code_pins'],observations_per_packet=317,synthetic_only=True))
save(O/'ABLATION_PROTOCOL.json',dict(frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),cap_seconds=240,levels=['L2','L1s','L1r'],conditional='L1s/L1r only if L2 solves >=2/4',control='one invalid supplied component per level: identity S or duplicate readers, root contradiction',component_projection='Controlled evaluator projection: read D only to gauge S/readers into identity-deck coordinates; expose only conjugated S/readers; U, pairs, regions and heldout fields skipped. No historical key or answer passed to solver.',solver_sha256=sha(O/'solver_v2.cpp'),wrapper_sha256=sha(O/'ablation.cpp'),worker_threads=1,worker_processes=1))
print('Stage0 authenticated four packets and all frozen source pins.')
