"""Independently recompute model scores/ranks along already-exposed truth paths."""
from fl1024_common import *
from fl1024_controls import parse
from fl1024_models import pull,readers
import numpy as np

def analyze(p,ans,trace):
 N,A,B=p['N'],p['A'],p['B'];q=p['fixed'][:];iq=[-1]*N
 for y,v in enumerate(q):
  if v>=0:iq[v]=y
 deck=[list(range(N))for _ in range(B)];pos=[0]*B;text=[[]for _ in range(B)];rs=readers(A);rl={v:a for a,v in enumerate(rs)};ct=p['ct'];cr=p['crib'];actions=[pull('M61_A4',tuple(ans['w']),a,A)for a in range(A)]
 lm=np.fromfile(ROOT/'results/language_naming_1013_20261104/generated/models'/f'A{A}_order5.bin',dtype='<f4');offset={1:0}
 for n in range(2,6):offset[n]=offset[n-1]+A**(n-1)
 def lp(txt,a):
  tail=txt[-4:];context=0
  for x in tail:context=context*A+x
  return float(lm[offset[len(tail)+1]+context*A+a])
 def advance(b,a):
  text[b].append(a);pos[b]+=1;deck[b]=[deck[b][j]for j in actions[a]]
 rows=[]
 while True:
  change=True
  while change:
   change=False
   for b in range(B):
    while pos[b]<len(ct[b])and q[ct[b][pos[b]]]>=0:
     y=ct[b][pos[b]];a=rl[deck[b].index(q[y])];assert pos[b]>=len(cr[b])or cr[b][pos[b]]<0 or cr[b][pos[b]]==a
     advance(b,a);change=True
  if all(pos[b]==len(ct[b])for b in range(B)):break
  seen=set();best=None
  for b in range(B):
   if pos[b]==len(ct[b]):continue
   y=ct[b][pos[b]]
   if y in seen:continue
   seen.add(y);sites=set(range(N));bodies=[]
   for c in range(B):
    if pos[c]<len(ct[c])and ct[c][pos[c]]==y:
     bodies.append(c);sites&={deck[c][rs[a]]for a in range(A)if iq[deck[c][rs[a]]]<0 and(pos[c]>=len(cr[c])or cr[c][pos[c]]<0 or cr[c][pos[c]]==a)}
   assert sites
   key=(len(sites),-len(bodies))
   if best is None or key<best[0]:best=(key,y,sorted(sites),bodies)
  _,y,sites,bodies=best;scores=[]
  for origin in sites:
   qq=q[:];qq[y]=origin;score=0;bad=False;forced=[]
   for b in bodies:
    d=deck[b][:];t=pos[b];txt=text[b][:]
    while t<len(ct[b])and qq[ct[b][t]]>=0:
     site=d.index(qq[ct[b][t]])
     if site not in rl:bad=True;break
     a=rl[site]
     if t<len(cr[b])and cr[b][t]>=0 and cr[b][t]!=a:bad=True;break
     score+=lp(txt,a);txt.append(a);forced.append([b,t,a]);t+=1;d=[d[j]for j in actions[a]]
   scores.append(dict(origin=origin,score=-1e90 if bad else score,contradiction=bad,forced=forced))
  scores.sort(key=lambda r:(-r['score'],r['origin']));r=next(i for i,z in enumerate(scores)if z['origin']==ans['q'][y]);named=sum(v>=0 for v in q)
  expected=trace[len(rows)];assert expected['label']==y and expected['rank']==r+1 and expected['named']==named and expected['positions']==pos,(expected,y,r,pos)
  actual=scores[r];bestscore=scores[0]['score'];first=actual['forced'][0]if actual['forced']else None
  rows.append(dict(named=named,label=y,rank=r+1,choices=len(sites),truth_score=actual['score'],top_score=bestscore,truth_logp_gap=bestscore-actual['score'],truth_forced=actual['forced'],top_forced=scores[0]['forced'],frontiers=[[b,pos[b]]for b in bodies],free_form_frontier=any((b<2 and 24<=pos[b]<28)or(b==2 and 24<=pos[b]<30)for b in bodies),native_rank_reproduced=True))
  origin=ans['q'][y];assert q[y]<0 and iq[origin]<0;q[y]=origin;iq[origin]=y
 assert text==ans['text'];return rows

def main():
 from fl1024_pilot import hard_jobs,answer_for
 clock('independent_rank_replay_start');details=read(G/'ANATOMY_DETAILS1024.json');out=[]
 for job in hard_jobs():
  rec=next(r for r in details if r['book']==job['id']and r['variant']=='L');ans=answer_for(job);src=G/'inputs'/f'AN_{job["id"]}_ROOT.in'if'job'in job else job['input'];rr=analyze(parse(src),ans,rec['trace']);out.append(dict(book=job['id'],A=job['A'],rows=rr))
 write(G/'RANK_REPLAY_DETAILS1024.json',out);compact=[]
 for r in out:
  rr=r['rows'];compact.append(dict(book=r['book'],A=r['A'],bindings=len(rr),native_ranks_reproduced=len(rr),nonfirst=sum(z['rank']>1 for z in rr),free_form_nonfirst=sum(z['rank']>1 and z['free_form_frontier']for z in rr),nonfirst_after_form=sum(z['rank']>1 and not z['free_form_frontier']for z in rr),worst=sorted(rr,key=lambda z:(-z['rank'],-z['truth_logp_gap']))[:8],depth57_60=[z for z in rr if 57<=z['named']<=60]))
 write(R/'RANK_REPLAY1024.json',dict(passed=True,rows=compact,details_sha256=sha(G/'RANK_REPLAY_DETAILS1024.json'),diagnostic_only=True));clock('independent_rank_replay_done',bindings=sum(len(z['rows'])for z in out))
if __name__=='__main__':main()
