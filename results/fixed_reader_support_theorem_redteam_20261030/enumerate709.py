#!/Users/vycdev/eyeloop/venv/bin/python
import itertools as I, json, time, hashlib, pathlib, collections, sys
P=pathlib.Path(__file__).resolve().parent
G=P/'generated'; G.mkdir(exist_ok=True)
def dump(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def perms(n): return list(I.permutations(range(n)))
def comp(p,q): return tuple(p[q[i]] for i in range(len(p)))
def inv(p): return tuple(p.index(i) for i in range(len(p)))
def update(d,p): return tuple(d[p[i]] for i in range(len(d)))
def words(A,l): return I.product(range(A),repeat=l)
def physical(U,r,a,b,L,deck=None):
 n=len(U[0]); d=tuple(range(n)) if deck is None else deck
 left=update(d,U[a]); right=update(d,U[b]); first=None; example=None
 for j in range(L):
  for w in words(len(U),j):
   x,y=left,right
   for c in w: x=update(x,U[c]); y=update(y,U[c])
   for c in range(len(r)):
    if x[r[c]]==y[r[c]]:
     if first is None: first=j+1; example=[list(w),c,x[r[c]],list(x),list(y)]
 return first,example
def reachable(U,r,a,b,L, reverse=False, off=False):
 ia=inv(U[a]); v=comp(ia,U[b]); moved={i for i in range(len(v)) if v[i]!=i}
 q=set(r); layer=set(r); qs=[]
 for j in range(L+(1 if off else 0)):
  if j: layer={p[x] for p in U for x in layer}; q |= layer
  qs.append(set(q))
 if off: qs=qs[1:] # intentionally wrong: includes one extra continuation
 if reverse: # incorrect forward application of temporal word order
  q=set(r)
  for j in range(1,L):
   for w in words(len(U),j):
    for x in r:
     for c in w: x=U[c][x]
     q.add(x)
  qs[-1]=q
 return [len(z) for z in qs[:L]], [z<=moved for z in qs[:L]], moved, qs[:L]
def third(U,r,a,b,L):
 # enumerate coordinate path by explicitly constructing resulting decks, separately
 n=len(U[0]); results=[]
 for ell in range(1,L+1):
  equal=False
  for length in range(ell):
   for w in words(len(U),length):
    for c in range(len(r)):
     decks=[]
     for fork in (a,b):
      d=list(range(n))
      for t in (fork,)+w: d=[d[U[t][i]] for i in range(n)]
      decks.append(d)
     equal |= decks[0][r[c]]==decks[1][r[c]]
  results.append(not equal)
 return results
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def trace(U,r,a,b,w,c):
 d=tuple(range(len(U[0]))); out=[]
 for f in (a,b):
  z=update(d,U[f]); row=[list(z)]
  for t in w: z=update(z,U[t]); row.append(list(z))
  out.append({'decks':row,'output':z[r[c]]})
 return out
def summarize(rows):
 out={}
 for row in rows:
  k=f"N{row['n']}_A{row['A']}_L{row['L']}"; z=out.setdefault(k,{'total':0,'suppressed':0,'returning':0,'q_sizes':{},'earliest':{},'disagreements':0})
  z['total']+=1; z['suppressed']+=row['physical']; z['returning']+=not row['physical'];
  for field,value in [('q_sizes',row['q']),('earliest',row['earliest'] or 'none')]: z[field][str(value)]=z[field].get(str(value),0)+1
  z['disagreements']+=row['physical']!=row['predicted']
 return out
def rowgen(n,A,normalized=False,lim=None):
 ps=perms(n); readers=[tuple(range(A))] if normalized else list(I.permutations(range(n),A)); count=0
 for U in I.product(ps,repeat=A):
  for r in readers:
   for a,b in I.permutations(range(A),2):
    first,ex=physical(U,r,a,b,4); sizes,pred,mov,qs=reachable(U,r,a,b,4)
    for L in range(1,5): yield {'n':n,'A':A,'U':U,'r':r,'a':a,'b':b,'L':L,'physical':first is None or first>L,'predicted':pred[L-1],'q':sizes[L-1],'earliest':first if first and first<=L else None}
    count+=1
    if lim and count>=lim:return
def dist(p):
 seen=set(); cycles=0
 for x in range(len(p)):
  if x not in seen:
   cycles+=1; y=x
   while y not in seen: seen.add(y); y=p[y]
 return len(p)-cycles
def menu():
 n=5; ident=tuple(range(n)); ts=[]
 for i in range(n):
  for j in range(i+1,n):
   x=list(ident); x[i],x[j]=x[j],x[i]; ts.append(tuple(x))
 T={ident}|set(ts)|{comp(x,y) for x in ts for y in ts}; T=sorted(T); S=[ident,(1,2,3,4,0)]; stats=collections.Counter(); witnesses={}; violations=[]
 for s in S:
  for x,y in I.product(T,repeat=2):
   U=(comp(s,x),comp(s,y)); k=dist(x)+dist(y); v=comp(inv(x),y); support=sum(i!=v[i] for i in range(n)); sizes,pred,_,_=reachable(U,(0,1),0,1,4)
   stats['pairs']+=1; stats['support_equal_bound']+=support==2*k
   if support>2*k: violations.append([s,x,y])
   if support==2*k and k>0: witnesses.setdefault('support_bound',{'S':s,'T0':x,'T1':y,'k':k,'support':support})
   for L in range(1,5):
    stats['horizons']+=1
    if pred[L-1]:
     stats['suppressed']+=1
     if sizes[L-1]>support: violations.append([s,x,y,L])
     if sizes[L-1]==support: witnesses.setdefault('Q_equals_support',{'S':s,'T0':x,'T1':y,'L':L,'q':sizes[L-1],'support':support})
     if sizes[L-1]==2*k and k>0: witnesses.setdefault('full_bound',{'S':s,'T0':x,'T1':y,'L':L,'q':sizes[L-1],'support':support,'k':k})
 return {'unique_T':len(T),'distance_counts':dict(collections.Counter(dist(x) for x in T)),'stats':dict(stats),'witnesses':witnesses,'violations':violations}
def edge(U,r,a,b,L,kind):
 # fork emission establishes last output and reader offset; guard alters emitted label, not the action
 def step(d,last,offset,c):
  pos=(r[c]+offset)%len(d) if kind=='moving' else r[c]; val=d[pos]
  if kind=='guard' and val==last: val=d[(pos+1)%len(d)]
  return update(d,U[c]),val,(val%len(d) if kind=='moving' else 0)
 n=len(U[0]); init=tuple(range(n)); found=None
 for length in range(L):
  for w in words(2,length):
   for c in range(2):
    outs=[]; traces=[]
    for f in (a,b):
     d,last,offset=init,None,0; tr=[]
     for t in (f,)+w+(c,):
      d,last,offset=step(d,last,offset,t); tr.append([t,last,offset,list(d)])
     outs.append(last); traces.append(tr)
    if outs[0]==outs[1] and found is None: found={'lag':length+1,'word':w,'reader':c,'traces':traces}
 return found
def edges():
 ans={}; counts={}
 for kind in ('guard','moving'):
  started=time.monotonic(); witness=None; count=0
  for n in range(3,6):
   for U in I.product(perms(n),repeat=2):
    for r in I.permutations(range(n),2):
     for a,b in ((0,1),(1,0)):
      for L in range(1,4):
       count+=1; ex=edge(U,r,a,b,L,kind); naive=reachable(U,r,a,b,L)[1][-1]
       if (ex is None)!=naive:
        witness={'n':n,'U':U,'readers':r,'fork':[a,b],'L':L,'naive_suppressed':naive,'physical_suppressed':ex is None,'return_trace':ex,'both_branch_traces':edge_trace(U,r,a,b,L,kind)}; break
      if witness:break
     if witness:break
    if witness:break
   if witness or time.monotonic()-started>600:break
  ans[kind]=witness or 'NO_WITNESS_IN_BOUNDED_MENU'; counts[kind]=count
 return {'witnesses':ans,'enumerated_until_first':counts,'ordering':'N, lexicographic actions/readers/forks, L; stop at first mismatch'}
def edge_trace(U,r,a,b,L,kind):
 # Save all paths so a no-return discrepancy is independently replayable.
 n=len(U[0]); traces=[]
 for j in range(L):
  for w in words(2,j):
   for c in range(2):
    branches=[]
    for f in (a,b):
     d=list(range(n)); last=None; offset=0; seq=[]
     for t in (f,)+w+(c,):
      pos=(r[t]+offset)%n if kind=='moving' else r[t]; value=d[pos]
      if kind=='guard' and value==last:value=d[(pos+1)%n]
      d=[d[U[t][i]] for i in range(n)]; last=value; offset=value%n if kind=='moving' else 0
      seq.append([t,pos,value,offset,d.copy()])
     branches.append(seq)
    traces.append({'word':w,'reader':c,'branches':branches})
 return traces

def run():
 start=time.monotonic(); clock=[]
 def checkpoint(stage): clock.append({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_seconds':round(time.monotonic()-start,3)}); dump('CLOCK.json',clock)
 checkpoint('start')
 # Physical asymmetric hand trace: U0=(01), U1=(012), readers (0,1), fork 0/1, word (0,1), final reader 0.
 U=((1,0,2),(1,2,0)); r=(0,1); cert=trace(U,r,0,1,(0,1),0)
 assert cert==[{'decks':[[1,0,2],[0,1,2],[1,2,0]],'output':1},{'decks':[[1,2,0],[2,1,0],[1,0,2]],'output':1}]
 # Check reversed composition on a specific path, not only the word-union (which is reversal invariant).
 correct=U[0][U[1][0]]
 wrong=0
 for action in (0,1): wrong=U[action][wrong] # intentionally reversed chronological application
 assert correct==0 and wrong==2 and correct!=wrong
 # off-by-one fixture: action pair below has Q1 covered but Q2 is not.
 off=None
 for u in I.product(perms(3),repeat=2):
  q,p,_,_=reachable(u,(0,1),0,1,2)
  if p==[True,False]: off={'U':u,'r':[0,1],'q':q,'expected':p}; break
 assert off
 assert reachable(off['U'],tuple(off['r']),0,1,1)[1]==[True]
 assert reachable(off['U'],tuple(off['r']),0,1,1,off=True)[1]==[False]
 # controls and exhaustive relabeling/conjugation on small representative set
 cases=list(rowgen(3,2,lim=30)); assert any(x['physical'] for x in cases) and any(not x['physical'] for x in cases)
 for row in cases:
  U=row['U']; r=row['r']; a=row['a']; b=row['b']; q,p,m,qs=reachable(U,r,a,b,4)
  assert qs[0]==set(r) and all(q[i]<=q[i+1] for i in range(3))
  f,_=physical(U,r,a,b,4)
  for deck in perms(3): assert physical(U,r,a,b,4,deck)[0]==f
  for h in perms(3):
   ih=inv(h); UU=tuple(comp(comp(h,u),ih) for u in U); rr=tuple(h[x] for x in r)
   assert reachable(UU,rr,a,b,4)[0:2]==(q,p)
 for u in perms(3): assert physical((u,u),(0,1),0,1,1)[0]==1
 for u in perms(3):
  if all(u[i]!=i for i in range(3)): assert physical((tuple(range(3)),u),(0,1),0,1,4)[0] is None
 # Serialized finalizer rejects actual count and scope corruption.
 def validate(o):
  if o.get('scope')!='synthetic_fixed_reader':return 'scope_fault'
  if o.get('budget_exceeded'):return 'budget'
  if o['total']==0:return 'empty'
  if o['total']!=o['positive']+o['negative']:return 'count_fault'
  return 'refutation' if o['disagreements'] else 'success'
 fixtures=[({'scope':'synthetic_fixed_reader','total':2,'positive':1,'negative':1,'disagreements':0},'success'),({'scope':'synthetic_fixed_reader','total':1,'positive':1,'negative':0,'disagreements':1},'refutation'),({'scope':'synthetic_fixed_reader','total':0,'positive':0,'negative':0,'disagreements':0},'empty'),({'scope':'synthetic_fixed_reader','budget_exceeded':True},'budget'),({'scope':'synthetic_fixed_reader','total':2,'positive':1,'negative':0,'disagreements':0},'count_fault'),({'scope':'wrong','total':0},'scope_fault')]
 for o,expected in fixtures: assert validate(json.loads(canon(o)))==expected
 # pilot exercises all routes, minimization, serialized rebuild and writes
 t=time.monotonic(); pilot=list(rowgen(3,2)); ps=summarize(pilot); assert ps==summarize(json.loads(canon(pilot))); minimal=next(x for x in pilot if not x['physical']); dump('PILOT.json',{'rows':len(pilot),'summary':ps,'first_returning_witness':minimal,'elapsed_seconds':time.monotonic()-t}); checkpoint('pilot_complete')
 estimate=(time.monotonic()-t)*(6**3*6*6+24**2*12*2+120**2*2)/(6**2*6*2); remaining=10800-(time.monotonic()-start); assert 2*estimate+1200<remaining
 dump('CONTROLS.json',{'hand_trace':cert,'composition_fault_control':{'correct':0,'reversed':2},'off_by_one_fixture':off,'relabel_and_conjugation_fixtures':len(cases),'serialized_branches':[x[1] for x in fixtures],'pilot_forecast_seconds':estimate,'remaining_seconds':remaining,'forecast_pass':True})
 allrows=[]
 for n,A,norm in [(3,2,False),(4,2,False),(3,3,False),(5,2,True)]:
  rows=list(rowgen(n,A,norm)); allrows+=rows; checkpoint(f'census_N{n}_A{A}')
 with (G/'rows.jsonl').open('w') as f:
  for row in allrows: f.write(canon(row)+'\n')
 summary=summarize(allrows); assert all(v['disagreements']==0 for v in summary.values()); dump('CENSUS.json',summary)
 m=menu(); assert not m['violations']; dump('TRANSPOSITIONS.json',m); checkpoint('transpositions')
 e=edges(); dump('EDGES.json',e); checkpoint('edges')
 # deterministic 200 across saved strata; all tiny N3 instances checked with third route
 audit=0; tiny=0
 for i,row in enumerate(allrows):
  if row['L']!=4: continue
  n=row['n']; choose=(i*200//len(allrows)!=(i+4)*200//len(allrows))
  if n==3 or choose:
   result=third(row['U'],row['r'],row['a'],row['b'],4); group=allrows[i-3:i+1]
   assert result==[x['physical'] for x in group]
   if n==3:tiny+=1
   elif choose:audit+=1
 # exactly 200 deterministic stratum audit across four domain groups
 for n,A in [(3,2),(4,2),(3,3),(5,2)]:
  subset=[x for x in allrows if x['n']==n and x['A']==A and x['L']==4]
  for j in range(50):
   x=subset[(j*len(subset))//50]; assert third(x['U'],x['r'],x['a'],x['b'],4)[-1]==x['physical']
 # Independently replay every full saved scope trace and report witness.
 for kind,w in e['witnesses'].items():
  if isinstance(w,dict): assert edge_trace(w['U'],w['readers'],*w['fork'],w['L'],kind)==w['both_branch_traces']
 rebuilt={}
 for line in (G/'rows.jsonl').read_text().splitlines():
  x=json.loads(line); k='N%d_A%d_L%d'%(x['n'],x['A'],x['L'])
  if k not in rebuilt: rebuilt[k]={'total':0,'suppressed':0,'returning':0,'q_sizes':{},'earliest':{},'disagreements':0}
  z=rebuilt[k]; z['total']+=1
  z['suppressed' if x['physical'] else 'returning']+=1
  z['disagreements']+=int(x['physical']!=x['predicted'])
  for field,value in (('q_sizes',str(x['q'])),('earliest',str(x['earliest'] or 'none'))): z[field][value]=z[field].get(value,0)+1
 assert rebuilt==summary
 for kind,w in e['witnesses'].items():
  if not isinstance(w,dict): continue
  for path in w['both_branch_traces']:
   values=[]
   for branch in path['branches']:
    deck=list(range(w['n'])); last=None; offset=0
    for symbol,pos,value,new_offset,after in branch:
     expected_pos=(w['readers'][symbol]+offset)%w['n'] if kind=='moving' else w['readers'][symbol]
     expected_value=deck[expected_pos]
     if kind=='guard' and expected_value==last: expected_value=deck[(expected_pos+1)%w['n']]
     expected_after=[deck[w['U'][symbol][i]] for i in range(w['n'])]
     assert (pos,value,after)==(expected_pos,expected_value,expected_after)
     deck,last,offset=after,value,new_offset
     assert offset==(value%w['n'] if kind=='moving' else 0)
    values.append(last)
   if values[0]==values[1]: break
  else: values=None
  assert (values is None)==w['physical_suppressed']
 dump('VALIDATION.json',{'third_enumerator_all_N3_fork_cases':tiny,'additional_stratified_cases':200,'extra_spread_cases':audit,'scope_witness_replayed':True,'independent_summary_rebuilt':True,'disagreements':0,'support_violations':len(m['violations'])}); checkpoint('validation_complete')
if __name__=='__main__':run()
