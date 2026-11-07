"""The six1164 finite puzzle oracles and two full-size true-start controls."""
from em1170_pipeline import *
def main():
 pre=os.environ.get('EM1170_CONTROL_PREFIX','')
 ns=dict(random=random,itertools=itertools);defs(ROOT/'scripts/cm1164_z83.py',{'bank','shift_options','draw','emit'},ns);defs(ROOT/'scripts/cm1164_controls.py',{'brute'},ns);rows=[]
 for case in range(6):
  n=5;A=2;r=random.Random(1164010000+case);k=ns['draw'](1164010000+case,n,A);pt=[[r.randrange(A) for _ in range(6)],[r.randrange(A) for _ in range(5)]];ct=ns['emit'](k,pt);expected=ns['brute'](ct,n,A)
  hint=dict(key=draw(1170010000+case,n=n,A=A),plaintext=[[1-a for a in row] for row in pt]);o,raw,mon=exact_call(dict(ciphertext=ct,n=n,A=A,model='M1',enumerate_keys=True,proposal=hint),120,pre+'oracle'+str(case),control=True)
  if o['status']=='CAPPED':rows.append(dict(case=case,status='CAPPED'));continue
  actual={(tuple(v[:n]),tuple(v[n:n+A])) for v in raw['key_rows']};assert o['status']=='COMPLETE' and actual==expected;rows.append(dict(case=case,status='PASS',keys=len(actual),complete_key_set_equal=True,misleading_hints_do_not_remove_keys=True,seconds=o['seconds']))
 full=[]
 for i,rung in enumerate(('K','R')):
  seed=1170030000+i;key=draw(seed);rng=random.Random(seed);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=emit(key,pt);truth=dict(key=key,plaintext=pt);spec=dict(ciphertext=ct,model='M1',iterations=3,restarts=1,true_start=True,diagnostic_truth=truth)
  if rung=='K':spec['supplied_naming']=key['reset']
  o,s=run(spec,120,pre+'true_start_'+rung)
  if o['result']['status']=='CAPPED':o,s=run(spec,600,pre+'true_start_'+rung+'_rerun')
  if o['result']['status']=='CAPPED':full.append(dict(rung=rung,status='CAPPED'));continue
  p=read(ROOT/o['proposal']['path']);assert o['result']['status']=='SAT' and correct(o,truth)==1027;assert all(t['correct']==1027 and t['r_correct']==27 and t['naming_correct']==83 for t in p['trace']);verify(o['result']['key'],o['result']['plaintext'],ct)
  ap=G/f'answers/{pre}control_{rung}.json';write(ap,dict(seed=seed,key=key,plaintext=pt,ciphertext=ct));full.append(dict(rung=rung,status='PASS',correct=1027,r_correct=27,naming_correct=83,iterations=3,seconds=o['seconds'],answer=pin(ap),seal=s))
 write(R/('CONTROLS_FINAL1170.json' if pre else 'CONTROLS1170.json'),dict(status='PASS' if all(x['status']=='PASS' for x in rows+full) else 'CAPPED',reduced_oracles=rows,full_true_start=full))
if __name__=='__main__':main()
