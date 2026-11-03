"""Independent Marathon69 recount. Imports no sweep implementation or controller.
Physical reference reconstructs tables and positions from public puzzle rules.
"""
from m69_986_common import *
import m69_986_reference as V
from m69_986_nullcert import certificate

def outputcheck(inp_path,out_path,expected=None):
 inp=read(inp_path);out=read(out_path);j=inp['proposal'];covered=0;ix=0;position=out['ranges'][0][0];seen=[]
 for row in out['rows']:
  while ix<len(out['ranges'])and position==out['ranges'][ix][1]:
   ix+=1
   if ix<len(out['ranges']):position=out['ranges'][ix][0]
  assert ix<len(out['ranges']);assert row['begin']==position and row['end']<=out['ranges'][ix][1];assert row['end']-row['begin']==row['seed_count'];assert row['begin']<=row['end'];assert sum(row['depth_histogram'].values())==row['seed_count'];assert row['hits']==sorted(set(row['hits']));assert all(row['begin']<=s<row['end']for s in row['hits']);covered+=row['seed_count'];position=row['end'];seen+=row['hits']
 assert seen==out['hits'];assert out['complete']==(covered==sum(b-a for a,b in out['ranges']));assert out['input_sha256']==digest(inp['ciphertext'])
 replays=[]
 for seed in seen:
  text=V.codec(j,seed,inp['ciphertext'],True);assert text is not None;assert V.codec(j,seed,text)==inp['ciphertext'];replays.append(dict(seed=seed,all1027reencrypt=True,exact_planted_text=text==expected if expected is not None else None))
 return dict(name=out_path.name,covered_seeds=covered,complete=out['complete'],hits=seen,replays=replays,sha256=sha(out_path),seconds=out['seconds'])

def main():
 clock('stage6_before');rows=[];nulls=[];plants=[]
 for p in sorted((G/'outputs').glob('pilot2_*.json')):
  inp=G/'inputs'/p.name;expected=None
  if 'null'not in p.name:
   ans=read(G/'answers'/p.name);expected=ans['source']['plaintext'];assert V.provenance(ans['source'])==1027;plants.append(dict(name=p.name,seed=ans['seed'],table_sha256=digest(V.tables(read(inp)['proposal'],ans['seed']))))
  rows.append(outputcheck(inp,p,expected))
 for row in read(R/'PILOT_NULL_CERTIFICATES.json')['rows']:
  j=row['proposal'];parent=read(G/'inputs'/f'pilot2_{j:02d}_0.json')['ciphertext'];child=read(G/'inputs'/f'pilot2_{j:02d}_null.json')['ciphertext'];ans=read(G/'answers'/f'pilot2_{j:02d}_0.json');ind=certificate(parent,child,row['production']['permutation'],extra_pairs=ans['source']['pairs']);assert ind==row['independent'];nulls.append(dict(name=f'pilot2_{j:02d}_null',label=ind['label']))
 for p in sorted((G/'outputs').glob('gate_*.json')):
  inp=G/'inputs'/p.name;expected=None
  if 'null'not in p.name:
   ans=read(G/'answers'/p.name);expected=ans['source']['plaintext'];assert V.provenance(ans['source'])==1027;ct=read(inp)['ciphertext'];assert V.codec(read(inp)['proposal'],ans['seed'],expected)==ct;f=V.facts(ct,ans['source']);assert f['shifted_copies']==18;plants.append(dict(name=p.name,seed=ans['seed'],table_sha256=digest(V.tables(read(inp)['proposal'],ans['seed'])),opening_forks=36,shifted_copies=18))
  rows.append(outputcheck(inp,p,expected))
 if(R/'GATE_NULL_CERTIFICATES.json').exists():
  for row in read(R/'GATE_NULL_CERTIFICATES.json')['rows']:
   parent=read(G/'inputs'/(row['plant']+'.json'))['ciphertext'];child=read(G/'inputs'/(row['name']+'.json'))['ciphertext'];ind=certificate(parent,child,row['production']['permutation'],extra_pairs=row['pairs']);assert ind==row['independent'];nulls.append(dict(name=row['name'],label=ind['label']))
 if(R/'EYE_RESULTS.json').exists():
  ct=read(G/'EYE_INPUT.json')['ciphertext']
  for p in sorted((G/'outputs').glob('eye_*_null*.json')):rows.append(outputcheck(G/'inputs'/p.name,p))
  for result in read(R/'EYE_RESULTS.json')['rows']:
   j=result['proposal'];p=G/'outputs'/f'eye_{j:02d}.json'
   if p.exists():
    # Construct the minimal input record locally; production controller is not imported.
    inp=G/'inputs'/f'eye_{j:02d}.json';write(inp,dict(ciphertext=ct,proposal=j));rec=outputcheck(inp,p);assert rec['covered_seeds']==result['covered_seeds'];assert result['covered_ranges']==[[r['begin'],r['end']]for r in read(p)['rows']];rows.append(rec)
   for cert in (read(R/f'EYE_NULL_CERTIFICATES_{j:02d}.json')['rows']if(R/f'EYE_NULL_CERTIFICATES_{j:02d}.json').exists()else[]):
    child=read(G/'inputs'/(cert['name']+'.json'))['ciphertext'];ind=certificate(ct,child,cert['production']['permutation']);assert ind==cert['independent'];nulls.append(dict(name=cert['name'],label=ind['label']))
 # Every output is sealed before reference grading/reading; seals bind all files.
 seals=[]
 for p in sorted(R.glob('*SEAL*.json')):
  if 'V1_UNCREDITED'in p.name:continue
  obj=read(p)
  if 'rows'in obj:
   for r in obj['rows']:
    path=ROOT/r['path']if 'path'in r else G/'outputs'/(r['name']+'.json');assert sha(path)==r['sha256'];seals.append(str(path.relative_to(ROOT)))
  elif 'path'in obj:assert sha(ROOT/obj['path'])==obj['sha256'];seals.append(obj['path'])
 write(R/'RECOUNT.json',dict(label='PASS',outputs=rows,plant_table_reconstructions=plants,null_certificates=nulls,all_ranges_recounted_without_gaps_or_overlap=True,all_physical_reencryptions_exact=True,sealed_outputs_checked=len(seals),total_seed_visits=sum(r['covered_seeds']for r in rows),independence='No import of sweep/native/controller; Python PRNG, table rules and physical card positions authored separately from production native implementation; same executor, not independent human blinding.'))
 clock('stage6_checkpoint',outputs=len(rows),plants=len(plants),nulls=len(nulls),seed_visits=sum(r['covered_seeds']for r in rows))
if __name__=='__main__':stage('recount',main)
