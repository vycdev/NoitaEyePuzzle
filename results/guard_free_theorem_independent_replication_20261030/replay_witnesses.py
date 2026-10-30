import json
from pathlib import Path
P=Path(__file__).parent
T=json.loads((P/'TAPES.json').read_text());W=json.loads((P/'EXTRA_CONTROLS.json').read_text())['early_boundary_witnesses'];done=0
for key,w in W.items():
 n=int(key.split('/')[0]);d=int(key.split('/')[-1]);t=T[key.rsplit('/',1)[0]]['tapes'];a=list(range(n));b=list(range(n));q=w['q'];h=w['h'];sig=None
 for i,c in enumerate(w['word']):
  if i==d-1:sig=[b[a.index(v)] for v in range(n)]
  def advance(deck,queue):
   site=2*((c+sum(v+1 for v in queue if v>=0))%(n//2));v=deck[site];k=queue[0] if queue else c;tab=t[k] if k>=0 else list(range(n));return [deck[(tab[j]+1)%n] for j in range(n)],queue[1:]+[c] if queue else [],v
  a,q,x=advance(a,q);b,h,y=advance(b,h)
  if i==w['tick']:
   assert (sig[x],y)==(w['too_early'],w['expected']) and sig[x]!=y;done+=1;break
assert done==len(W)
(P/'WITNESS_REPLAY.json').write_text(json.dumps({'early_boundary_witnesses_replayed':done,'status':'PASS'},sort_keys=True,indent=2)+'\n')
f=json.loads((P/'FIXTURES.json').read_text()); c=json.loads((P/'CONTROLS.json').read_text())['witnesses'];n=f['N'];r=f['rail'];bad=f['unsafe'];physical=[(bad[i]+1)%n for i in range(n)];correct=[(r[i]+1)%n for i in range(n)];reverse=[r[(i+1)%n] for i in range(n)];inverse=[(r[i]-1)%n for i in range(n)]
for k,table in (('reverse',reverse),('inverse',inverse)):
 w=c[k];assert correct[w['site']]==w['expected'] and table[w['site']]==w['mutant']
w=c['late_emit'];assert list(range(n))[w['site']]==w['expected'] and correct[w['site']]==w['mutant']
w=c['hidden_guard'];assert physical[w['next_site']]==w['physical']==w['old_site'] and (w['physical']+1)%n==w['guarded']
w=c['selected_only'];assert physical[w['selected_site']]==w['selected']!=w['old_site'] and physical[w['unselected_site']]==w['unselected']==w['old_site']
w=c['unsafe_cross'];assert physical[w['physical_double'][1]]==w['physical_double'][0]
# Blank trace follows physical locations, and the drop leaves the original deck untouched.
initial=list(range(n)); shifted=[initial[(i+1)%n] for i in range(n)]
assert c['blank_drop']['expected']==[initial[0],shifted[2]] and c['blank_drop']['mutant']==[initial[0],initial[2]]
(P/'WITNESS_REPLAY.json').write_text(json.dumps({'early_boundary_witnesses_replayed':done,'mutation_witnesses_replayed':len(c),'status':'PASS'},sort_keys=True,indent=2)+'\n')
