from rp1048_controls import *
from rp1048_markov_repair import grouped_slow
clock('stage1_full_domain_start')
calls=[]
for a in [27,30]:
 for model in ['CL','A4']:
  clock('stage1_predict_'+model+'_A'+str(a));out=G/f'tables/{model}_A{a}.logs'
  began=time.monotonic()
  with (G/f'outputs/predict_{model}_A{a}.log').open('w')as fo:
   subprocess.run([str(G/'predict'),str(a),model,str(G/f'tables/{model}_A{a}.dest'),str(G/f'model_A{a}.txt'),str(out),'0'],stderr=fo,check=True,timeout=2400)
  n=a**(4 if model=='CL'else 2);table=np.memmap(out,dtype='float64',mode='r',shape=(n,65));f=read(R/'LETTER_MODELS1048.json')[str(a)]['probabilities'];diff=[]
  for ident in random.Random(1048110000+a+(model=='A4')).sample(range(n),20):
   ref=grouped_slow(a,keyword(ident,a,model),model,read(R/'LETTER_MODELS1048.json')[str(a)]);d=float(np.max(np.abs(ref-table[ident])));assert d<1e-10,(a,model,ident,d);diff.append(dict(id=ident,max_log_probability_error=d))
  calls.append(dict(A=a,model=model,roots=n,seconds=time.monotonic()-began,table=pin(out),slow_checks=diff));write(R/'PREDICTIONS1048.json',calls)
control=read(R/'CONTROLS1048.json');control.update(status='PASS',full_domain_slow_checks=calls);write(R/'CONTROLS1048.json',control)
clock('stage1_complete')
