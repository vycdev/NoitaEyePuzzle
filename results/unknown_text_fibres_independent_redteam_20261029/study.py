#!/usr/bin/env python3
import json,time,datetime,hashlib,sys,itertools,signal
from pathlib import Path
from oracle import *
R=Path(__file__).resolve().parent; G=R/'generated'
def dump(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stamp(s):
 now=datetime.datetime.now(datetime.timezone.utc).isoformat(); print(now,s,flush=True)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':s,'utc':now})+'\n')
def sortedsets(s):return [list(x) for x in sorted(s)]
def packet(n,l,seed,mode):
 d,a,w=fixture(n,l,seed); c,g=forward(n,d,a,w,mode);assert scatter(n,d,a,w,mode)==c;return {'n':n,'l':l,'seed':seed,'mode':mode,'cipher':c,'words':w,'deck':d,'actions':a,'guard':g}
def phys(p):
 t=time.monotonic();o,raw,total=physical(p['n'],p['cipher'],p['mode'],p['words']);return {'sets':{k:sortedsets(v) for k,v in o.items()},'raw':raw,'total':total,'seconds':time.monotonic()-t}
def semantic(p,lev,s):
 n=p['n'];obs=sorted(set(sum(p['cipher'],[])));m=len(obs);ip=s[:m];aa=(tuple(s[m:m+n]),tuple(s[m+n:m+2*n]));w=[list(s[m+2*n+i*p['l']:m+2*n+(i+1)*p['l']]) for i in range(3)]
 if len(s)!=m+2*n+3*p['l'] or len(set(ip))!=m or any(x not in range(n) for x in ip) or any(aa[a] not in actions(n,a) for a in (0,1)) or not admitted(w,lev,p['words']):return False
 deck=[None]*n
 for c,x in zip(obs,ip):deck[x]=c
 unseen=iter(x for x in range(n) if x not in obs)
 deck=[next(unseen) if x is None else x for x in deck]
 return scatter(n,deck,aa,w,p['mode'])==p['cipher']
def stages():
 stamp('begin validation')
 # All N4 physical keys and all four-letter source words, both readers, reset and inverse.
 ct=0;lf=None
 for d in itertools.permutations(range(4)):
  for a in actions(4,0):
   for b in actions(4,1):
    for word in itertools.product(range(2),repeat=4):
     for mode in ('K0','LF4'):
      words=[list(word),list(word),[]];c,g=forward(4,d,(a,b),words,mode);inv=inverse(4,d,(a,b),c,mode)
      assert inv is not None and inv[0]==words and scatter(4,d,(a,b),words,mode)==c
      assert mode!='K0' or g==0
      if mode=='LF4' and g and lf is None:lf={'deck':d,'actions':(a,b),'words':words,'cipher':c,'guard':g,'inverse':inv[0]}
      ct+=1
 assert lf
 # Disk roundtrip, semantic rejection, contradictory prefix/equality, cap and real timeout.
 p=packet(4,4,331000000,'LF4');o=phys(p);dump(G/'rehearsal_packet.json',p);dump(G/'rehearsal_physical.json',o)
 p=json.loads((G/'rehearsal_packet.json').read_text());o=json.loads((G/'rehearsal_physical.json').read_text())
 for lev in ('C0','C1','C2'):
  actual,status,_=sat(4,p['cipher'],p['mode'],lev,p['words']); expect={tuple(s) for s in o['sets'][lev]};assert status=='EXHAUSTED' and actual==expect and all(semantic(p,lev,s) for s in actual)
 s=o['sets']['C2'][0][:];s[-1]=1-s[-1];assert not semantic(p,'C2',s)
 fault={'class':s};dump(G/'rehashed_fault.json',fault);fault['sha256']=sha(G/'rehashed_fault.json');assert not semantic(p,'C2',fault['class'])
 _,cap,_=sat(4,p['cipher'],p['mode'],'C0',p['words'],cap=1);_,timeout,_=sat(4,p['cipher'],p['mode'],'C0',p['words'],seconds=0.000001);assert cap=='CAP' and timeout=='TIMEOUT'
 # Contradict a planted equality and independently contradict its four-symbol prefix.
 planted=keyclass(tuple(p['deck']),tuple(tuple(x) for x in p['actions']),p['words'],sorted(set(sum(p['cipher'],[]))))
 changed=[row[:] for row in p['words']];changed[0][0]^=1
 assert not admitted(p['words'],'C2',changed) and planted not in {tuple(x) for x in o['sets']['C2'] if semantic({**p,'words':changed},'C2',x)}
 # Renaming unobserved cards leaves the class and count invariant.
 obs=set(sum(p['cipher'],[]));unused=sorted(set(range(4))-obs)
 absence=None
 for seed in range(331000001,331000200):
  q=packet(4,2,seed,'K0');u=sorted(set(range(4))-set(sum(q['cipher'],[])))
  if len(u)>=2:
   d=list(q['deck']);d=[u[1] if x==u[0] else u[0] if x==u[1] else x for x in d];assert keyclass(d,q['actions'],q['words'],sorted(set(sum(q['cipher'],[]))))==keyclass(q['deck'],q['actions'],q['words'],sorted(set(sum(q['cipher'],[]))));absence={'seed':seed,'unused':u};break
 assert absence
 rebuilt=phys(p);assert {k:rebuilt[k] for k in ('sets','raw','total')}=={k:o[k] for k in ('sets','raw','total')}
 dump(R/'VALIDATION.json',{'n4_word_reader_checks':ct,'active_lf4':lf,'roundtrip_three_exact_sets':True,'rehashed_fault_rejected':True,'cap':cap,'timeout':timeout,'absent_card':absence,'physical_regeneration':True})
 stamp('validation checkpoint')
 # Disjoint pilot both readers, full physical/SAT route
 pilot=[]
 for mode in ('K0','LF4'):
  p=packet(6,8,331000200,mode);ph=phys(p);sv,st,sec=sat(6,p['cipher'],mode,'C1',p['words']);assert st=='EXHAUSTED' and sv=={tuple(x) for x in ph['sets']['C1']} and all(semantic(p,'C1',s) for s in sv)
  pilot.append({'mode':mode,'physical_seconds':ph['seconds'],'sat_seconds':sec,'classes':len(sv),'raw':ph['raw']['C1']})
 dump(R/'PILOT.json',pilot);stamp('pilot checkpoint')
 print('PILOT',pilot,flush=True)
if __name__=='__main__': stages()
