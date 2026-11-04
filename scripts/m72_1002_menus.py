"""Complete canonical menus, including the mandatory-block holdout branch."""
from m72_1002_common import *
from m72_1002_counts import d1
from m72_1002_tree import prefix

def fill(pools,cap,seen,reserved=()):
 out=[];reserved=set(reserved)
 while len(out)<cap and any(es for _,es in pools):
  for meta,es in pools:
   if not es:continue
   e=es.pop(0);sig=tuple(e['prefixes'])
   if sig not in seen and sig not in reserved:out.append(e);seen.add(sig)
   if len(out)==cap:break
 return out

def main():
 clock('stage2_menu_finish_before');counts=read(R/'COUNTS1002.json');assert counts['finished']and len(counts['cells'])==90
 arms=[];cells=[(x,read(G/f'cell_{x["cell"]}.json'))for x in counts['cells']]
 for A in [27,30]:
  real=[];reserved=[];seen=set()
  if A==27:
   for e in read(G/'reproduced1000_menu.json')['real']:
    e.update(id='HIST1000:'+e['id'],source='KAL_EN',representation='R0',A=A,kind='real');real.append(e);seen.add(tuple(e['prefixes']))
  pools=[(m,es[:])for m,es in cells if m['A']==A and m['role']=='real'and m['representation']!='R0']
  for meta,es in pools:
   if len(es)>=2:reserved=es[:2];del es[:2];break
  if A==27 and not reserved:
   es,_,_=prefix(read(G/'windows_KAL_EN_R0_27.json'),1002)
   assert [e['prefixes']for e in es[:1000]]==[e['prefixes']for e in real]
   for e in es[1000:]:e.update(id='POWER_HOLDOUT:'+e['id'],source='KAL_EN',representation='R0',A=A,kind='real');reserved.append(e)
  real+=fill(pools,2000-len(real),seen,[tuple(e['prefixes'])for e in reserved])
  d=d1(real,A);seen.update(tuple(e['prefixes'])for e in d)
  dp=[(m,es[:])for m,es in cells if m['A']==A and m['role']=='decoy_D2'and m['representation']!='R0']
  natural=fill(dp,math.ceil(len(real)/10),seen);m=dict(real=real,D1=d,D2=natural);write(G/f'menu_A{A}.json',m);write(G/f'power_reserved_A{A}.json',reserved)
  assert not real or len(reserved)==2
  arms.append(dict(A=A,model='M61_A4',shape=SHAPES['A4'],real=len(real),D1=len(d),D2=len(natural),required_decoys=math.ceil(len(real)/10),menu_sha256=sha(G/f'menu_A{A}.json'),reserved_sha256=sha(G/f'power_reserved_A{A}.json'),order='A27 historical block first, then proposal/R1,R2 round robin; canonical tier and positions inside cell',historical_1000_included=A==27,composition=dict(collections.Counter(e['source']+':'+e['representation']for e in real)),admission='POWER_READY'if real else'NO_ENTRIES'))
 write(R/'MENU1002.json',dict(arms=arms,rules_sha256=sha(R/'RULES1002.md'),counts_sha256=sha(R/'COUNTS1002.json'),amendment='Post-census pre-power historical-block holdout branch; no count/search/acceptance change',frozen_before_power=True))
 clock('stage2_counts_checkpoint',cells=90,arms=arms)
if __name__=='__main__':main()
