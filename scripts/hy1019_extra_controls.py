import sys;sys.dont_write_bytecode=True
from hy1019_develop import *
def main():
 clock('stage1_extra_controls_begin')
 from hy1019_certificate import certificate,passes,construct
 from hy1019_v3 import features,independent_features
 records=[]
 for A,i in[(27,0),(30,1)]:
  ans=read(PG/f'answers/control{i}.json');plant=dict(w=ans['keyword'],q=ans['q'],text=ans['text']);ct=PHYSICAL.encrypt('M61_A4',plant['w'],plant['q'],plant['text'],A);c=certificate(plant,plant,ct,A);assert passes(c);records.append(dict(A=A,exact=c['status']))
 # The leading-symbol proof needs the common opening/reset leader used by source law.
 for A in[27,30]:
  ans=read(PG/f'answers/gate_A{A}_p0.json');plant=dict(w=ans['keyword'],q=ans['q'],text=ans['text']);from hy1019_physical import physical_key
  rs,_,moves=physical_key('M61_A4',plant['w'],plant['q'],A);leader=(1-plant['w'][1])%A;plant['text']=[row[:]for row in plant['text']]
  for row in plant['text']:row[0]=leader
  beta=next(v for v in range(A)if v!=leader and moves[v][rs[v]]==moves[leader][rs[leader]])
  selected,proof=construct(plant,beta,A)
  ct=PHYSICAL.encrypt('M61_A4',plant['w'],plant['q'],plant['text'],A);c=certificate(selected,plant,ct,A);assert passes(c)and c['correct']==1018;records.append(dict(A=A,leading=c['status'],correct=c['correct']))
 text=(PG/'books/text11.txt').read_text();pt=[[ALPH[27].index(c)for c in text[1000+sum(L[:i]):1000+sum(L[:i])+n]]for i,n in enumerate(L)];a,b=features(pt),independent_features(pt)
 for k in a:assert a[k]==b[k]if isinstance(a[k],bool)else abs(a[k]-b[k])<1e-7
 write(R/'EXTRA_CONTROLS1019.json',dict(status='PASS',certificate=records,readability=a,independent_readability=b))
 candidate=read(R/'DEVELOPMENT1019.json')['selected'];sums=[];prices=[]
 for A in[27,30]:
  with Batch(A)as batch:
   for i in range(16):
    p=packet995(PG/f'inputs/price_A{A}_{i}.in');hs,ss,first=portfolio(batch,f'price_A{A}_{i}',p,candidate,2);assert not hs;sums+=ss;prices.append(dict(A=A,index=i,keys=0,status='EMPTY'if ss[-1]['status']=='EMPTY'else'UNRESOLVED_NO_TEXT',wall_seconds=sum(s['wall_seconds']for s in ss),native_seconds=sum(s['seconds']for s in ss)))
 seal('PRICE_OUTPUT_SEAL1019.json',sums);write(R/'PRICE1019.json',dict(calls=prices,status='PASS'if all(p['status']=='EMPTY'for p in prices)else'QUALIFIED',scope='32saved1013syntheticmenu stand-ins;2secondexploratory portfolio cap only; all futureuntestedentries retainfullCceiling, no negativeabsence or gatecredit transferred.'))
 # Refresh owned helper pins after the recorded read-only path fixes.
 hp=read(R/'HELPERS1019.json')
 for pin in hp['pins']:
  if'owned'in pin:pin['owned_sha256']=sha(pin['owned'])
 write(R/'HELPERS1019.json',hp);clock('stage1_extra_controls_complete')
if __name__=='__main__':main()
