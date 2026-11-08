"""Complete tiny keysets, independently proved faults, mutant and full key."""
from fd1194_calls import *
from fd1194_sources import source_packet

def main():
 clock('exact_decoder_controls_start');rows=[]
 for i in range(12):
  m=config(3+(i%2),2+(i%3==0),1+i%2,2 if i%3==1 else 0,n=5,A=2)
  key=draw(m,1194100080+i);rng=random.Random(1194610000+i);pt=[[rng.randrange(2)for _ in range(3+i%3)]for _ in range(2)];ct=independent(m,key,pt)
  crib=[[a if (t+b+i)%3==0 else -1 for t,a in enumerate(r)]for b,r in enumerate(pt)]if i%2 else None
  brute=exhaustive(m,ct,crib);o=call(dict(model=m,ct=ct,crib=crib,enumerate=True),30,f'control_keyset{i}')
  assert o.get('enumeration_complete')and set(o['keysets'])==brute,(i,len(brute),len(o.get('keysets',[])),o)
  rows.append(dict(case=i,legal_keys=len(brute),status='PASS',receipt=o['receipt']))
 write(R/'REDUCED_CONTROLS1194.json',dict(status='PASS',cases=12,rows=rows,scope='Complete legal encoded-key sets, not just selected witnesses.'))
 faults=[];m=config(3,2,2,2,n=5,A=2)
 for i,(ct,cr)in enumerate([([[0],[0]],[[0],[1]]),([[0],[1]],[[0],[0]])]):
  assert not exhaustive(m,ct,cr)
  o=call(dict(model=m,ct=ct,crib=cr),30,f'fault{i}');assert o['status']=='UNSAT'
  faults.append(dict(fault=i,status='PASS',independent_exhaustive_empty=True,proof='Shared reset naming and injective readers emit different glyphs for different letters, identical glyph for the same letter.',receipt=o['receipt']))
 o=call(dict(model=m,ct=[[0],[0]],crib=[[0],[1]],mutant=True),30,'mutant_no_injective_naming');assert o['status']=='SAT'
 rejected=False
 try:independent(m,o['witnesses'][0]['key'],o['witnesses'][0]['plaintext'])
 except AssertionError:rejected=True
 assert rejected;write(R/'FAULT_MUTANT1194.json',dict(faults=faults,mutant_status='CAUGHT',mutant_receipt=o['receipt']))
 full=[];names=read(R/'SELECTION1194.json')['selected'];catalog={m['name']:m for m in designs()}
 for i,name in enumerate(names):
  m=catalog[name];pt,prov=source_packet('EN'if i==0 else'FI',1194100090+i);key=draw(m,1194100095+i);ct=independent(m,key,pt)
  o=call(dict(model=m,ct=ct,key=key),60,f'supplied_full_{name}');assert o['status']=='SAT';w=o['witnesses'][0];assert w['plaintext']==pt
  full.append(dict(name=name,correct=1027,receipt=o['receipt']))
 write(R/'FULL_CONTROLS1194.json',dict(status='PASS',rows=full));clock('exact_decoder_controls_complete')
if __name__=='__main__':main()
