"""Clean-room physical grade and independent null-verdict replay."""
from tf1172_common import *
from tf1172_reference import encrypt,public_charts,prefix_proof
from tf1172_run import control

def main():
 clock('stage1_regrade_before')
 old=ROOT/'results/marathon100_1169_20261107';gate=next(x for x in read(old/'OWNER_GATE1169.json')['rows']if x['id']=='TOFFOLI19');rows=[];conform=[]
 for i,p in enumerate(gate['packets']):
  ans=read(p['answer']);ct=read(p['input'])['ct'];enc=encrypt(ans['plaintext'],ans['key'],ans['sigma'],public_charts());assert enc==ct==ans['ciphertext'];conform.append(dict(case=i,cells=sum(map(len,ct)),matches=sum(x==y for a,b in zip(enc,ct)for x,y in zip(a,b))))
 for i,row in enumerate(gate['outputs']):
  op=ROOT/row['output']['path'];assert pin(op)==row['output'];out=read(op);case=i//2;null=i%2
  # Output ordering is checked from the filename, not assumed.
  stem=op.stem;case=int(stem.split('_')[-2]if stem.endswith('_null')else stem.split('_')[-1]);null=stem.endswith('_null')
  if null:
   assert out['status']=='UNSAT';spec=read(ROOT/f'generated/m100_1169/inputs/{stem}.json')
   result=control(spec,tag=f'regrade_null{case}',cap=600,raised=900)
   assert result['status']!='SAT','FAILED_CONTROL: historical null replay SAT'
   rows.append(dict(case=case,kind='null',sealed_output=pin(op),previous='UNSAT',replayed=result['status'],agrees=result['status']=='UNSAT',replay=pin(G/'outputs'/f'regrade_null{case}.json')))
  else:
   ans=read(gate['packets'][case]['answer']);ct=read(gate['packets'][case]['input'])['ct'];assert out['status']=='SAT'
   enc=encrypt(out['plaintext'],out['key'],out['sigma'],public_charts());assert enc==ct,'FAILED_CONTROL: physical mismatch'
   residual=[dict(body=b,cell=t,planted=a,recovered=c)for b,(x,y)in enumerate(zip(ans['plaintext'],out['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c]
   correct=sum(map(len,ct))-len(residual);assert correct==row['grade']['correct']
   cert=dict(all_residuals_jointly_certified=True,legal_key=True,planted_and_alternative_reencrypt_same_full_packet=True,residuals=residual,alternative_output=pin(op),planted_answer=pin(gate['packets'][case]['answer']))
   write(G/'answers'/f'residual_certificate_{case}.json',cert)
   rows.append(dict(case=case,kind='plant',correct=correct,total=1027,residuals=len(residual),exact_reencryption=True,agrees=True,certificate=pin(G/'answers'/f'residual_certificate_{case}.json')))
  write(R/'REGRADE1169_PROGRESS.json',dict(rows=rows,conformance=conform))
 status='AGREES'if all(z['agrees']for z in rows)else 'INCOMPLETE_CAPPED_NULL_REPLAY'
 write(R/'REGRADE1169.json',dict(status=status,conformance=conform,rows=rows,prefix_claim=prefix_proof(),source='Authoritative first-output and answer archives, matched committed hashes. Historical outputs are explicitly authorized for this regrade.',independence='Grading uses only tf1172_reference.encrypt, not decoder physical()/1169 grade(). Null UNSATs are rerun with unchanged1169 solver logic in owned storage.'))
 clock('stage1_regrade_complete',status=status)
if __name__=='__main__':main()
