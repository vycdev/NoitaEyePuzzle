"""Use spare closeout time on exposed synthetic legality proof bounds.

No model or actual-input work changes. Every original receipt is preserved.
The fixed closing reserve covers independent replay and Git delivery.
"""
from m103_1187_models import *
from m103_1187_solver import model_spec
from m103_1187_independent import encrypt as independent_encrypt
from concurrent.futures import ThreadPoolExecutor
END=DEADLINE-dt.timedelta(seconds=240)

def work(row):
 row=dict(row);row['trace']=list(row['trace']);name=row['name'];i=row['case'];c=row['conditioned'];old=G/f'outputs/nextA3_{name}_{int(c)}_{i}.json';row['prior_refinement']=pin(old);row['late_points']=0
 if row['exact'] or dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=196)>END:return row
 ct=random_packet(row['seed'],c);lo=row['last_sat'];hi=row['first_unsat'];top=hi or 1027
 h=254 if lo<254 and top>254 else (lo+top)//2
 if not lo<h<top:return row
 tag=f'lateA3_{name}_{int(c)}_{i}_{h}';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';sp=model_spec(name,prefix(ct,h));write(ip,dict(native_spec=sp,seconds=180,tag=tag));cr=child('scripts/m103_1187_engine.py',[ip,op],188,tag);r=read(op) if op.exists() else dict(status='CAPPED');q=dict(horizon=h,status=r['status'],cap=180,seconds=r.get('seconds'),input=pin(ip),output=pin(op) if op.exists() else None)
 if r['status']=='SAT':
  qq=r['q'];key=dict(sigma=[qq.index(x) for x in range(83)]);pt=[[0]*len(v) for v in prefix(ct,h)]
  for loc,txt in zip(sp['locations'],r['segments']):
   for (b,t),a in zip(loc,txt):pt[b][t]=a
  assert independent_encrypt(name,key,pt)==prefix(ct,h);wp=G/f'outputs/{tag}_witness.json';write(wp,dict(name=name,key=key,plaintext=pt,ciphertext=prefix(ct,h),horizon=h));q['witness']=pin(wp);lo=max(lo,h)
 elif r['status']=='UNSAT':hi=h if hi is None else min(hi,h)
 row.update(last_sat=lo,first_unsat=hi,bracket=[lo+1,hi],first_death=hi if hi is not None and hi==lo+1 else None,exact=lo==1027 or hi is not None and hi==lo+1,late_points=1);row['trace'].append(q);write(G/f'outputs/lateA3_case_{name}_{int(c)}_{i}.json',row);return row

def main():
 clock('late_synthetic_refinement_before');nd=read(R/'NEXT_DESIGN1187.json');rows=nd.get('rows',[])
 write(R/'LATE_A3_FREEZE1187.json',dict(before_calls=True,name=nd.get('name'),code=pin('scripts/m103_1187_late_refine.py'),prior=pin(R/'NEXT_DESIGN1187.json'),point_seconds=180,calls_per_case=1,closing_reserve_seconds=240,end=END.isoformat(),source='Same previously frozen synthetic cohort; exposed proof continuation, not fresh plants or a recovery gate.',selection='Try unresolved254 threshold first; otherwise interval midpoint. One equal-cap offer per unresolved case in original cohort order; unstarted cases retain old bounds. No Eye reads.'))
 checkpoint('remaining-time synthetic next-design proof continuation frozen at raised caps')
 with ThreadPoolExecutor(max_workers=2) as pool:done=list(pool.map(work,rows))
 iid=[r for r in done if not r['conditioned']];lower=sorted(r['last_sat']+1 for r in iid);upper=sorted(r['first_unsat'] if r['first_unsat'] is not None else 1028 for r in iid);lb=(lower[3]+lower[4])/2 if len(lower)==8 else None;ub=None if len(upper)!=8 or upper[4]==1028 else (upper[3]+upper[4])/2;verdict='RIGID' if ub is not None and ub<255 else 'FLEXIBLE' if lb is not None and lb>=255 else 'UNRESOLVED';exact=sum(r['exact'] for r in done)
 write(R/'LATE_A3_1187.json',dict(name=nd.get('name'),rows=done,additional_points=sum(r['late_points'] for r in done),iid_median_bound=[lb,ub],threshold=verdict,exact_cases=exact,joint_candidate=verdict=='FLEXIBLE' and exact==16,scope='Same model and cohort, higher proof caps; original census and next-design receipts preserved. No exposed plaintext grading.'))
 clock('late_synthetic_refinement_complete',threshold=verdict,exact=exact);checkpoint('remaining-time synthetic legality bounds and preserved earlier proof receipts')
 assert not (verdict=='FLEXIBLE' and exact==16),'New joint candidate needs its fresh ladder and gate before closeout'

if __name__=='__main__':main()
