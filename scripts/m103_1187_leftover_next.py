"""Remaining A3 time on the tightest certified first-death interval.

Original census receipts remain intact. Exact additional point certificates
can tighten their bounds; a capped point is never converted into a death.
"""
from m103_1187_models import *
from m103_1187_solver import model_spec
from m103_1187_independent import encrypt as independent_encrypt
from concurrent.futures import ThreadPoolExecutor
BOUNDARY=START+dt.timedelta(seconds=11700)

def one(name,i,c):
 seed=1187640000+1000*DESIGNS.index(name)+100*int(c)+i;ct=random_packet(seed,c);tag=f'nextA3_{name}_{int(c)}_{i}';out=G/f'outputs/{tag}.json';old=G/f'outputs/a3case_{name}_{int(c)}_{i}.json';base=read(old) if old.exists() else {};lo=base.get('last_sat',0);hi=base.get('first_unsat');trace=list(base.get('trace',[]));prior_points=len(trace);start=time.monotonic();stop=min(time.time()+300,BOUNDARY.timestamp())
 def save():write(out,dict(name=name,seed=seed,case=i,conditioned=c,last_sat=lo,first_unsat=hi,bracket=[lo+1,hi],first_death=hi if hi is not None and hi==lo+1 else None,exact=lo==1027 or (hi is not None and hi==lo+1),trace=trace,prior_census=pin(old) if old.exists() else None,seconds=time.monotonic()-start,querycap=120,additional_case_cap=300,additional_points=len(trace)-prior_points))
 def query(h):
  nonlocal lo,hi
  if time.time()+130>stop:return False
  qtag=tag+'_'+str(h);sp=model_spec(name,prefix(ct,h));ip=G/f'inputs/{qtag}.json';op=G/f'outputs/{qtag}.json';write(ip,dict(native_spec=sp,seconds=120,tag=qtag));cr=child('scripts/m103_1187_engine.py',[ip,op],128,qtag);r=read(op) if op.exists() else dict(status='CAPPED');rr=dict(horizon=h,status=r['status'],input=pin(ip),output=pin(op) if op.exists() else None,seconds=r.get('seconds'),cap=120)
  if r['status']=='SAT':
   qq=r['q'];key=dict(sigma=[qq.index(x) for x in range(83)]);pt=[[0]*len(row) for row in prefix(ct,h)]
   for loc,txt in zip(sp['locations'],r['segments']):
    for (b,t),a in zip(loc,txt):pt[b][t]=a
   assert independent_encrypt(name,key,pt)==prefix(ct,h);wp=G/f'outputs/{qtag}_witness.json';write(wp,dict(name=name,key=key,plaintext=pt,ciphertext=prefix(ct,h),horizon=h));rr['witness']=pin(wp);lo=max(lo,h)
  elif r['status']=='UNSAT':hi=h if hi is None else min(hi,h)
  trace.append(rr);save();return True
 if lo<254 and (hi is None or hi>254):query(254)
 if hi is None and lo<1027:query(1027)
 while lo<1027 and (hi is None or hi-lo>1) and time.time()+130<stop:
  top=hi or 1027;seen={x['horizon'] for x in trace};unknown=sorted(x['horizon'] for x in trace if x['status']=='CAPPED' and lo<x['horizon']<top);mids=[(lo+top)//2]
  cuts=[lo]+unknown+[top];mids += [(a+b)//2 for a,b in sorted(zip(cuts,cuts[1:]),key=lambda p:-(p[1]-p[0]))]
  h=next((h for h in mids if lo<h<top and h not in seen),None)
  if h is None or not query(h):break
 save();return read(out)


def main():
 if not (R/'LEFTOVER_A1187.json').exists():subprocess.run([PY,'scripts/m103_1187_leftover_a.py'],check=True)
 clock('leftover_b_before');f=read(R/'DECODER_FREEZE1187.json');remaining=[r for r in f['ranking'] if r['name'] not in f['selected']]
 if not remaining:
  write(R/'NEXT_DESIGN1187.json',dict(status='EMPTY_FROZEN_RANKING'));return
 chosen=sorted(remaining,key=lambda r:(-r['iid_median_bound'][0],r['smallest_resolved_interval_width'],-r['measured_cases'],r['A4_seconds'],r['name']))[0];name=chosen['name']
 write(R/'NEXT_A3_FREEZE1187.json',dict(name=name,ranking=chosen,original_decoder_freeze=pin(R/'DECODER_FREEZE1187.json'),controller=pin('scripts/m103_1187_leftover_next.py'),model=pin('scripts/m103_1187_models.py'),point_seconds=120,additional_case_seconds=300,boundary=BOUNDARY.isoformat(),source='Samefrozenrandompacketcohort;raised-capproofrefinement,notfreshreplication. Originalreceiptsunchanged.',A4='OriginalfrozenNH24developmentand300salternativesearchalreadycompleted;do notregradeexposedanswersasfresh. AnewladderrequiresaresolvedflexibleA3bar;allnewLstardesignsmustbegated.'))
 checkpoint('leftover next frozen design synthetic legality refinement at raised point caps')
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(lambda z:one(name,*z),[(i,c) for c in (False,True) for i in range(8)]))
 iid=[r for r in rows if not r['conditioned']];lower=sorted(r['last_sat']+1 for r in iid);upper=sorted(r['first_unsat'] if r['first_unsat'] is not None else 1028 for r in iid);lb=(lower[3]+lower[4])/2;ub=None if upper[4]==1028 else (upper[3]+upper[4])/2;threshold='RIGID' if ub is not None and ub<255 else 'FLEXIBLE' if lb>=255 else 'UNRESOLVED';exact=sum(r['exact'] for r in rows);a4=read(R/f'A4_{name}1187.json');joint=threshold=='FLEXIBLE' and exact==16 and a4['A4']=='PASS'
 write(R/'NEXT_DESIGN1187.json',dict(name=name,rows=rows,iid_median_bound=[lb,ub],threshold=threshold,exact_first_deaths=exact,additional_points=sum(r['additional_points'] for r in rows),A4=dict(correct=a4['correct'],status=a4['A4'],receipt=pin(R/f'A4_{name}1187.json')),joint_pass=joint,ladder='ACTION_REQUIRED_RESOLVED_FLEXIBLE' if joint else 'NO_LSTAR_A3_PREREQUISITE_UNMET',scope='Every120squerykeepsfullcap. Anyunstartedpointsarestoppedbytheglobal195minuteboundary,reservingrequiredsecondroundandfinalreplay. NoEyeinputread.'))
 clock('leftover_b_complete',name=name,threshold=threshold,exact=exact,joint=joint);checkpoint('leftover next ranked design A3 bounds and existing A4 power disposition')
if __name__=='__main__':main()
