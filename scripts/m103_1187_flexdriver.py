"""Round-robin census with frozen 30-minute engine-concentration rule."""
from m103_1187_models import *

def collect(names):
 rows=[]
 for name in names:
  cases=[read(p) for p in sorted((G/'outputs').glob(f'a3case_{name}_*.json'))];iid=[x for x in cases if not x['conditioned']];cond=[x for x in cases if x['conditioned']]
  exact=[x['first_death'] if x['first_death'] is not None else 1028 for x in iid if x['status'] in ('EXACT_DEATH','SAT_THROUGH1027')]
  capped=sum(x['status']=='CAPPED' for x in cases);v='UNMEASURABLE' if len(cases)>=16 and capped>8 else 'RIGID' if len(iid)==8 and len(exact)==8 and sorted(exact)[3]+sorted(exact)[4]<510 else 'FLEXIBLE' if len(iid)==8 and all(x['last_sat']>=254 for x in iid) and sorted(x['last_sat']+1 for x in iid)[3]+sorted(x['last_sat']+1 for x in iid)[4]>=510 else 'UNRESOLVED'
  rows.append(dict(name=name,verdict=v,iid_median=None if len(exact)!=8 else (sorted(exact)[3]+sorted(exact)[4])/2,iid_cases=len(iid),conditioned_cases=len(cond),capped_cases=capped,cases=cases,completed_exact=len([x for x in cases if x['status'] in ('EXACT_DEATH','SAT_THROUGH1027')])))
 write(R/'A3_1187.json',rows);return rows

def main():
 clock('stage2_A3_before');a1={x['name']:x for x in read(R/'A1_1187.json')};a2={x['name']:x for x in read(R/'A2_1187.json')};cols=read(R/'A2C1187.json');names=[x['name'] for x in cols if x['verdict']=='PASS' and a1[x['name']]['verdict']=='WITNESS' and a2[x['name']]['verdict']=='PASS'];base=time.monotonic();boundary=START+dt.timedelta(seconds=4900)
 os.environ['M103_STAGE_BOUNDARY']=str(boundary.timestamp())
 schedule=[(n,i,c) for i in range(8) for c in (False,True) for n in names]
 write(R/'A3_SCHEDULE1187.json',dict(eligible=names,schedule=schedule,query_seconds=60,per_packet_maximum_seconds=750,stage_boundary=boundary.isoformat(),priority='Roundrobin sample0iid/openingperdesign;after1800sfewerthanhalfresolve,concentrateclosest by exactcompleted count then upperbracket size then states. Boundary is scientific time limit; unstartedcallsremainUNRUN.'))
 focused=None
 for name,i,c in schedule:
  if dt.datetime.now(dt.timezone.utc)>boundary:break
  rows=collect(names)
  if focused is None and time.monotonic()-base>=1800:
   resolved=sum(r['verdict'] in ('RIGID','FLEXIBLE') for r in rows)
   if resolved<len(names)/2:
    focused=min(rows,key=lambda r:(-r['completed_exact'],min((x['first_unsat']-x['last_sat'] if x['first_unsat'] is not None else 1028) for x in r['cases']) if r['cases'] else 1029,FINITE[r['name']],r['name']))['name'];write(R/'A3_CONCENTRATION1187.json',dict(elapsed=time.monotonic()-base,design=focused,resolved=resolved,total=len(names),rule='new2000',ranking_snapshot=rows))
  if focused and name!=focused:continue
  seed=1187640000+1000*DESIGNS.index(name)+100*int(c)+i;out=G/f'outputs/a3case_{name}_{int(c)}_{i}.json'
  if out.exists():continue
  # This foreground controller is not a numerical worker; each elementary
  # solver query is its own directly supervised child, in flex.py.
  subprocess.run([PY,'scripts/m103_1187_flex.py',name,str(seed),str(int(c)),str(out),'60'],check=True)
  collect(names)
 clock('stage2_A3_census_complete');collect(names);checkpoint('stage2 exact flexibility census with sixty-second elementary calls')
if __name__=='__main__':main()
