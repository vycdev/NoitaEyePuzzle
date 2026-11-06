"""Synthetic invariant/F/F2/transport screening of the frozen tick catalogue."""
from lt1105_science import *
from lt1105_facts import fact_domain,fact_schedule

def boundary_anatomy(m):
 # Exact reachable clock/source choices at t48. Both tick categories occur in
 # every member, so every prior count0..48 is attainable. Check the actual
 # selected previous letter, its tick, and every next letter across the chart.
 n=m['n'];cases=[]
 for k in range(49):
  q=48+k
  for a,x in enumerate(sites(m,1,48,q)):
   nq=q+1+int(a in m['R'])
   if x in sites(m,1,49,nq):cases.append(dict(body=1,previous_clock=q,previous_rank=a,next_clock=nq,next_rank=sites(m,1,49,nq).index(x),site=x))
 return dict(arbitrary_source_no_double_theorem=not cases,reachable_boundary_double_witness=cases[0] if cases else None,boundary_collisions=len(cases))

def main():
 clock('stage1_screen_before');assert read(R/'CONTROLS1105.json')['status']=='PASS';build_detectors();xp=exposed();write(G/'exposed_sources.json',xp)
 members=read(R/'CATALOGUE_FREEZE1105.json')['members'];rows=[];kept=[];cnt=collections.Counter();anat=[]
 for j,m in enumerate(members):
  cts=[encode(m,x['text'],x['naming']) for x in xp];inv=[invariant_facts(ct,0) for ct in cts];row=dict(member=m['name'],invariants=inv);cnt['initial']+=1
  if not all(f['pass'] for f in inv):row['status']='1054_REJECT';cnt['1054_REJECT']+=1
  else:
   cnt['after1054']+=1
   f=fact_domain(m,[(4,30),(2,31)]);f2=fact_domain(m,[(4,66),(4,126)]);row.update(F_sites=f,F2_sites=f2)
   if not f or not f2:row['status']='F_F2_REJECT';cnt['F_F2_REJECT']+=1
   else:
    cnt['after_F_F2']+=1;ms=[measures(ct,COPIES)[0] for ct in cts];row['transport']=ms;checks=[transport_facts(x) for x in ms];okay=all(all(v for k,v in z.items() if k in ['copies','non_identity','detected','merged','closures','noncommuting']) for z in checks)
    if not okay:row['status']='1085_REJECT';cnt['1085_REJECT']+=1
    else:row['status']='RETAINED';cnt['after1085']+=1;kept.append(m)
  rows.append(row)
  if j%27==0:print('SCREEN',j,dict(cnt),flush=True)
  if j%2==0:anat.append(dict(member=m['name'],**boundary_anatomy(m)))
 p=G/'outputs/screen.json';write(p,dict(rows=rows,exposed=xp));mp=G/'retained_members.json';write(mp,kept);ap=G/'outputs/boundaries.json';write(ap,anat)
 write(R/'SCREEN1105.json',dict(status='RETAINED' if kept else 'NO_SYNTHETIC_QUALIFIER',counts=dict(cnt),retained=pin(mp),details=pin(p),exposed_sources=[dict(book=x['book'],answer=x['answer']) for x in xp],boundary_anatomy=pin(ap),arbitrary_source_boundary_proof_failures=sum(not a['arbitrary_source_no_double_theorem'] for a in anat),scope='Exact1054facts on two fixed already-exposed natural plants, then exactF/F2 existence with free tick sequence, then1085transport. These are finite source-prior admissions, not universal family exclusions. No Eye input read/hash/fit.',no_double_qualification='Minimum gap3 proves no adjacent double while the chart is fixed. Exact t49switch can produce boundary doubles at source-dependent q; exposed packets must pass actual no-double checks. No false global boundary theorem is used.'))
 clock('stage1_complete',**dict(cnt));checkpoint('stage1 exact tick controls and synthetic invariant F F2 transport screens')
if __name__=='__main__':main()
