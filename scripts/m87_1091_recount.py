"""Independent scalar replay and a second matching counter; no puzzle engine import."""
from m87_1091_common import *
from functools import lru_cache

def physical(m,ct):
 n=m['n'];A=m['A'];bank=m['bank'];out=[]
 if n==83:
  gaps=[4 if a in m['gap4_indices'] else 3 for a in range(A)]
  assert bank==[sum(gaps[:a]) for a in range(A)] and sum(gaps)==n
 for b,row in enumerate(ct):
  fixedclock=m['switch']+(m['switch']//m['period'] if m['period'] else 0)
  frozen={(a+fixedclock)%n for a in bank};route=sorted(set(range(n))-frozen,key=lambda x:((x*x+(b+1)*x)%n,x));perm=list(range(n))
  if b:
   for j,x in enumerate(route):perm[x]=route[(j+7*b+1)%len(route)]
  rows=[]
  for t in range(len(row)):
   q=t+(t//m['period'] if m['period'] else 0);xs=[(v+q)%n for v in bank]
   rows.append(xs if t<m['switch'] else [perm[x] for x in xs])
  out.append(rows)
 return out

def replay_witness(m,ct,w,table):
 n=m['n'];sig=w['naming'];assert sorted(sig)==list(range(n));pos=[0]*n
 for x,y in enumerate(sig):pos[y]=x
 recovered=[];encrypted=[]
 assert list(map(len,w['text']))==list(map(len,ct))
 for b,row in enumerate(ct):
  plain=[];cy=[]
  for t,y in enumerate(row):
   a=table[b][t].index(pos[y]);plain.append(a);cy.append(sig[table[b][t][w['text'][b][t]]])
  recovered.append(plain);encrypted.append(cy)
 assert recovered==w['text'] and encrypted==ct
 return sum(map(len,ct))

def independent_count(m,ct,table,supplied=None,cap=5):
 tick=time.monotonic();n=m['n'];d={y:set(range(n)) for y in set(sum(ct,[]))}
 for b,row in enumerate(ct):
  for t,y in enumerate(row):d[y]&=set(table[b][t])
 if supplied is not None:
  for y in d:d[y]&={supplied.index(y)}
 if any(not v for v in d.values()):return dict(status='EXACT',classes=0,component_counts=[],seconds=time.monotonic()-tick)
 # Split bipartite graph, then compute its injective assignment count as a permanent.
 remains=set(d);counts=[];states=0
 while remains:
  root=min(remains);ys={root};xs=set(d[root])
  while True:
   more={y for y in remains if d[y]&xs};new=ys|more;nx=set().union(*(d[y] for y in new))
   if new==ys and nx==xs:break
   ys,xs=new,nx
  remains-=ys
  if len(ys)>len(xs):return dict(status='EXACT',classes=0,component_counts=counts,seconds=time.monotonic()-tick)
  xx=sorted(xs);bits={x:1<<i for i,x in enumerate(xx)};order=sorted(ys,key=lambda y:(len(d[y]),y));masks=[sum(bits[x] for x in d[y]) for y in order]
  @lru_cache(None)
  def count(i,used):
   nonlocal states
   states+=1
   if states%1024==0 and time.monotonic()-tick>cap:raise TimeoutError
   if i==len(order):return 1
   todo=masks[i]&~used;v=0
   while todo:
    bit=todo&-todo;todo-=bit;v+=count(i+1,used|bit)
   return v
  try:val=count(0,0)
  except TimeoutError:return dict(status='UNRESOLVED_DIAGNOSTIC_COUNT',component_counts=counts,states=states,seconds=time.monotonic()-tick)
  counts.append(dict(labels=len(ys),sites=len(xs),classes=val));count.cache_clear()
 return dict(status='EXACT',classes=math.prod(c['classes'] for c in counts),component_counts=counts,states=states,seconds=time.monotonic()-tick)

def seal_commit(p):
 return subprocess.check_output(['git','log','--diff-filter=A','--format=%H','-1','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip()
def recount():
 clock('stage4_recount_before');calls=[json.loads(s) for s in (G/'calls1091.jsonl').read_text().splitlines()];rows=[];chars=0;witnesses=0
 for call in calls:
  inp=read(ROOT/call['input']['path']);out=read(ROOT/call['output']['path']);m=inp['recipe'];ct=inp['ciphertext'];T=physical(m,ct);seen=set()
  for w in out['witnesses']:
   chars+=replay_witness(m,ct,w,T);witnesses+=1;key=tuple(map(tuple,w['text']));assert key not in seen;seen.add(key)
  count=independent_count(m,ct,T,inp['supplied_naming'])
  if out['status']=='COMPLETE' and count['status']=='EXACT':assert count['classes']==len(seen),(call['label'],count['classes'],len(seen))
  if count['status']=='EXACT':assert count['classes']>=len(seen)
  rows.append(dict(label=call['label'],status=out['status'],emitted_classes=len(seen),every_witness_decodes_and_reencrypts=True,independent_matching_count=count))
  print('RECOUNT',call['label'],len(seen),count['status'],count.get('classes'),flush=True)
 cohort=[];residuals=0;nulls=0;truthchars=0
 for gp in sorted(R.glob('*_GRADE1091.json')):
  g=read(gp);name=g['recipe'];phase=g['phase'];ins=R/f'{name}_{phase}_INPUT_SEAL1091.json';outs=R/f'{name}_{phase}_OUTPUT_SEAL1091.json';ic=seal_commit(ins);oc=seal_commit(outs);gc=seal_commit(gp)
  assert ic and oc and gc and len({ic,oc,gc})==3
  assert subprocess.run(['git','merge-base','--is-ancestor',ic,oc],cwd=ROOT).returncode==0
  assert subprocess.run(['git','merge-base','--is-ancestor',oc,gc],cwd=ROOT).returncode==0
  for row,grade in zip(read(ins)['cases'],g['rows']):
   ct=read(ROOT/row['plant']['path'])['ciphertext'];ans=read(ROOT/row['answer']['path']);m=read(ROOT/next(c for c in read(outs)['calls'] if c['kind']=='plant' and c['i']==row['i'])['call']['input']['path'])['recipe'];T=physical(m,ct);truthchars+=replay_witness(m,ct,dict(text=ans['plaintext'],naming=ans['naming']),T)
   pc=next(c for c in read(outs)['calls'] if c['kind']=='plant' and c['i']==row['i']);obj=read(ROOT/pc['call']['output']['path']);selection=read(ROOT/pc['selection']['path'])['selected'];expect=min(obj['witnesses'],key=lambda w:(w['text'],w['naming'])) if obj['status']=='COMPLETE' and obj['witnesses'] else None;assert selection==expect
   correct=sum(a==b for x,y in zip(ans['plaintext'],selection['text']) for a,b in zip(x,y)) if selection else 0;assert correct==grade['correct']
   true_present=tuple(map(tuple,ans['plaintext'])) in {tuple(map(tuple,w['text'])) for w in obj['witnesses']}
   nc=next(c for c in read(outs)['calls'] if c['kind']=='null' and c['i']==row['i']);no=read(ROOT/nc['call']['output']['path']);silent=no['status']=='COMPLETE' and not no['witnesses'];assert bool(silent)==grade['null_silent']
   certified=obj['status']=='COMPLETE' and true_present and selection is not None
   success=certified and correct>=1007 and (len(obj['witnesses'])!=1 or correct==1027) and row['facts_pass']
   assert bool(success)==grade['success'] and bool(certified)==grade['residuals_certified']
   if selection:
    replay_witness(m,ct,selection,T);rs=[dict(body=b,offset=t,truth=a,selected=z) for b,(x,y) in enumerate(zip(ans['plaintext'],selection['text'])) for t,(a,z) in enumerate(zip(x,y)) if a!=z]
    if grade['residuals_certified']:assert rs==grade['residuals'];residuals+=len(rs)
   child=read(ROOT/row['null']['path'])['ciphertext'];cert=read(ROOT/row['certificate']['path']);assert all(collections.Counter(x)==collections.Counter(y) for x,y in zip(ct,child));assert all(child[b][t]==ct[b][t] for b,ts in enumerate(cert['fixed_positions']) for t in ts);assert not any(a==b for r in child for a,b in zip(r,r[1:]));assert pattern(sum(child,[]))!=pattern(sum(ct,[]));assert sum(a!=b for x,y in zip(ct,child) for a,b in zip(x,y))==cert['changes']>=30
   # Every parent source-site/glyph equation must be a single bijection; find conflict.
   ff={};rr={};conflict=False
   for b,r in enumerate(ans['plaintext']):
    for t,a in enumerate(r):
     x=T[b][t][a];y=child[b][t]
     if x in ff and ff[x]!=y or y in rr and rr[y]!=x:conflict=True;break
     ff[x]=y;rr[y]=x
    if conflict:break
   assert conflict and cert['parent_plaintext_all_namings_excluded'];nulls+=1
  cohort.append(dict(recipe=name,phase=phase,input_commit=ic,output_commit=oc,grade_commit=gc,order_verified=True))
 write(R/'RECOUNT1091.json',dict(status='PASS',calls=len(calls),statuses=dict(collections.Counter(r['status'] for r in rows)),witnesses=witnesses,reencrypted_characters=chars,planted_characters_separately_reencrypted=truthchars,residuals=residuals,strict_synthetic_nulls_verified=nulls,cohorts=cohort,rows=rows,engine_not_imported=True,eye_solver_not_rerun=True,scope='Independent physical decoder and reencryption of every emitted witness; exact second matching counts when finite5second diagnostic counter completes. Diagnostic counts never retroactively grant recovery, completeness or gate credit.'))
 clock('stage4_recount_complete',calls=len(calls),witnesses=witnesses,reencrypted=chars)
if __name__=='__main__':recount()
