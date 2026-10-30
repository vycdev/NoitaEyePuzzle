import itertools as it,json
from pathlib import Path
import study
P=Path(__file__).parent;T=json.loads((P/'TAPES.json').read_text());out={'forks':0,'fork_ticks':0,'label_controls':0,'early_boundary_witnesses':{},'cancellation':{},'all_site':{}}
for key,v in T.items():
 n=int(key.split('/')[0]);t=v['tapes'];m=n//2
 for d in (0,2,3):
  for q in it.product((-1,0,1),repeat=d):
   for fork in ((0,1),(1,0)):
    a,qa,_=study.step(list(range(n)),q,fork[0],t);b,qb,_=study.step(list(range(n)),q,fork[1],t)
    for word in it.product((0,1),repeat=d):
     aa=a[:];bb=b[:];u=qa;w=qb
     for c in word:
      aa,u,x=study.step(aa,u,c,t);bb,w,y=study.step(bb,w,c,t);assert x!=y;out['fork_ticks']+=1
     out['forks']+=1
  for word in ((0,1,0,1),(1,1,0,0)):
   sigma=list(reversed(range(n))); a=list(range(n));b=sigma[:];qa=(-1,)*d;qb=qa
   for c in word:
    a,qa,x=study.step(a,qa,c,t);b,qb,y=study.step(b,qb,c,t);assert sigma[x]==y and all(sigma[a[j]]==b[j] for j in range(n));out['label_controls']+=1
 # For each d find a machine-level disagreement with the claimed too-early fixed map.
 for d in (2,3):
  found=None
  for q in it.product((-1,0,1),repeat=d):
   for h in it.product((-1,0,1),repeat=d):
    for word in it.product((0,1),repeat=d+3):
     a=list(range(n));b=list(range(n));qa=q;qb=h;sig=None
     for i,c in enumerate(word):
      if i==d-1:sig=[b[a.index(z)] for z in range(n)]
      aa,qa,x=study.step(a,qa,c,t);bb,qb,y=study.step(b,qb,c,t)
      if i>=d-1 and sig[x]!=y:found={'q':q,'h':h,'word':word,'tick':i,'expected':y,'too_early':sig[x]};break
      a,b=aa,bb
     if found:break
    if found:break
   if found:break
  assert found;out['early_boundary_witnesses'][key+'/'+str(d)]=found
# Same sum after two unequal letters, despite distinct FIFO queues.
q=(0,1);h=(1,0); n=7;a=0
site=lambda q:2*((a+sum(x+1 for x in q))%(n//2))
assert q!=h and site(q)==site(h);out['cancellation']={'queues':[q,h],'selected_site':site(q)}
# Actual full-site physical table necessarily has a repeated card.
t=T['7/SND']['tapes'][0];deck=[(t[i]+1)%7 for i in range(7)];r=0;j=deck.index(r);assert deck[j]==r;out['all_site']={'old_site':r,'next_site':j,'card':r}
(P/'EXTRA_CONTROLS.json').write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print('forks',out['forks'],'ticks',out['fork_ticks'],'relabel',out['label_controls'],'early witnesses',len(out['early_boundary_witnesses']))
