"""Post-stop verification wrapper; never changes frozen code or scientific outputs."""
import study474 as S
B=S.B;O=S.O;G=S.GEN;L=S.L

def main():
 B.clock('Closeout before complete replay/rebuild');S.check_freeze();receipts=[]
 stages=['coarse']+[f'cal_{i}_{j}' for i in range(10) for j in range(5)]+['pilot']
 for name in stages:
  before=B.read(O/(name.upper()+'.json'));L.CTX.clear();L.CTX.update(before['context'])
  jobs=B.read(G/(name+'_jobs.json'));trials=list(dict.fromkeys(q['trial'] for q in jobs));arms=list(dict.fromkeys(q['id'] for q in jobs))
  if name!='pilot':S.replay(name)
  z,ss=B.export_finalize(B.rows(G/(name+'_raw.jsonl')),arms,trials,G/('verified_'+name))
  assert z==before
  assert (G/('verified_'+name)/'report.md').read_bytes()==(G/name/'report.md').read_bytes()
  validation=B.read(G/('verified_'+name)/'validation.json')
  receipts.append(dict(stage=name,groups=len(trials),originals=validation['originals'],nulls=validation['nulls'],physical_characters=validation['physical_characters'],source_key_null_seed_replay='byte-identical',scores_aggregates_reports='byte-identical'))
  print(name+' verified',flush=True)
 p=B.read(O/'PILOT_CONTROL.json');assert p['verdict']=='FAILED_CONTROL'
 L.CTX.update(phase='pilot',matched=[x['id'] for x in B.read(O/'SELECTION.json')['selected']],controls=False,stop=None)
 ss=B.rows(G/'pilot/scores.jsonl');arms=['NAT']+L.CTX['matched'];z=L.finalizer(ss,arms)
 assert z['verdict']=='FAILED_CONTROL';B.save(O/'PILOT_FINALIZED.json',z);(O/'PILOT_REPORT.md').write_text(L.render(z))
 B.save(O/'VERDICT.json',dict(verdict=z['verdict'],stage_reached=3,main_groups_per_cell=0,reason='Fresh K0-NAT E8 median0.3250536864710093 falls below frozen[0.33,0.60] window; all selected S2 controls pass; no retuning',readable_unknown_text=False))
 B.save(O/'STAGE4_NOT_RUN.json',dict(status='NOT_RUN',blocking_rule='Stage3 any control failure -> FAILED_CONTROL',failed_control='K0-NAT E8 0.3250536864710093 <0.33',main_guard='main command assertion rejected invocation before jobs or draws',genuine_rule_blocker=True))
 B.save(O/'REPLAY_AND_REBUILD.json',dict(status='PASS',stages=receipts,total_originals=sum(x['originals'] for x in receipts),total_nulls=sum(x['nulls'] for x in receipts),physical_characters=sum(x['physical_characters'] for x in receipts),scope='Every completed physical packet seed-replayed, exported, independently physically decoded/re-encrypted, rescored, reaggregated, and numerical report rebuilt. Repeated dose groups are not independent experimental units.'))
 S.check_freeze();B.clock('Closeout complete replay/rebuild checkpoint')
if __name__=='__main__':main()
