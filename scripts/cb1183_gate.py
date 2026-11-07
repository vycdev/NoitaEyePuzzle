"""Conditional fresh ciphertext-only puzzle gate; never supplied opening truth."""
from cb1183_stage2 import *
def decode(x,tag,boundary):
 if remaining(boundary)<1210:return dict(status='UNRUN',reason='TIME_BEFORE_WHOLE_BEAM_CAP',rows=[],first=None)
 beam=run_beam(x,tag);entries=beam['entries'][:256];fs=toff_filter(x['ct'],[dict(id=e['id'],crib=crib(e,12))for e in entries],tag);cache={};rows=[];first=None
 for i,(e,f)in enumerate(zip(entries,fs)):
  sig=canon(crib(e,12));row=dict(rank=i+1,id=e['id'],filter_status=f['status']);op=G/f'outputs/{tag}_{i:04d}.json'
  if f['status']=='UNSAT':row.update(status='UNSAT',source='PREFILTER1172')
  elif sig in cache:row.update(cache[sig]);row['source']='IDENTICAL_C12_REPLAY'
  elif remaining(boundary)<610:row.update(status='UNRUN',source='TIME_BEFORE_FULL600')
  else:
   z=call('TOFFOLI19',x['ct'],crib(e,12),f'{tag}_{i:04d}',600);row.update(status=z['status'],source='C12',output=pin(op));cache[sig]={k:row[k]for k in ('status','output')}
  rows.append(row);write(G/f'outputs/{tag}.decode.rows.json',rows)
  if row['status']=='SAT':first=dict(rank=i+1,output=row['output']);break
 counts=dict(collections.Counter(r['status']for r in rows));status='SAT'if first else'UNSAT'if len(rows)==256 and all(r['status']=='UNSAT'for r in rows)else'CAPPED'if'CAPPED'in counts else'UNRUN'
 return dict(status=status,first=first,counts=counts,rows=pin(G/f'outputs/{tag}.decode.rows.json'),beam=pin(G/f'outputs/{tag}.beam.json'))
def main():
 clock('stage3_before')
 power=read(R/'POWER1183.json')
 if power['status']!='POWERED':
  write(R/'GATE1183.json',dict(status='NOT_RUN_BEAM_UNPOWERED',power=pin(R/'POWER1183.json'),ciphertext_only_eye_authorized=False,plant_calls=0,null_calls=0,reason='The requested power prerequisite was not met; no fresh gate plants generated.'))
  checkpoint('stage3 ciphertext-only gate skipped under failed power prerequisite');return
 # All decoder inputs and success rules are pushed before fresh cases generated.
 mon=child(['scripts/cb1183_readability.py'],180,'gate_readability');assert mon['reason']=='EXIT'
 write(R/'DECODER_FREEZE1183.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),beam_width=4096,K=256,model=pin(G/'trigram1183.npz'),model_receipt=pin(R/'MODEL1183.json'),plant_seeds=list(range(1183400000,1183400004)),null_seeds=list(range(1183450000,1183450004)),source=pin(ROOT/'scripts/cb1183_sources.py'),solver=pin(ROOT/'scripts/cb1183_tnamed.py'),code=pin(ROOT/'scripts/cb1183_gate.py'),caps=dict(beam=1200,consumer_internal=590,consumer_outer=600),stage3_boundary_seconds=9600,selection='First ranked SAT among top256 complete column-exact beam openings, projected to unchanged C12. Identical projected cribs reuse same sealed result; no answer or language reranking.',success='At least3of4 >=98% correct. Every residual jointly certified by legal returned key and exact full nine-body re-encryption; all4 matched null pipelines UNSAT. CAPPED/UNRUN never count as success. All8 outputs sealed before answer reveal.',null='Independent four-cell block shuffle after49, preserving complete first49 packet, lengths and histograms; source/null law pinned in cb1183_plants.',seal='Input-only files provided to solver processes, answers separate; procedural sealing by one executor, no OS-enforced blind claim.'))
 checkpoint('DECODER_FREEZE1183 frozen ciphertext-only gate before fresh generation')
 for i in range(4):
  mon=child(['scripts/cb1183_plants.py',1183400000+i,1183450000+i],120,f'gate_generate_{i}');assert mon['reason']=='EXIT'
 outputs=[]
 for i in range(4):
  for kind,s in [('plant',1183400000+i),('null',1183450000+i)]:
   out=decode(read(G/f'inputs/{kind}_{s}.json'),f'gate_{kind}_{s}',9600);outputs.append(dict(kind=kind,seed=s,output=out))
 write(R/'GATE_SEALS1183.json',dict(rows=outputs,answers_revealed=False,utc=dt.datetime.now(dt.timezone.utc).isoformat()));checkpoint('stage3 all gate outputs sealed before answer reveal')
 grades=[]
 for row in outputs:
  z=row['output'];g=dict(kind=row['kind'],seed=row['seed'],status=z['status'],success=False)
  if row['kind']=='null':g['success']=z['status']=='UNSAT'
  elif z['first']:
   out=read(ROOT/z['first']['output']['path']);a=read(G/f"answers/plant_{row['seed']}.json");N=sum(map(len,a['plaintext']));correct=sum(x==y for p,q in zip(out['plaintext'],a['plaintext'])for x,y in zip(p,q));assert out['independent_reencryption'];g.update(correct=correct,total=N,success=correct>=math.ceil(.98*N),exact_reencryption=True,equivalence='All residuals jointly certified by legal returned key and exact full packet re-encryption')
  grades.append(g)
 passed=sum(g['success']for g in grades if g['kind']=='plant')>=3 and all(g['success']for g in grades if g['kind']=='null')
 write(R/'GATE1183.json',dict(status='PASS'if passed else'FAIL',grades=grades,plant_successes=sum(g['success']for g in grades if g['kind']=='plant'),ciphertext_only_eye_authorized=passed,freeze=pin(R/'DECODER_FREEZE1183.json')));clock('stage3_complete');checkpoint('stage3 fresh ciphertext-only gate graded')
def single_eye(ct):
 assert read(R/'GATE1183.json')['status']=='PASS';assert not(R/'CIPHERTEXT_ONLY_EYE1183.json').exists()
 out=decode(dict(ct=ct,seed=1183606400),'ciphertext_only_eye',11700);write(R/'CIPHERTEXT_ONLY_EYE1183.json',out)
 if out['first']:
  from cb1183_eye import review
  z=read(ROOT/out['first']['output']['path']);tag=Path(out['first']['output']['path']).stem;out['review']=review(tag,z,ct);write(R/'CIPHERTEXT_ONLY_EYE1183.json',out)
if __name__=='__main__':main()
