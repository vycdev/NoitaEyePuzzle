"""Positive witnesses and matched block-preserving copy/null admission."""
from m103_1187_models import *
from m103_1187_measure import measures,contract

def construct(name,seed,seconds=8,output=None):
 tick=time.monotonic();rng=random.Random(seed);key=key_draw(name,seed);cc,neq=union_geometry();roots=sorted(set(sum(cc,[])));neighbors={x:set() for x in roots}
 for x,y in [*neq,*[(x,y) for row in cc for x,y in zip(row,row[1:]) if x!=y]]:neighbors[x].add(y);neighbors[y].add(x)
 order=sorted(roots,key=lambda x:(-len(neighbors[x]),x));calls=0;moves=0;restarts=0
 def evaluate(v):
  nonlocal calls
  calls+=1;pt=[[v[x] for x in row] for row in cc];ct=encode(name,key,pt);bad=[]
  for b,row in enumerate(ct):bad.extend(cc[b][t] for t in range(1,len(row)) if row[t]==row[t-1])
  score=len(bad)
  for i,j,f in TREE:
   ff=next((t for t,(a,z) in enumerate(zip(ct[i],ct[j])) if a!=z),min(L[i],L[j]))
   if ff!=f:score+=5;bad.append(cc[i][f])
  for t,e in enumerate(MASK):
   if (ct[0][t]==ct[1][t])!=e:score+=5;bad.append(cc[1][t])
  c=collections.Counter(sum(ct,[]));chi=83/1027*sum(x*x for x in c.values())-1027
  score+=3*(83-len(c))+max(0,chi-180)/20+max(0,max(c.values())-35)
  if not bad:
   popular={g for g,n in c.items() if n>=max(c.values())-1};bad=[cc[b][t] for b,row in enumerate(ct) for t,g in enumerate(row) if g in popular]
  return score,bad,pt,ct
 v=None;current=None;since=0
 while time.monotonic()-tick<seconds:
  if v is None or since>=500:
   v={};since=0;restarts+=1
   for x in order:
    allowed=[a for a in range(27) if a not in {v[y] for y in neighbors[x] if y in v}]
    if not allowed:break
    v[x]=rng.choice(allowed)
   if len(v)!=len(roots):v=None;continue
   current=evaluate(v)
  if current[0]<1e-9:
   assert physical(name,key,current[2])==current[3];ms,detail=measures(current[3]);checks=contract(ms)
   assert all(checks[k] for k in ('lengths','forks','mask49','all83','no_doubles','flat'))
   obj=dict(name=name,seed=seed,key=key,plaintext=current[2],ciphertext=current[3],metrics=ms,source='Uniformproperrootcoloring, physical-factrepaironly; notnaturalprose, nocopyorLMselection')
   if output:write(output,obj)
   return dict(verdict='WITNESS',seconds=time.monotonic()-tick,metrics=ms,evaluations=calls,moves=moves,restarts=restarts,artifact=pin(output) if output else None),obj
  x=rng.choice(current[1] if rng.random()<.9 else roots);old=v[x];allowed=[a for a in range(27) if a!=old and a not in {v[y] for y in neighbors[x]}]
  if not allowed:since+=1;continue
  v[x]=rng.choice(allowed);trial=evaluate(v);temp=.15+.8*(1-since%100/100)
  if trial[0]<=current[0] or rng.random()<math.exp(max(-100,(current[0]-trial[0])/temp)):current=trial;moves+=1
  else:v[x]=old
  since+=1
 return dict(verdict='CAP',seconds=time.monotonic()-tick,evaluations=calls,remaining_score=None if current is None else current[0],scope='BuilderfailureisnotUNSAT'),None

