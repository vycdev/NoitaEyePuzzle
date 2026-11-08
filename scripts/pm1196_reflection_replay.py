"""Posthoc synthetic e=1 symmetry verification; no solver or Eye access."""
from pm1196_model import *
def main():
 clock('synthetic_reflection_replay_before');rows=[]
 for tag,answer,output,expected in [('EN','exposed_r3_0','retry_R_r3_0',1027),('FI','tail_2_1','tail_2_1',1026)]:
  a=read(G/f'answers/{answer}.json');o=read(G/f'outputs/{output}.json');k=result_key(o);assert k['power']==1
  reflected=dict(k,multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=list(reversed(k['tau'])))
  pt=[[26-v for v in body]for body in o['plaintext']]
  assert legal(a['config'],reflected,o['sigma'])
  assert replay(a['config'],reflected,o['sigma'],pt)==a['ciphertext']
  n=sum(v==w for v,w in zip(sum(pt,[]),sum(a['plaintext'],[])));assert n==expected
  ip=G/f'analysis/reflection_{tag}_input.json';op=G/f'analysis/reflection_{tag}_output.json'
  write(ip,dict(config=a['config'],ct=a['ciphertext'],source=pin(G/f'outputs/{output}.json')))
  write(op,dict(status='SAT',key={name:value for name,value in reflected.items()if name!='tau'},tau=reflected['tau'],sigma=o['sigma'],plaintext=pt,construction='Algebraic e=1 reflection of a returned synthetic key; no search.'))
  rows.append(dict(language=tag,input=pin(ip),output=pin(op),source_output=pin(G/f'outputs/{output}.json'),cells=1027,correct_after_reflection=n,exact_nine_body_reencryption=True,gate_credit=False))
 write(R/'REFLECTION_REPLAY1196.json',dict(status='PASS',derived_keys=2,cells=2054,rows=rows,scope='Posthoc synthetic symmetry check only; no gate grade, decoder, frozen protocol or Eye result is changed.'))
 clock('synthetic_reflection_replay_complete')
if __name__=='__main__':main()
