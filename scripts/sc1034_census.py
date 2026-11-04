"""Frozen, nulls-first complete keyword root census on public Eye puzzle text."""
from sc1034_common import *
from sc1034_nulls import null904
from sc1034_null959 import certificate

def main():
 clock('stage2_start');check(4800,6600);f=read(R/'CENSUS_PROTOCOL1034.json');mark=read(R/'CENSUS_FROZEN_PUSHED1034.json');assert mark['protocol_sha256']==sha(R/'CENSUS_PROTOCOL1034.json')and mark['pushed_before_eye_read']
 assert sha(G/'root_engine')==f['binary']['sha256'];assert sha(ROOT/'scripts/sc1034_independent.py')==f['physical_checker']['sha256']
 for v in f['null_implementation']:assert sha(v['path'])==v['sha256']
 jobs=[];j=0
 for admitted in f['admitted']:
  A=admitted['A'];rung=admitted['rung'];m=next(m for m in f['menus']if m['A']==A and m['rung']==rung);assert sha(m['menu']['path'])==m['menu']['sha256']
  for e in read(m['menu']['path']):jobs.append(dict(A=A,rung=rung,j=j,entry=e));j+=1
 # First and only dedicated Eye packet read; the hash came from committed metadata.
 pp=ROOT/'results/finnish_natural_1004_20261104/generated/EYE_INPUT.json';assert sha(pp)==f['eye_packet_sha256'];raw=pp.read_bytes();(G/'EYE_INPUT1034.json').write_bytes(raw);parent=json.loads(raw)['ciphertext'];validate_framing(parent)
 start=time.monotonic();rows=[];halt=None
 for kind in['null','Eye']:
  for job in jobs:
   check(1,6600)
   if time.monotonic()-start+65>f['stage2_census_machine_seconds']:
    halt='FROZEN80_MINUTE_CENSUS_CAP';break
   A=job['A'];rung=job['rung'];j=job['j'];e=job['entry'];ct=parent
   if kind=='null':
    seed=1034900000+4*j;ct,cert=null904(parent,seed);assert ct is not None,cert;cc=certificate(parent,ct,cert['permutation']);assert all(cc['checks'].values()),cc;write(G/f'eye_null_{j}.json',dict(ciphertext=ct,production=cert,independent=cc))
   x=call(f'census_{kind}_{j}',packet(ct,e,A,cap=f['cap_per_entry_seconds']));s=x['summary'];assert s['root_completed']==0,'COMPLETE_ROOT_STOP'
   assert not s['exhaustive']or s['words']==A*A
   assert len(s['first_contradictions'])+len(s['survivor_ids'])==s['words']
   hist=collections.Counter((a[1],a[2],a[3])for a in s['first_contradictions'])
   row=dict(j=j,A=A,rung=rung,entry=e['rank'],kind=kind,status='COMPLETE'if s['exhaustive']else'UNRESOLVED',keyword_roots_visited=s['words'],survivor_ids=s['survivor_ids'],first_contradiction=s['first_contradictions'][0]if s['first_contradictions']else None,contradiction_histogram=[[*k,v]for k,v in sorted(hist.items())],call_name=x['name'],input_sha256=x['input']['sha256'],output_sha256=x['output']['sha256'])
   rows.append(row);append(G/'CENSUS_JOURNAL1034.jsonl',row)
   if len(rows)%100==0:clock('stage2_progress',population=kind,calls=len(rows),root_survivors=sum(len(r['survivor_ids'])for r in rows))
  clock('stage2_population_complete',population=kind,calls=sum(r['kind']==kind for r in rows),halt=halt)
  if halt:break
 from scipy.stats import fisher_exact
 arms=[]
 for arm in f['admitted']:
  A=arm['A'];rung=arm['rung'];rr=[r for r in rows if r['A']==A and r['rung']==rung];eyes=[r for r in rr if r['kind']=='Eye'];nulls=[r for r in rr if r['kind']=='null'];n=next(m['entries']for m in f['menus']if m['A']==A and m['rung']==rung)
  eyealive=sum(bool(r['survivor_ids'])for r in eyes);nullalive=sum(bool(r['survivor_ids'])for r in nulls);unresolved=sum(r['status']=='UNRESOLVED'for r in rr);complete=len(eyes)==len(nulls)==n and not unresolved
  table=[[eyealive,len(eyes)-eyealive],[nullalive,len(nulls)-nullalive]];p=float(fisher_exact(table,alternative='greater').pvalue)if complete else None
  path=R/f'CENSUS_A{A}_{rung}_ENTRIES1034.jsonl';path.write_text(''.join(canon(r)+'\n'for r in rr));arms.append(dict(A=A,rung=rung,entries=n,Eye_entries_run=len(eyes),null_entries_run=len(nulls),Eye_entries_with_survivors=eyealive,null_entries_with_survivors=nullalive,Eye_root_survivors=sum(len(r['survivor_ids'])for r in eyes),null_root_survivors=sum(len(r['survivor_ids'])for r in nulls),unresolved=unresolved,status='LEGALITY_EMPTY'if complete and not eyealive else'OPEN'if complete else'UNRESOLVED',one_sided_exact_p=p,table=table,SIGNAL=bool(complete and p<.01),rows=pin(path),survivors=[dict(j=r['j'],kind=r['kind'],entry=r['entry'],keyword_ids=r['survivor_ids'])for r in rr if r['survivor_ids']]))
 write(R/'CENSUS1034.json',dict(status='COMPLETE'if not halt else'INCOMPLETE',arms=arms,calls=len(rows),halt=halt,nulls_all_before_Eye=all(r['kind']=='null'for r in rows[:len(jobs)]),rootmode_only=True,language_calls=0,naming_calls=0,keys=0,readable_text=False,seconds=time.monotonic()-start,all_admitted_LEGALITY_EMPTY=all(a['status']=='LEGALITY_EMPTY'for a in arms),scope='Only frozen MENUS1026 blank-field forms under A4, full keywords and both stated alphabets; no family exclusion or recovered plaintext. Entry dependence and one parent make comparison conditional; six separate frozen tests have no multiplicity correction.'))
 clock('stage2_primary_complete',calls=len(rows),arms=[dict(A=a['A'],rung=a['rung'],status=a['status'],eye=a['Eye_entries_with_survivors'],null=a['null_entries_with_survivors'],p=a['one_sided_exact_p'])for a in arms])
if __name__=='__main__':main()
