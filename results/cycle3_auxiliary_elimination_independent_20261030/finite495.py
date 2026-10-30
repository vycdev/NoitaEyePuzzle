import itertools,json,time,hashlib
from collections import defaultdict
from pathlib import Path
from science473 import actions
from model495 import Encoding
R=Path(__file__).resolve().parent; G=R/'generated'
def gather(packet,key):
 n=packet['n']; deck,ts=key; out=[]
 for word in packet['words']:
  d=list(deck); body=[]
  for a in word:
   body.append(d[packet['reads'][a]]); d=[d[(ts[a][i]+1)%n] for i in range(n)]
  out.append(body)
 return out
def run(n,words,all_packets=True,selected=None):
 reads=[0,2]; acts=[actions(n,r,reads) for r in reads]; base={'n':n,'reads':reads,'words':words,'shuffle':list(range(1,n))+[0]}; fibres=defaultdict(set)
 for deck in itertools.permutations(range(n)):
  for ts in itertools.product(*acts):
   k=(deck,ts); o=gather(base,k); fibres[tuple(itertools.chain.from_iterable(o))].add(k)
 flats=itertools.product(range(n),repeat=sum(map(len,words))) if all_packets else [selected]
 records=[]
 for flat in flats:
  flat=tuple(flat); p=dict(base); j=0;p['cipher']=[]
  for w in words: p['cipher'].append(list(flat[j:j+len(w)])); j+=len(w)
  expected=fibres[flat]; b=Encoding(p);v=Encoding(p,True); bk=b.enumerate();vk=v.enumerate()
  assert len(set(bk))==len(bk) and len(set(vk))==len(vk) and set(bk)==set(vk)==expected
  assert b.top-v.top==(n-1)*b.rows
  assert len(b.cnf)-len(v.cnf)==(3*n-3)*b.rows-(n-1)*b.observations
  records.append({'packet':p['cipher'],'keys':len(expected),'vars':[b.top,v.top],'clauses':[len(b.cnf),len(v.cnf)],'rows':b.rows})
 return {'n':n,'words':words,'packets':len(records),'nonempty':sum(x['keys']>0 for x in records),'total_keys':sum(x['keys'] for x in records),'records':records}
if __name__=='__main__':
 start=time.monotonic(); data=[run(4,[[0,1],[1,0]]),run(4,[[0],[0]],False,(0,0))]; (G/'finite.json').write_text(json.dumps(data,sort_keys=True,indent=2)+'\n'); print(json.dumps([{'n':d['n'],'packets':d['packets'],'total_keys':d['total_keys'],'nonempty':d['nonempty']} for d in data]),'seconds',time.monotonic()-start)
