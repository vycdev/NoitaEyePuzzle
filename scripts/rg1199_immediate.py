"""Prompt post-search assessment if Eye finishes before its paired null.

No fitting or new decoder call: the same frozen S1199 and physical checker.
"""
from rg1199_run import *
def main():
 seal=read(R/'SEAL_eye_Eye.json');assert seal['monitor']['reaped']and seal['monitor']['reason']=='EXIT'
 op=ROOT/seal['output']['path'];assert pin(op)==seal['output'];o=read(op);assert o['status']=='SAT'
 spec=read(ROOT/seal['input']['path']);q,s=select(o,spec['config'],spec['ct'])
 from rg1199_readability import score
 sf=score(q['plaintext']);members=[('identity',o)]+([('reflection',reflect(o))]if o['key']['power']==1 else[])
 texts={}
 for name,z in members:
  assert replay(spec['config'],result_key(z),z['sigma'],z['plaintext'])==spec['ct']
  texts[name]={n:''.join(ABC[v]for v in rr)for n,rr in zip(NAMES,z['plaintext'])}
 write(R/'IMMEDIATE_EYE_ASSESSMENT1199.json',dict(status='SAT',output=pin(op),selection=s,score=sf,readable=sf['accepted_v3'],texts=texts,no_new_fit=True))
if __name__=='__main__':main()
