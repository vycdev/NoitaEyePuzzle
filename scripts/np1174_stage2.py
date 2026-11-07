"""Frozen naming-hidden ladder; every launched rung includes both plants."""
from np1174_pilot import *
from concurrent.futures import ThreadPoolExecutor
from np1174_source import produce
from np1174_nulls import parent_null
END=START+dt.timedelta(seconds=6000)

def main():
 clock('stage2_start');pilot=read(R/'PILOT1174.json');controls=read(R/'CONTROLS1174.json');controls['full_size']=pilot['full_size'];write(R/'CONTROLS1174.json',controls);designs=[n for n in ('POLEFIX17','TRIADIC17') if all(any(r['design']==n and r['rung']=='AN' and r['plant']==i and r['grade']['success'] for r in pilot['rows']) for i in range(2))]
 rprimary=max(designs,key=lambda n:(sum(r['grade']['success'] for r in pilot['rows'] if r['design']==n and r['rung']=='R'),-sum(r['monitor']['seconds'] for r in pilot['rows'] if r['design']==n and r['rung']=='R'))) if designs else None
 # Both-plant scheduling rule: never start a pair without its whole hard-cap
 # reserve. Easier exact propagation calls leave room for weaker pairs.
 freeze=dict(designs=designs,R_primary=rprimary,R_budget='At most one design receives a fresh R pair, selected by exposed R successes then lower pilot elapsed. This reserves four900s gated calls plus nulls and all42legality calls inside3.5hours. Other R pairs are omitted before either plant.',ordered_rungs=['AN','C24','C12','R','M24'],pair_rule='Before either plant, require two concurrent full-cap calls plus30s seal reserve before Stage2 boundary. If not, omit the entire pair and list both unrun; never skip the second plant because the first walls.',dependency_files=[pin(ROOT/p) for p in ['scripts/m97_1149_models.py','scripts/sd1151_common.py','scripts/rt1065_screen.py','scripts/m86_1084_nulls.py']],native_binary=pin(G/'np1174_native'),catalogue_files=[pin(p) for p in sorted(G.glob('catalog_*')) if any(n in p.name for n in designs)],numerical_workers=2,library_threads_per_worker=1,caps=dict(AN=600,C24=600,C12=600,M24=600,R=900,null=120),source='Nine continuous normalized public windows, exact 1169 opening-tree. No four-character joins, no key/ct/source score filtering. Source mask/copy/no-double/flatness not manufactured.',seeds=read(R/'RESERVATIONS1174.json'),source_books=[x['book'] for x in read(R/'SOURCES1174.json')['books']],selection='First complete exact native witness; lexicographic catalogue phase choices, most constrained phase first; no language scoring',powered='Both plants >=1007/1027; legal alternative key exactly re-encrypts all cells; matched nulls UNSAT for conservative certification',Lstar_order=['R','M24','C12','C24'],gate='Freeze four fresh seeds and four null seeds before generation; all eight outputs sealed before grading; >=3/4 at>=1007, exact re-encryption, all nulls UNSAT. A 3/4 pass is marginal.',stage2_boundary=END.isoformat(),code=[pin(p) for p in sorted((ROOT/'scripts').glob('np1174_*')) if p.suffix in ('.py','.cpp')],procedural_sealing='Single executor; answers kept in separate evaluator files, no OS-enforced blinding claimed')
 write(R/'DECODER_FREEZE1174.json',freeze);checkpoint('DECODER_FREEZE1174 before fresh natural prose plants')
 cohorts={};books=freeze['source_books']
 for n in designs:
  cohorts[n]=[produce(n,1174100000+i,books[i],f'ladder_{n}_{i}') for i in range(2)]
  for i,c in enumerate(cohorts[n]):
   ct=read(ROOT/c['input']['path'])['ct'];null,cert=parent_null(ct,1174150000+i);p=G/f'inputs/ladder_null_{n}_{i}.json';write(p,dict(ct=null,certificate=cert));c['null']=pin(p)
 write(R/'LADDER_INPUT_SEAL1174.json',cohorts);rows=[]
 for rung in freeze['ordered_rungs']:
  for n in designs:
   cap=freeze['caps'][rung];remain=(END-dt.datetime.now(dt.timezone.utc)).total_seconds()
   if (rung=='R' and n!=rprimary) or remain<cap+30:
    rows.append(dict(design=n,rung=rung,status='OMITTED_PAIR_BUDGET',plants=[dict(status='UNRUN_PAIR_BUDGET'),dict(status='UNRUN_PAIR_BUDGET')],nulls=[]));write(R/'LADDER1174.json',dict(rows=rows,cohorts=cohorts));continue
   plants=[];answers=[read(ROOT/c['answer']['path']) for c in cohorts[n]]
   with ThreadPoolExecutor(max_workers=2) as pool:
    futures=[pool.submit(call,dict(name=n,ct=a['ciphertext'],crib=crib_for(a,rung)),f'ladder_{n}_{rung}_{i}',cap) for i,a in enumerate(answers)]
    for i,future in enumerate(futures):
     o,r=future.result();r.update(grade=grade(o,answers[i]),plant=i);plants.append(r)
   nulls=[];powered=all(p['grade']['success'] for p in plants)
   if powered:
    with ThreadPoolExecutor(max_workers=2) as pool:
     futures=[pool.submit(call,dict(name=n,ct=read(ROOT/c['null']['path'])['ct'],crib=crib_for(answers[i],rung)),f'ladder_null_{n}_{rung}_{i}',freeze['caps']['null']) for i,c in enumerate(cohorts[n])]
     for i,future in enumerate(futures):
      o,r=future.result();r['unreadable_certified']=o['status']=='UNSAT';nulls.append(r)
      if o['status']=='SAT':print('NULL_SAT_TEXT',n,rung,i,[''.join(ABC[a] for a in row) for row in o['plaintext']],flush=True)
   row=dict(design=n,rung=rung,plants=plants,nulls=nulls,status='POWERED' if powered and all(x['unreadable_certified'] for x in nulls) else 'WALL');rows.append(row);write(R/'LADDER1174.json',dict(rows=rows,cohorts=cohorts))
 ls={n:next((r for r in freeze['Lstar_order'] if any(x['design']==n and x['rung']==r and x['status']=='POWERED' for x in rows)),None) for n in designs};write(R/'LADDER1174.json',dict(rows=rows,cohorts=cohorts,Lstar=ls));clock('stage2_complete',Lstar=ls);checkpoint('stage2 both-plant naming-hidden natural-prose ladder')
if __name__=='__main__':main()
