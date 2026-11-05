"""Repair source-only preflights before any affected cohort is planted.
Never rerun a sealed pilot/gate or a consumed Eye call. Decoder and grading stay fixed.
"""
from ec1070_campaign import *
import ec1070_campaign as original

def main():
 clock('stage2_source_preflight_repair2_start')
 status=read(R/'STATUS1070.json')['machines'];write(R/'STATUS_BEFORE_SOURCE_REPAIR2_1070.json',dict(machines=status))
 pending=[s for s in status if s['verdict']=='DEFERRED'and'usable prose books'in s['reason']]
 if not pending:
  print('No incomplete source-only preflight',flush=True);return
 original_res=read(R/'RESERVATIONS1070.json');allocated={b for p in R.glob('RESERVATIONS_SOURCE_SUPPLEMENT*1070.json')for a in read(p)['allocations']for b in a['extra_reserved_ids']};unused=[r['book']for r in original_res['books']if r['machine']in ['DTRI','S3C7C41','W13C5']and r['book']not in allocated];allocations=[]
 assert not (R/'SOURCE_REPAIR2_FREEZE1070.json').exists(),'No source repair2 redo'
 for s in sorted(pending,key=lambda s:next(r['seconds']for r in read(R/'PRICE1070.json')['machines']if r['machine']==s['machine'])):
  m=s['machine'];stage='gate'if(R/f'{m}_PILOT1070.json').exists()and read(R/f'{m}_PILOT1070.json')['passed']else'pilot'
  assert not (R/f'{m}_{stage.upper()}_INPUT_SEAL1070.json').exists(),'No sealed cohort can be retried'
  assert not (R/f'{m}_EYE_ACCESS1070.json').exists(),'No consumed Eye stage can be retried'
  extras=unused[:16];unused=unused[16:];assert len(extras)==16
  allocations.append(dict(machine=m,cohort=stage,extra_reserved_ids=extras,old_source_preflight=pin(next(p for p in [R/f'{m}_{stage.upper()}_SOURCE_FREEZE_SUPPLEMENT1070.json',R/f'{m}_{stage.upper()}_SOURCE_FREEZE1070.json']if p.exists())),input_seal_exists=False))
 supplement=R/'RESERVATIONS_SOURCE_SUPPLEMENT2_1070.json';write(supplement,dict(before_affected_plants=True,reserved_ids=[b for a in allocations for b in a['extra_reserved_ids']],used_ids=[],books=[dict(book=b,machine=a['machine'],role=a['cohort']+'_candidate_supplement')for a in allocations for b in a['extra_reserved_ids']],allocations=allocations,origin='Already reserved and freshness-checked unused public books from the three zero-lawful-domain machines. No new unreserved ID or protected alias is followed.',no_plant_regeneration=True))
 # Recompile only three campaign functions in an isolated namespace. Changes
 # are confined to source-candidate extension and the new source-freeze filename.
 text=(ROOT/'scripts/ec1070_campaign.py').read_text();tree=ast.parse(text);defs=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ['sources','prepare','cohort']]
 src=ast.unparse(ast.Module(body=defs,type_ignores=[]));old="candidates = [r['book'] for r in records if r['machine'] == m and r['role'] == stage + '_candidate']"
 assert old in src
 src=src.replace(old,old+"\n    extra = next((a['extra_reserved_ids'] for a in read(R / 'RESERVATIONS_SOURCE_SUPPLEMENT2_1070.json')['allocations'] if a['machine'] == m and a['cohort'] == stage), [])\n    candidates += extra")
 src=src.replace('_SOURCE_FREEZE1070.json','_SOURCE_FREEZE_SUPPLEMENT2_1070.json')
 ns=original.__dict__.copy();exec(compile(src,'unchanged_campaign_with_preplant_source_append1070','exec'),ns)
 write(G/'source_repair2_functions.py.txt',dict(code=src))
 write(R/'SOURCE_REPAIR2_FREEZE1070.json',dict(before_affected_plants=True,reason='Two or more8-book pools may contain fewer than4eligible English prose books. This is regenerable public-source preflight work, not an external blocker. Expand only unplanted cohorts using independently freshness-checked unused reservations. No plaintext/output-based selection and no failed pilot/gate retry.',allocations=allocations,code=pin(Path(__file__)),campaign_parent=pin(ROOT/'scripts/ec1070_campaign.py'),compiled_functions=pin(G/'source_repair2_functions.py.txt'),engine_unchanged=pin(G/'ec1070_engine'),seed_selector_null_gate_and_eye_rules_unchanged=True,required='Same4/4exact, all9reencrypt,0/4null; all8outputs pushed before answers, oneEyecallafterfreshgate. The old partial source freeze is preserved.'))
 checkpoint('freeze fresh source-only preflight supplements before any affected cohort plants')
 for allocation in allocations:
  m=allocation['machine'];stage=allocation['cohort'];ctrl=next(r for r in read(R/'CONTROLS1070.json')['machines']if r['machine']==m)
  if clock('stage2_before_source_repair_machine',machine=m)>=10800:continue
  try:
   if stage=='pilot':
    pilot=ns['cohort'](m,'pilot')
    if not pilot['passed']:
     replacement=dict(machine=m,verdict='DEFERRED'if pilot['capped']else'PILOT_FAIL',pilot_score=pilot['exact_successes'],gate_score=None,reason='UNKNOWN cap'if pilot['capped']else'Exact/null rule failed')
     status=[replacement if s['machine']==m else s for s in status];write(R/'STATUS1070.json',dict(machines=status,workers=1));continue
   gate=ns['cohort'](m,'gate')
   if not gate['passed']:replacement=dict(machine=m,verdict='DEFERRED'if gate['capped']else'GATE_FAIL',pilot_score=4,gate_score=gate['exact_successes'],reason='UNKNOWN cap'if gate['capped']else'Exact/null rule failed')
   else:
    actual=original.eye(m);replacement=dict(machine=m,verdict=actual['verdict'],pilot_score=4,gate_score=4,eye_wall_seconds=actual['wall_seconds'],keys_counted=actual['nominal_keys_counted'],admissible_keys=actual['admissible_keys_counted'],legal_keys=actual['legal_keys'])
   status=[replacement if s['machine']==m else s for s in status];write(R/'STATUS1070.json',dict(machines=status,workers=1))
  except Exception as e:
   write(R/f'{m}_SOURCE_REPAIR2_EXCEPTION1070.json',dict(error=repr(e)));print('SOURCE REPAIR EXCEPTION',m,repr(e),flush=True)
 clock('stage2_source_preflight_repair2_complete');checkpoint('checkpoint recovered public-source preflights and final affected-machine verdicts')
if __name__=='__main__':main()
