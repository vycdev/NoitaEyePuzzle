#!/usr/bin/env python3
"""Step405 supplied-state measurement, controls, serialized reconstruction and finalizer."""
import collections, copy, hashlib, itertools, json, os, pathlib, random, statistics, sys, time
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent
GEN=P/'generated'
SAVED=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030/generated')
PINS={'main_packets.jsonl':(7942947,'cef0237f2082b259a3dc1079d149196a7c02810086621ed48da86be17c952a9b'), 'main_scores.jsonl':(444997,'cf453153dde1659751429dde6b0fa7b4d9268bbe601a9bcdf7f124072cc424a1')}
ARMS=('00','10','01','11')
def ser(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n'
def sha(x): return hashlib.sha256(x).hexdigest()
def save(p,x): p.write_text(ser(x))
def pin(p):
 b=p.read_bytes(); return len(b),sha(b)
def bij(xs,ys):
 f={};r={}
 for a,b in zip(xs,ys):
  if a in f and f[a]!=b or b in r and r[b]!=a:return False
  f[a]=b;r[b]=a
 return True
def eqmat(xs,ys):
 return all((xs[i]==xs[j])==(ys[i]==ys[j]) for i in range(len(xs)) for j in range(i))
def exact(v):
 b=all(bij(v[i],v[j]) for i,j in ((0,1),(0,2),(1,2)))
 assert b==all(eqmat(v[i],v[j]) for i,j in ((0,1),(0,2),(1,2)))
 return b
def slow(v):
 best=(-1,-1,0,0)
 for lo in range(len(v[0])):
  for hi in range(lo+1,len(v[0])+1):
   z=[x[lo:hi] for x in v]
   if exact(z): best=max(best,(len(set(z[0])),hi-lo,-lo,hi))
 return [best[0],best[1],-best[2],best[3]] if best[0]>=0 else [0,0,0,0]
def fast(v):
 # Add/remove counts for all six directional maps; monotone window validity.
 counts=[collections.Counter() for _ in range(6)]; unique=collections.Counter(); l=0; best=(-1,-1,0,0)
 def change(i,sign):
  a,b,c=(x[i] for x in v)
  for counter,key in zip(counts,((a,b),(b,a),(a,c),(c,a),(b,c),(c,b))):
   counter[key]+=sign
   if not counter[key]:del counter[key]
  unique[a]+=sign
  if not unique[a]:del unique[a]
 def valid():
  for counter in counts:
   d={}
   for x,y in counter:
    if x in d and d[x]!=y:return False
    d[x]=y
  return True
 for j in range(len(v[0])):
  change(j,1)
  while not valid():change(l,-1);l+=1
  best=max(best,(len(unique),j-l+1,-l,j+1))
 return [best[0],best[1],-best[2],best[3]] if best[0]>=0 else [0,0,0,0]
def observe(k,pt):
 deck=k['deck']; read=k['read']; acts=k['actions']; A=len(read); spare=min(set(range(len(deck)))-set(read)); result=[]
 for seq in pt:
  D=deck[:];pos=[D.index(x) for x in range(len(D))];hist=[];prev=None; rec=[]; outs={a:[] for a in ARMS}
  for a in seq:
   assert D==[pos.index(i) for i in range(len(D))]
   sites=[read[(sum(hist)-i)%A] for i in range(A)];guard=prev is not None and D.index(prev) in read
   vals={}
   for H,E in itertools.product((0,1),repeat=2):
    site=(sites if H else read)[a]; temp=D[:]
    if E and guard:
     j=temp.index(prev);temp[j],temp[spare]=temp[spare],temp[j]
    v=temp[site]
    # Independent inverse-position observer.
    alt=pos.index(spare if E and guard and pos[prev]==site else site)
    assert v==alt
    vals[str(H)+str(E)]=v
   for arm in ARMS:outs[arm].append(vals[arm])
   rec.append({'history':hist[:],'previous':prev,'guard':guard,'selected':bool(guard and pos[prev]==sites[a]),'deck':D[:]})
   prev=vals['11'];hist=(hist+[a])[-3:]
   action=acts[a]; D=[D[x] for x in action]; inv=[action.index(i) for i in range(len(D))];pos=[inv[x] for x in pos]
  result.append({'out':outs,'trace':rec})
 return result
def geometry(q):
 S=q['S']; edges=collections.defaultdict(list)
 for idx,h in enumerate(q['H']):
  i,j=h['i'],h['j']; start,end=h['start'],h['end']; d=h['offset']
  assert i<j and 0<=start<end<=len(S[i]) and h['other_start']==start+d and h['other_end']==end+d and 0<=start+d<end+d<=len(S[j]) and h['length']==end-start
  f=dict(h['arrows']); assert len(f)==len(h['arrows']) and len(set(f.values()))==len(f)
  assert all(f[S[i][t]]==S[j][t+d] for t in range(start,end))
  assert exact([S[i][start:end],S[j][start+d:end+d]]) if False else bij(S[i][start:end],S[j][start+d:end+d])
  assert eqmat(S[i][start:end],S[j][start+d:end+d])
  edges[i,j].append((idx,h))
 out={}
 for a,b,c in itertools.combinations(range(len(S)),3):
  for (i,ab),(j,ac),(k,bc) in itertools.product(edges[a,b],edges[a,c],edges[b,c]):
   d,e=ab['offset'],ac['offset']
   if d+bc['offset']!=e:continue
   lo=max(ab['start'],ac['start'],bc['start']-d);hi=min(ab['end'],ac['end'],bc['end']-d)
   if lo>=hi:continue
   key=(a,b,c,d,e,lo,hi)
   out.setdefault(key,{'bodies':[a,b,c],'offsets':[d,e],'overlap':[lo,hi],'edges':[i,j,k]})
 return [out[k] for k in sorted(out)]
def measure(q,observations):
 tris=geometry(q); output=[]
 for tr in tris:
  a,b,c=tr['bodies'];d,e=tr['offsets'];lo,hi=tr['overlap']; orig=len(set(q['S'][a][lo:hi])); row={**tr,'original_support':orig,'arms':{}}
  for arm in ARMS:
   V=[observations[a]['out'][arm][lo:hi],observations[b]['out'][arm][lo+d:hi+d],observations[c]['out'][arm][lo+e:hi+e]]
   whole=exact(V); z=fast(V)
   if len(V[0])<=32:assert z==slow(V)
   row['arms'][arm]={'whole':whole,'whole_length':len(V[0]),'whole_support':len(set(V[0])) if whole else None,'maximum':z,'at_least_25':z[0]>=25}
  output.append(row)
 return output
def group(q,observations):
 rows=measure(q,observations); sums={}
 for arm in ARMS:
  sums[arm]={'support':max((r['arms'][arm]['maximum'][0] for r in rows),default=None),'retained':str(Fraction(sum(r['arms'][arm]['whole'] for r in rows),len(rows))) if rows else None}
 for metric in ('support','retained'):
  vals=[sums[a][metric] for a in ARMS]
  if vals[0] is None:continue
  z=list(map(Fraction,vals)); h=((z[1]-z[0])+(z[3]-z[2]))/2;e=((z[2]-z[0])+(z[3]-z[1]))/2;assert h+e==z[3]-z[0]
  sums[metric+'_effects']={'H':str(h),'E':str(e)}
 return {'triangles':rows,'summary':sums}
def bootstrap(groups):
 rng=random.Random(405200000); by={lang:[g for g in groups if g['language']==lang] for lang in ('EN','FI')};out=[]
 for _ in range(2000):
  sample=[rng.choice(rows) for rows in by.values() if rows for i in range(len(rows))]
  obs=[g for g in sample if g['data']['summary']['00']['support'] is not None]
  d={}
  for metric in ('support','retained'):
   for effect in ('H','E'):
    v=[float(Fraction(g['data']['summary'][metric+'_effects'][effect])) for g in obs]
    d[metric+effect]=sum(v)/len(v) if v else None
  out.append(d)
 return out
def finalize(input_groups,stored):
 # Recompute from physical inputs, not from rehashed intermediate counts.
 expected=[]
 for x in input_groups:
  o=observe(x['key'],x['pt']);expected.append({'id':x['id'],'language':x['language'],'observations':o,'data':group(x,o)})
 assert expected==stored['groups'], 'physical/geometry/record mismatch'
 assert bootstrap(expected)==stored['bootstrap'], 'bootstrap mismatch'
 shifts=sum(g['data']['summary']['00']!=g['data']['summary']['11'] for g in expected)
 prose=f"{len(expected)} groups; {sum(len(g['data']['triangles']) for g in expected)} candidate triangles; {shifts} groups show a 00-to-11 instrument shift."
 assert stored['prose']==prose,'report mismatch'
 return prose
def build(groups):
 out=[]
 for x in groups:
  o=observe(x['key'],x['pt']);out.append({'id':x['id'],'language':x['language'],'observations':o,'data':group(x,o)})
 shifts=sum(g['data']['summary']['00']!=g['data']['summary']['11'] for g in out)
 return {'groups':out,'bootstrap':bootstrap(out),'prose':f"{len(out)} groups; {sum(len(g['data']['triangles']) for g in out)} candidate triangles; {shifts} groups show a 00-to-11 instrument shift."}
def edge(i,j,x,y,start=0,other=0,n=None):
 n=min(len(x)-start,len(y)-other) if n is None else n
 return {'i':i,'j':j,'start':start,'end':start+n,'other_start':other,'other_end':other+n,'offset':other-start,'length':n,'arrows':[list(z) for z in dict(zip(x[start:start+n],y[other:other+n])).items()]}
def fixture():
 n=5; read=[0,1,2]; key={'deck':list(range(n)),'read':read,'actions':[list(range(n)),[1,0,2,3,4],[0,2,1,3,4]]}
 pt=[[0,0,1,2,0,1,2,0]*4 for _ in range(3)]
 obs=observe(key,pt);S=[o['out']['00'] for o in obs]
 H=[edge(i,j,S[i],S[j]) for i,j in ((0,1),(0,2),(1,2))]
 return {'id':'fixture','language':'EN','key':key,'pt':pt,'S':S,'H':H}
def must_reject(f):
 try:f()
 except (AssertionError,KeyError,IndexError,ValueError,TypeError):return
 raise AssertionError('fault accepted')
def controls():
 rng=random.Random(405000000)
 # Equality kernels, sliding window and exhaustive oracle, including ties/repeated labels.
 for n in range(1,13):
  for _ in range(80):
   v=[[rng.randrange(5) for i in range(n)] for j in range(3)]
   assert fast(v)==slow(v)
 for n in (24,25,26):
  v=[list(range(n))]*3;assert fast(v)==[n,n,0,n] and exact(v)
 v=[[0]*80,[1]*80,[2]*80];assert fast(v)==[1,80,0,80]
 # A short denser interval outranks a long lower-support one.
 v=[[0]*40+list(range(10)),[0]*40+list(range(10)),[0]*40+list(range(10))];assert fast(v)[0]==10
 q=fixture(); obs=observe(q['key'],q['pt']); assert obs[0]['trace'][0]['history']==[] and obs[0]['trace'][0]['previous'] is None
 assert obs[0]['trace'][1]['guard'] and obs[0]['out']['11'][1]==3
 assert obs[0]['out']['00'][1]==0
 # Verify noncommuting persistent actions and two representations on changing decks.
 A=q['key']['actions']; assert [A[1][x] for x in A[2]] != [A[2][x] for x in A[1]]
 assert any(t['deck']!=q['key']['deck'] for t in obs[0]['trace'])
 # Temporary guard cannot mutate the persistent state.
 assert obs[0]['trace'][1]['deck']==q['key']['deck']
 assert len(geometry(q))==1
 # Shifted closing coordinates and deterministic duplicate removal.
 shifted=copy.deepcopy(q); shifted['S']=[q['S'][0], [4]+q['S'][1], [4,4]+q['S'][2]]
 shifted['H']=[edge(0,1,shifted['S'][0],shifted['S'][1],0,1,20),edge(0,2,shifted['S'][0],shifted['S'][2],0,2,20),edge(1,2,shifted['S'][1],shifted['S'][2],1,2,20)]
 assert geometry(shifted)[0]['offsets']==[1,2]
 shifted['H'].append(copy.deepcopy(shifted['H'][0])); assert len(geometry(shifted))==1
 # A one-position intervention breaks an otherwise exact pair.
 assert not exact([[0,1,0],[0,1,2],[0,1,0]])
 # Identical observer null: all arms made equal in a zero-history/absent-prev single tick.
 single=observe(q['key'],[[0]])[0]['out'];assert len({tuple(x) for x in single.values()})==1
 gs=[q,{**copy.deepcopy(q),'id':'fixtureFI','language':'FI'}]
 packet=build(gs); assert finalize(gs,packet)==packet['prose']
 # Serialize and reconstruct in empty storage.
 a=GEN/'control_build';b=GEN/'control_rebuild'
 for z in (a,b):
  z.mkdir(parents=True,exist_ok=False); save(z/'inputs.json',gs);save(z/'packet.json',build(json.loads((z/'inputs.json').read_text())))
  finalize(json.loads((z/'inputs.json').read_text()),json.loads((z/'packet.json').read_text()))
 assert (a/'packet.json').read_bytes()==(b/'packet.json').read_bytes()
 faults=[]
 def rejected(name,inputs,changed):
  must_reject(lambda:finalize(inputs,changed));faults.append(name)
 for name,mutate in [
  ('persistent-guard',lambda x:x['groups'][0]['observations'][0]['trace'][2]['deck'].reverse()),
  ('history',lambda x:x['groups'][0]['observations'][0]['trace'][1]['history'].append(2)),
  ('supplied-prev',lambda x:x['groups'][0]['observations'][0]['trace'][1].__setitem__('previous',4)),
  ('coordinate',lambda x:x['groups'][0]['data']['triangles'][0]['overlap'].__setitem__(0,1)),
  ('count-rehashed',lambda x:x['groups'][0]['data']['summary']['00'].__setitem__('support',999)),
  ('missing-record',lambda x:x['groups'].pop()),
  ('duplicate-record',lambda x:x['groups'].append(copy.deepcopy(x['groups'][0]))),
  ('prose',lambda x:x.__setitem__('prose','forged'))]:
  changed=copy.deepcopy(packet);mutate(changed); sha(ser(changed).encode());rejected(name,gs,changed)
 for name,mutate in [('endpoint',lambda g:g[0]['H'][0].__setitem__('end',999)),('map',lambda g:g[0]['H'][0]['arrows'][0].__setitem__(1,4))]:
  altered=copy.deepcopy(gs); mutate(altered);rejected(name,altered,packet)
 # Comparator identifies a difference, and identical-arm group summaries have no shift.
 g=packet['groups'][0]; assert any(g['observations'][0]['out']['00'][i]!=g['observations'][0]['out']['11'][i] for i in range(len(q['pt'][0])))
 # A serialized identical-observer null traverses the actual finalizer.
 nk={'deck':[0,1], 'read':[0], 'actions':[[0,1]]}; np=[[0],[0],[0]]; ns=[[0],[0],[0]]
 nq={'id':'null','language':'EN','key':nk,'pt':np,'S':ns,'H':[edge(i,j,ns[i],ns[j]) for i,j in ((0,1),(0,2),(1,2))]}
 nt=build([nq]);assert '0 groups show' in finalize([nq],nt)
 assert '2 groups show' in packet['prose']
 return {'status':'PASS','random_oracle_cases':960,'supports':[24,25,26],'fixtures':'activated guard, absent previous, empty history, spare, noncommuting actions, shifted overlap, long repeated and high density, broken passage, identical-observation null','faults_rejected':faults,'prose':packet['prose'],'reconstruction_equal':True}
def physical(k,pt,mode):
 out=[];tr=[];read=k['read'];A=len(read);spare=min(set(range(len(k['deck'])))-set(read))
 for seq in pt:
  D=k['deck'][:];prev=None;h=[];seqout=[];path=[]
  for a in seq:
   path.append(D[:]); sites=read if mode=='K0' else [read[(sum(h)-v)%A] for v in range(A)]
   deck=D[:]
   if prev is not None and prev in [deck[i] for i in sites]:
    p=deck.index(prev);deck[p],deck[spare]=deck[spare],deck[p]
   v=deck[sites[a]];seqout.append(v);prev=v
   D=[D[i] for i in k['actions'][a]]
   if mode!='K0':h=(h+[a])[-3:]
  out.append(seqout);tr.append(path)
 return out,tr
def pilot():
 for name,pinvalue in PINS.items():assert pin(SAVED/name)==pinvalue
 # Read only the authorized K0/LF4 originals; no nulls are processed.
 rows=[]
 with (SAVED/'main_packets.jsonl').open() as f:
  for line in f:
   q=json.loads(line)
   if q['id'] in ('K0','LF4') and not q['control']:rows.append(q)
 langs=sorted(set(q['language'] for q in rows));ids={l:min(q['trial'] for q in rows if q['language']==l) for l in langs}
 selected=[q for q in rows if q['trial']==ids[q['language']]]
 assert len(langs)==2 and len(selected)==4
 receipts=[]
 for lang in langs:
  qs={q['id']:q for q in selected if q['language']==lang}; k0=qs['K0'];lf=qs['LF4']
  assert k0['pt']==lf['pt']
  for field in ('deck','read','actions'):assert k0['key'][field]==lf['key'][field]
  x,path0=physical(k0['key'],k0['pt'],'K0'); y,path1=physical(lf['key'],lf['pt'],'LF4')
  assert x==k0['S'] and y==lf['S'] and path0==path1
  fixed=observe(lf['key'],lf['pt']);o00=[a['out']['00'] for a in fixed];o11=[a['out']['11'] for a in fixed]
  assert o11==lf['S']
  mismatch=[(body,t) for body,(aa,bb) in enumerate(zip(o00,k0['S'])) for t,(a,b) in enumerate(zip(aa,bb)) if a!=b]
  receipts.append({'language':lang,'trial':ids[lang],'K0_original_replay':True,'LF4_original_replay':True,'persistent_paths_equal':True,'fixed_11_match':True,'fixed_00_match':not mismatch,'fixed_00_mismatch_count':len(mismatch),'first_mismatch':list(mismatch[0]) if mismatch else None})
 if any(not x['fixed_00_match'] for x in receipts):return {'status':'PILOT_STOP','reason':'required fixed 00 equals saved K0 at every tick fails','groups':receipts}
 # Only reachable if baseline requirement succeeds.
 for lang in langs:
  qs={q['id']:q for q in selected if q['language']==lang}; q=qs['K0']; fixed=observe(qs['LF4']['key'],q['pt']);group(q,fixed)
 return {'status':'PILOT_PASS','groups':receipts}
def full():
 rows=[]
 with (SAVED/'main_packets.jsonl').open() as f:
  for line in f:
   q=json.loads(line)
   if q['id'] in ('K0','LF4') and not q['control']:rows.append(q)
 scores=[]
 with (SAVED/'main_scores.jsonl').open() as f:
  for line in f:
   q=json.loads(line)
   if q['id']=='LF4' and not q['control']:scores.append(q)
 by=collections.defaultdict(dict)
 for q in rows:by[(q['language'],q['trial'])][q['id']]=q
 assert len(by)==32 and len(scores)==32
 inputs=[];orig=[]
 for (lang,trial),pair in sorted(by.items()):
  k0,lf=pair['K0'],pair['LF4'];assert k0['pt']==lf['pt']
  assert all(k0['key'][x]==lf['key'][x] for x in ('deck','read','actions'))
  a,pa=physical(k0['key'],k0['pt'],'K0');b,pb=physical(lf['key'],lf['pt'],'LF4')
  assert a==k0['S'] and b==lf['S'] and pa==pb
  o=observe(lf['key'],lf['pt']);assert [x['out']['00'] for x in o]==k0['S'] and [x['out']['11'] for x in o]==lf['S']
  inputs.append({'id':trial,'language':lang,'key':lf['key'],'pt':lf['pt'],'S':k0['S'],'H':k0['H']})
  orig.append({'language':lang,'trial':trial,'physical_K0':True,'physical_LF4':True})
 result=build(inputs);finalize(inputs,result)
 return {'inputs':inputs,'packet':result,'originals':orig,'lf4_detector_scores':scores}
def write_full(directory):
 directory.mkdir(parents=True,exist_ok=False)
 value=full();save(directory/'full.json',value)
 return value
if __name__=='__main__':
 os.environ.update({x:'1' for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE')})
 command=sys.argv[1]
 if command=='controls':
  start=time.monotonic();result=controls();result['elapsed_seconds']=round(time.monotonic()-start,3);save(GEN/'controls.json',result);print(ser(result))
 elif command=='pilot':
  assert json.loads((GEN/'controls.json').read_text())['status']=='PASS'
  start=time.monotonic();result=pilot();result['elapsed_seconds']=round(time.monotonic()-start,3);save(GEN/'pilot.json',result);print(ser(result))
 elif command=='full':
  assert json.loads((GEN/'pilot.json').read_text())['status']=='PILOT_PASS'
  a=write_full(GEN/'main');b=write_full(GEN/'main_rebuild');assert a==b
  print('DESCRIPTIVE_COMPLETE')
 else:raise ValueError(command)