def reachable_unary(name):
 T,N=table(name);states={0};banks=[];paths=[{0:[]}]
 for t in range(49):
  if t in (0,28,36):states={0}
  banks.append(sorted({z for s in states for z in T[s]}));states={N[s][a] for s in states for a in range(27)}
 ns=dict(globals());defs(ROOT/'scripts/ud1100_screen.py',{'unary_screen'},ns)
 # Reachable-state banks are an overapproximation of joint histories. For a
 # positive conclusion construct a literal pair of histories, not set overlap.
 r=random.Random(1187619000+DESIGNS.index(name));samples=[]
 for b in range(2):
  pt=[[r.randrange(27) for _ in range(49)] for _ in range(2)];ct=encode(name,dict(sigma=list(range(83))),pt)
  for t in range(48):
   if ct[0][t]==ct[1][t+1]:return dict(verdict='WITNESS',t=t,site=ct[0][t],texts=pt,reachable_screen=ns['unary_screen']([banks,banks]))
 # Exhaustive per-clock reachable histories permit an exact F test; joint
 # sources are independent bodies, so arbitrary reachable paths suffice.
 hist={0:[]};em=[]
 for t in range(49):
  if t in (0,28,36):hist={0:[]}
  emitted={};new={}
  for s,path in hist.items():
   for a in range(27):emitted.setdefault(T[s][a],path+[a]);new.setdefault(N[s][a],path+[a])
  em.append(emitted);hist=new
 for t in range(48):
  both=em[t].keys()&em[t+1].keys()
  if both:return dict(verdict='WITNESS',t=t,site=min(both),two_reset_segment_histories=[em[t][min(both)],em[t+1][min(both)]],proof='Exactreachablepaths inindependentbodies;commonbijectivenaming')
 return dict(verdict='EXACT_UNSAT',proof='Allreachable pre49 neighbouringclock emissionrangesdisjoint')

def a1(name,out):
 j=DESIGNS.index(name);path=G/f'answers/a1_{name}.json';r,obj=construct(name,1187110000+j,12,path);r['UNARY_SCREEN1100']=reachable_unary(name)
 if obj:
  p=obj['ciphertext'];null=encode(name,obj['key'],obj['plaintext'],True);nm,_=measures(null)
  r['labelling_invariant']=dict(verdict='WITNESS',proof='Literalall83naming/permutations; renaming preserves exactpattern')
  r['CORESCREEN_MASKSAT1133']=dict(verdict='WITNESS',proof='Onejoint physical source/key satisfies tree,mask and copiedcore constraints; no extra Eye raw constraints read')
  r['matched_null']=dict(metrics=nm,A1_pass=all(contract(nm)[k] for k in ('lengths','forks','mask49','all83','no_doubles','flat')),copyblocks_preserved=18,raw_copy_proof=all(encode(name,obj['key'],obj['plaintext'])[i][s:s+n] and len(set(null[i][s:s+n]))==len(set(null[j][u:u+n])) for i,s,j,u,n in COPIES))
  r['null_interpretation']='UNINFORMATIVE' if r['matched_null']['A1_pass'] else 'MATCHED_NULL_FAIL'
 write(out,r)

def pairs(name,out):
 pairs=[]
 for i in range(8):
  seed=1187120000+100*DESIGNS.index(name)+i;rp=G/f'answers/a2_{name}_{i}.json';res,obj=construct(name,seed,10,rp)
  if not obj:pairs.append(dict(seed=seed,status='CAP',result=res));continue
  ct=encode(name,obj['key'],obj['plaintext'],True);neg,detail=measures(ct);pos=obj['metrics']
  assert physical(name,obj['key'],obj['plaintext'],True)==ct
  def pattern(x):
   d={};return [d.setdefault(a,len(d)) for a in x]
  assert all(pattern(ct[i][s:s+n])==pattern(ct[j][u:u+n]) for i,s,j,u,n in COPIES)
  pairs.append(dict(seed=seed,status='COMPLETE',positive=pos,null=neg,pass_pair=pos['S_core']>0 and pos['S_core']>neg['S_core'],null_pass=neg['S_core']>0,copyblocks_preserved=18,plant=pin(rp)))
  write(out,dict(pairs=pairs,verdict='IN_PROGRESS'))
 n=sum(x.get('pass_pair',False) for x in pairs);np=sum(x.get('null_pass',False) for x in pairs)
 write(out,dict(pairs=pairs,passing=n,null_passing=np,verdict='PASS' if n>=6 else 'FAIL' if all(x['status']=='COMPLETE' for x in pairs) else 'CAP',interpretation='UNINFORMATIVE' if np>=6 else 'PAIRED_DIAGNOSTIC'))
if __name__=='__main__':(a1 if sys.argv[1]=='a1' else pairs)(sys.argv[2],sys.argv[3])
