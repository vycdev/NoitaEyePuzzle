"""Bounded new2088 development, synthetic packets only; never reads Eye."""
from sk1205_research import *

def invcall(spec,cap,tag):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,spec|dict(seconds=cap-5));m=child(['scripts/sk1205_inverse.py',ip,op],cap,tag);o=read(op)if op.exists()and m['reason']=='EXIT'else dict(status='CAPPED',seconds=m['seconds'],external_reason=m['reason']);write(R/f'SEAL_{tag}.json',dict(input=pin(ip),output=pin(op)if op.exists()else None,monitor=m));return o

def main():
 clock('new2088_tail_start');c=config('BASE');rows=[]
 # Every finite key is a tau pair on a known shared inverse glyph table.
 for z in range(12):
  A=27;active=[0,26];rng=random.Random(1205208800+z);n=51 if z>=6 else 3;pt=[[rng.choice(active)for _ in range(n)]for _ in range(2)];k,s=draw(c,1205208900+z);k.update(period=13,rank=0,multiplier=1,power=1,shift=0,offsets=[0]*9,tau=[0]*27);k['tau'][0]=rng.randrange(3);k['tau'][26]=rng.randrange(3);cc=c|dict(periods=[13],ranks=[0],multipliers=[1],powers=[1],shifts=[0],body_offsets=[[0]]*9);ct=encode(cc,k,s,pt);want=[]
  for a,b in itertools.product(range(3),repeat=2):
   tt=[0]*27;tt[0]=a;tt[26]=b;kk=k|dict(tau=tt);pp=[]
   for ib,row in enumerate(ct):
    rr=[];prev=None
    for t,g in enumerate(row):
     aa=[v for v in active if s[site(cc,kk,ib,t,v,prev)]==g]
     if len(aa)!=1:break
     rr.append(aa[0]);prev=aa[0]
    if len(rr)!=len(row):break
    pp.append(rr)
   if len(pp)==len(ct):want.append(dict(active_tau=[a,b],plaintext=pp))
  o=invcall(dict(config=cc,ct=ct,supplied=k,sigma=s,active_letters=active,tau_fixed={a:0 for a in range(27)if a not in active},enumerate=True),30,f'inverse_control_{z}');canon=lambda x:sorted(json.dumps(y,sort_keys=True)for y in x);assert o['enumeration_complete']and canon(o['complete_keys'])==canon(want);rows.append(dict(case=z,cross49=z>=6,complete_keys=len(want),status='PASS'))
 # Full-size supplied-key rung verifies the inverse-coordinate I/O and model.
 p=plant('BASE',1205209000,'EN','inverse_supplied');a=read(ROOT/p['answer']['path']);ct=read(ROOT/p['packet']['path'])['ct'];o=invcall(dict(config=c,ct=ct,supplied=a['key'],sigma=a['sigma'],tau=a['key']['tau']),120,'inverse_supplied');assert o['status']=='SAT'and o['plaintext']==a['plaintext'];check(o,c,ct)
 write(R/'NEW2088_CONTROLS1205.json',dict(status='PASS',rows=rows,supplied_cells=1027,source=pin(ROOT/'scripts/sk1205_inverse.py'),equivalence_proof='Because sigma is a permutation, sigma(site)=g iff site=inverseGlyph[g]; AllDifferent on all83 inverse sites is exactly one common naming. No other host/menu/source constraint is changed.'))
 cap=600;packets=[plant('BASE',1205209100+i,lang,f'inverse_R_{i}')for i,lang in enumerate(('EN','FI'))];oo=[]
 for i,p in enumerate(packets):
  if remaining()<cap+900:break
  ct=read(ROOT/p['packet']['path'])['ct'];oo.append(invcall(dict(config=c,ct=ct),cap,f'inverse_R_{i}'))
 write(R/'NEW2088_OUTPUT_SEAL1205.json',dict(outputs=[compact(o)for o in oo],sealed_before_answers=True,cap_seconds=cap,no_Eye_call=True));grades=[]
 for i,o in enumerate(oo):
  p=packets[i];ct=read(ROOT/p['packet']['path'])['ct'];grades.append(grade(o,read(ROOT/p['answer']['path']),c,ct,[],f'inverse_R_{i}'))
 write(R/'NEW2088_PILOT1205.json',dict(status='DEVELOPMENT_ONLY',grades=grades,cap_seconds=cap,unrun=2-len(oo),gate_credit=False,no_Eye_call=True));clock('new2088_tail_complete');checkpoint('new2088 shared inverse-glyph synthetic development')
if __name__=='__main__':main()
