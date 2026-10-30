import itertools as it,json,random,time,math
from pathlib import Path
import study
P=Path(__file__).parent; F=json.loads((P/'FIXTURES.json').read_text()); n=5; X=F['bank'];I=F['identity'];shift=F['shift'];rail=F['rail'];bridge=F['bridge'];bad=F['unsafe']; witness={}
assert study.robust(n,rail) and study.physical(n,rail) and study.robust(n,bridge) and study.physical(n,bridge)
assert not study.robust(n,bad) and not study.physical(n,bad)
assert not all((i+1)%n not in range(n) for i in range(n))
assert study.robust(n,I)
for a,b in zip(F['phased_banks'],F['phased_banks'][1:]):assert all((r-1)%n not in b for r in a)
assert any((i+1)%n in set([0,2,4]) for i in [0,2,4])
def deck(t,mode):
 if mode=='correct': return [((t[i]+1)%n) for i in range(n)]
 if mode=='reverse': return [t[(i+1)%n] for i in range(n)]
 if mode=='inverse': return [(t[i]-1)%n for i in range(n)]
for mode in ('reverse','inverse'):
 new=deck(rail,mode);correct=deck(rail,'correct');i=next(i for i in range(n) if new[i]!=correct[i]);witness[mode]={'site':i,'expected':correct[i],'mutant':new[i]}
_,_,out=study.replay(5,1,[rail,bridge],(-1,),[0,0]); assert out==F['blank_trace']['outputs']
d=[0,1,2,3,4]; q=(-1,);mut=[]
for a in (0,0):
 site=2*((a+sum(x+1 for x in q if x!=-1))%2);mut.append(d[site]);b=q[0];q=(a,)
 if b!=-1:d=[d[(rail[i]+1)%5] for i in range(5)]
assert mut==F['blank_trace']['drop_blank_outputs'];witness['blank_drop']={'expected':out,'mutant':mut}
# Emission-after-update runs the same update but samples the resulting deck.
site=0;before=I[site];after=deck(rail,'correct')[site];assert before!=after;witness['late_emit']={'expected':before,'mutant':after,'site':site}
# A hidden last-output guard masks the actual double in the unsafe physical table.
D=deck(bad,'correct');old,new=next((a,b) for a in X for b in X if a==D[b]);assert old==D[new]
def emit_with_optional_guard(deck,site,last,enabled):
 value=deck[site]
 if enabled and value==last:value=(value+1)%len(deck)
 return value
physical=emit_with_optional_guard(D,new,old,False);guard=emit_with_optional_guard(D,new,old,True)
assert physical==old and guard!=physical
witness['hidden_guard']={'old_site':old,'next_site':new,'physical':physical,'guarded':guard}
# The chosen site can pass while another available next site contains the old card.
selected=next(s for s in X if D[s]!=old);assert D[selected]!=old and D[new]==old
witness['selected_only']={'old_site':old,'selected_site':selected,'selected':D[selected],'unselected_site':new,'unselected':D[new]}
witness['unsafe_cross']={'tape':bad,'physical_double':[old,new]}
for d in (0,2,3):
 for q in it.product((-1,0,1),repeat=d):
  for h in it.product((-1,0,1),repeat=d):
   for word in it.product((0,1),repeat=d+1):
    a=list(range(n));b=list(range(n));qa=q;qb=h
    for i,c in enumerate(word):
     if i==d:
      sigma=[b[a.index(v)] for v in range(n)]
      assert all(sigma[a[j]]==b[j] for j in X)
     a,qa,va=study.step(a,qa,c,[rail,bridge]);b,qb,vb=study.step(b,qb,c,[rail,bridge])
     if i==d:assert sigma[va]==vb
# The d=2 boundary is exact, and treating d-1 as settled gives a concrete queue discrepancy.
q,h=map(tuple,F['boundary_d2']['queues']); q=q[1:]+(0,);h=h[1:]+(0,)
assert [list(q),list(h)]==F['boundary_d2']['queues_after_one'] and q!=h
q=q[1:]+(0,);h=h[1:]+(0,);assert [list(q),list(h)]==F['boundary_d2']['queues_after_two'] and q==h
# Writer is exercised through JSON roundtrip and sorted Markdown row rendering.
def render(x):return '\n'.join(f'| {k} | {json.dumps(x[k],sort_keys=True)} |' for k in sorted(x))+'\n'
forms={'counts':{'z':2,'a':1},'certificate':{'safe':True,'bank':[0,2]},'witness':witness,'empty':{},'failure':{'status':'FAIL','reason':'fixture'}}
for k,v in forms.items():
 pairs=list(v.items());random.Random(618).shuffle(pairs); shuffled=dict(pairs)
 assert render(v)==render(json.loads(json.dumps(shuffled,sort_keys=True)))
assert study.census(5)['total']==15
# Actual N7 pilot: all contexts and words through both deck and inverse-location machines.
tapes=json.loads((P/'TAPES.json').read_text());pilot={};start=time.monotonic()
for family in ('SND','WEAVE','BRIDGE','LIFT'):
 t=tapes['7/'+family]['tapes'];cases=0
 for d in (0,2,3):
  for q in it.product((-1,0,1),repeat=d):
   for word in it.product((0,1),repeat=d+3):
    deck0=list(range(7));loc=list(range(7));queue=q;prev=None
    for a in word:
     site=2*((a+sum(v+1 for v in queue if v>=0))%3); v=loc.index(site)
     assert prev!=v;prev=v
     b=queue[0] if queue else a; tt=t[b] if b>=0 else list(range(7)); inv=[0]*7
     for i in range(7):inv[(tt[i]+1)%7]=i
     loc=[inv[p] for p in loc]
     deck0,queue,v2=study.step(deck0,queue,a,t);assert v==v2 and all(deck0[loc[j]]==j for j in range(7))
    cases+=1
 pilot[family]=cases
elapsed=time.monotonic()-start
result={'witnesses':witness,'pilot_cases':pilot,'pilot_seconds':elapsed,'forecast_seconds':2*(85.5+85.5+elapsed)+1200,'forecast_limit_seconds':5400,'writer_fixtures':list(forms),'status':'PASS'}
assert result['forecast_seconds']<5400
(P/'CONTROLS.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result,sort_keys=True))
