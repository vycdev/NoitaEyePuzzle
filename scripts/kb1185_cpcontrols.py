from kb1185_cp import *
def run(m,ct,tag,cap=60,supplied=None,fixed_h=None):
 ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(model=m,ciphertext=ct,seconds=cap,supplied=supplied,fixed_h=fixed_h));mon=child([PY,ROOT/'scripts/kb1185_cp.py',ip,op],cap+6,tag);
 if not op.exists():write(op,dict(status='UNKNOWN',seconds=mon['seconds'],witnesses=[],resource_reason=mon['reason']))
 o=read(op);return o,dict(output=pin(op),input=pin(ip),monitor=mon,status=o['status'],seconds=o['seconds'],horizon=max(map(len,ct)))
def main():
 clock('cp_controls_before');rows=[]
 for i in range(12):
  rng=random.Random(1185000000+i);m=recipe('TOPDECK',3,n=5+i%2,A=2);sig=list(range(m['n']));rng.shuffle(sig);h=[rng.randrange(3) for _ in range(2)];pt=[[rng.randrange(2) for _ in range(3+i%2)] for _ in range(2)];ct=scalar(m,pt,sig,h);expected,_,_=exhaustive(m,ct);o,c=run(m,ct,f'cp_reduced_{i}');assert (o['status']=='SAT')==bool(expected);rows.append(c)
 faults=[]
 for i in range(2):
  m=dict(name='reduced_fault',n=6,A=2,K=3,bank=[0,3],actions=[[(x+d)%6 for x in range(6)] for d in (1,2,4)]);ct=[[i,i]];assert not exhaustive(m,ct)[0];o,c=run(m,ct,f'cp_fault_{i}');assert o['status']=='UNSAT';faults.append(c)
 supplied=[]
 for row in read(R/'DEV_INPUT_SEAL1185.json')['rows']:
  a=read(ROOT/row['answer']['path']);o,c=run(a['model'],a['ciphertext'],f'cp_full_supplied_{row["seed"]}',supplied=a['naming'],fixed_h=a['h']);assert o['status']=='SAT' and o['witnesses'][0]['plaintext']==a['plaintext'];supplied.append(c)
 write(R/'CP_CONTROLS1185.json',dict(status='PASS',reduced=rows,faults=faults,supplied_full_size=supplied,supplied_characters=4108,engine=pin(ROOT/'scripts/kb1185_cp.py')));clock('cp_controls_complete')
if __name__=='__main__':main()
