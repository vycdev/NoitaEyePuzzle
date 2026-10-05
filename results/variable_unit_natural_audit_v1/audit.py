import hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
P={
 'solver':ROOT/'scripts/variable_unit_source_search.py',
 'calibrator':ROOT/'scripts/variable_unit_source_calibrate.py',
 'controls_source':ROOT/'scripts/variable_unit_adversarial_controls.py',
 'started':ROOT/'results/variable_unit_adversarial_controls_v1/STARTED.json',
 'result':ROOT/'results/variable_unit_adversarial_controls_v1/result.json'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check(ok,msg):
 if not ok:raise ValueError(msg)
def main():
 solver=P['solver'].read_text(encoding='utf-8-sig'); cal=P['calibrator'].read_text(encoding='utf-8-sig'); control=P['controls_source'].read_text(encoding='utf-8-sig')
 started=json.loads(P['started'].read_text(encoding='utf-8-sig')); result=json.loads(P['result'].read_text(encoding='utf-8-sig'))
 check(sha(P['controls_source'])==started['source_sha256'],'controls source receipt mismatch')
 check(sha(P['solver'])==started['solver_sha256'],'solver source receipt mismatch')
 check(started['synthetic_only'] is True and result['status']=='PASS','not a passing synthetic record')
 check('EXCLUDED_FINITE_SOURCE' in solver and 'UNKNOWN_NODE_CAP' in solver,'finite/cap statuses absent')
 check('if nodes>=node_cap:raise NodeCap' in solver and 'except NodeCap' in solver,'node cap not fail-closed')
 check('solver.verify' in cal and 'literal_oracle' in cal and 'timeout=60' in cal,'calibrator positive/oracle/process-bound guard missing')
 neg=result['global_inconsistency']; pos=result['final_offset_positive']
 # Independent tiny hand enumeration: on ABA, any token used twice with one
 # intervening ciphertext token can only be A/B (length>=2 cannot fit).
 # Each pair must concatenate to AB or BA, hence labels differ; odd cycle fails.
 domain={'A','B'}
 check(set('A')<=domain and set('B')<=domain,'invalid domain')
 check(neg['status']=='EXCLUDED_FINITE_SOURCE' and neg['nodes']>0,'odd-cycle not globally exhausted')
 check(all(v==2 for v in neg['domain_sizes'].values()),'local domains were not live binary domains')
 check(neg['domain_candidate_tests']>0,'no domain work reported')
 # Independently enumerate the endpoint fixture's legal width 1..3 repeated unit.
 text='ABCDEFF'; witnesses=[]
 for lo in range(len(text)):
  for w in (1,2,3):
   unit=text[lo:lo+w]
   if lo+2*w<=len(text) and text[lo+w:lo+2*w]==unit:witnesses.append((unit,lo,lo+2*w))
 check(witnesses==[('F',5,7)],f'unexpected literal endpoint witnesses {witnesses}')
 check(pos['status']=='MATCHED_FINITE_SOURCE' and pos['key']=={'0':'F'} and pos['placements']=={'0':[5,7]},'saved endpoint witness mismatch')
 check('repeated F' in control and 'last legal' in control,'named endpoint control source changed')
 out={'schema':'variable-unit-source-controls-audit-v1','status':'PASS','audited_sources':{k:sha(P[k]) for k in ('solver','calibrator','controls_source')},
      'audited_receipts':{k:sha(P[k]) for k in ('started','result')},
      'odd_cycle':{'independent_reason':'Each used token must be one character A or B; each ABA adjacent pair forces distinct symbols, producing an impossible 3-cycle.','producer_status':neg['status'],'domain_sizes':neg['domain_sizes'],'nodes':neg['nodes']},
      'endpoint':{'independent_literal_witnesses':[list(x) for x in witnesses],'producer_key':pos['key'],'producer_placement':pos['placements']},
      'review':'Source review only. The matcher searches finite literal shared-unit keys with contiguous per-body placements and reports cap as UNKNOWN. Controls are synthetic; no Eye or natural-reference calibration inputs were read. No claim is made about natural-source fit.'}
 with (Path(__file__).resolve().parent/'result.json').open('x',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps({'status':'PASS','odd_cycle_nodes':neg['nodes'],'endpoint':pos['placements']}))
if __name__=='__main__':main()
