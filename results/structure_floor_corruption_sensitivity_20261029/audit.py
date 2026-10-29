import json,subprocess,sys,hashlib,copy
import study as S
import finalize as F
sys.path.insert(0,'/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts');import marathon8b_card_20261029 as card

def audit(tag,additional=False):
 obs=S.rows(S.G/(tag+'_observations.jsonl'));allq=S.prepare_packets();ids={v['trial'] for v in obs};qs=[p for p in allq if p['trial'] in ids];F.validate(obs,qs)
 chosen=[]
 for lang in ('en','fi'):
  x=[q for q in allq if q['language']==lang];chosen.extend(q['trial'] for q in x[(4 if additional else 0):(8 if additional else 4)] if q['trial'] in ids)
 z=[v for v in obs if v['trial'] in chosen];inp=S.G/(tag+'_audit_in.jsonl');out=S.G/(tag+'_audit_out.jsonl');S.write(inp,[{'S':v['S']} for v in z]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(S.O/'independent_282.cjs'),str(inp),str(out)],check=True)
 ds=S.rows(out);assert len(ds)==len(z)
 for v,d in zip(z,ds):
  assert d['H']==v['H'] and d['cuts']==v['cuts']
  old=v['score'];new,cert=card.score({'S':v['S'],'H':d['H']});
  for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):assert old[k]==new[k],(k,old[k],new[k])
  if old['closure_status']!='UNKNOWN' and new['closure_status']!='UNKNOWN':assert (old['closures'],old['closure_status'])==(new['closures'],new['closure_status'])
  for k in S.C.FLOORS:
   if old['hits'][k] is not None and new['hits'][k] is not None:assert old['hits'][k]==new['hits'][k]
  if old['triangle_agreements']>0:assert cert['triangle'] and cert['triangle']['agree']==old['triangle_agreements'] and cert['triangle']['fail']==0
 S.dump(S.G/(tag+'_audit_receipt.json'),{'validated_all':len(obs),'independent_detector_graph':len(z),'audit_trials':chosen,'status':'PASS','closure_audit':'independent 10 second cap; incomplete comparisons excluded'})
 print('audit PASS',len(obs),len(z),flush=True)
if __name__=='__main__':audit(sys.argv[1],len(sys.argv)>2)
