import sys;sys.dont_write_bytecode=True
"""Validate all final annealed proposals exactly; supplies no evaluator answers."""
from lg1013_run import *
def main():
 clock('stage2_final_naming_validation_begin');assert(R/'PILOT_OUTPUT_SEAL1013.json').exists();rows=[];ss=[]
 for i in range(4):
  p=read(G/f'inputs/pilot_packet{i}.json');raw=json.loads((G/f'outputs/pilot_p{i}_a2.jsonl').read_text().splitlines()[-1]);q=raw['best_q'];assert sorted(q)==list(range(83))
  p['q']=q;p['cap']=5;p['limit']=10000
  got,s=solve(f'verify_final_anneal_p{i}',p,0);ss.append(s);assert s['status']in['EMPTY','EXHAUSTIVE']
  assert all(h['q']==q and verify(h,p)is not None for h in got)
  decoded=PHYSICAL.decode('M61_A4',[d[0]for d in p['domains']],q,p['ct'],p['a']);legal=decoded is not None and all(t[:len(c)]==c for t,c in zip(decoded,p['cr']))
  assert legal==bool(got)
  rows.append(dict(plant=i,A=p['a'],proposal_q_sha256=hashlib.sha256(canon(q).encode()).hexdigest(),exact_status=s['status'],keys=s['keys'],legal=legal,independent_physical_reencryption=legal,refuted_exactly=not legal))
 seal('FINAL_NAMING_VALIDATION_SEAL1013.json',ss);write(R/'FINAL_NAMING_VALIDATION1013.json',dict(status='PASS',rows=rows,unknown_key_recovery_credit=0,scope='Same exact base propagation with complete supplied final naming. Never uses planted naming/text. Separate physical decoder agrees.'))
 clock('stage2_final_naming_validation_complete')
if __name__=='__main__':main()
