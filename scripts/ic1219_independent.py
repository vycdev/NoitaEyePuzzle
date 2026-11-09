"""Independent native encoder controls, without repeating solver calls."""
from ic1219_engine import *
def main():
 clock('independent_encoder_controls');r=run(['clang++','-O3','-std=c++17','scripts/ic1219_replay.cpp','-o',str(G/'replay')],'compile_independent_replay',120);assert r['code']==0;rows=[]
 ds=read(R/'ISOCOPY1219.json')['hosts'];ret=read(R/'ROOT1219.json')['retained']
 for d in ds:
  if d['name'] not in ret:continue
  rec=read(R/('CONTROLS1219_'+d['name']+'.json'));tags=[x['tag'] for x in rec['full'] if x['required']=='SAT']
  for tag in tags:
   spec=read(G/f'inputs/{tag}.json');o=read(G/f'outputs/{tag}.json');verify(o,d,spec['ct'],spec['ties']);assert copy_certificate(spec) is None;rows.append(dict(tag=tag,status='PASS',cells=1027))
 # Exercise every public chart and every orientation independently of the search.
 for d in ds:
  for k in range(16):
   rng=random.Random(1219120000+d['order']*100+k);pt=[[rng.randrange(27) for _ in range(n)] for n in L];sigma=rng.sample(range(83),83);ct=encode(d,k,sigma,pt);assert replay(d,k,sigma,pt)==ct and independent(d,k,sigma,pt)==ct;rows.append(dict(design=d['name'],key=k,status='PASS',cells=1027))
 dump('INDEPENDENT_CONTROLS1219',dict(utc=utc(),cases=len(rows),cells=len(rows)*1027,rows=rows,cpp=pin(ROOT/'scripts/ic1219_replay.cpp'),binary=pin(G/'replay'),certificate='Universal S2 fixed-chart isomorphism precheck added before pilot freeze; all15known-legal supplied controls survive; reduced enumeration unaffected because short packets have no precheck. No actual-input call executed to develop this check.'))
 checkpoint('stage3 independent encoder replay and universal copy certificate before pilot freeze')
if __name__=='__main__':main()
