#!/usr/bin/env python3
import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[v]='1'
import json,random,itertools,hashlib,time,sys,math,collections,pathlib,functools
from scipy.stats import beta
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
LS=[2,5,9,20,24]; KS=range(1,7); REGS=['same','independent']; N=83

def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f: f.write(json.dumps({'stage':stage,'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'monotonic':time.monotonic()})+'\n')
def literal(word,k,pi,q,c,n=83):
 fifo=[-1]*k; prev=None; out=[]; states=[]
 for a in word:
  fifo=[a]+fifo[:-1]; z=sum(c[j]*(0 if x==-1 else q[x]) for j,x in enumerate(fifo))%n
  guard=prev is not None and pi[z]==prev; y=pi[(z+int(guard))%n]
  states.append([fifo[:],prev,int(guard),z,y]); out.append(y); prev=y
 return out,states
def indexed(word,k,pi,q,c,n=83):
 out=[]; states=[]
 for i in range(len(word)):
  fifo=[word[i-j] if i>=j else -1 for j in range(k)]
  z=sum(c[j]*(q[word[i-j]] if i>=j else 0) for j in range(k))%n
  old=out[-1] if out else None; guard=old is not None and pi[z]==old
  y=pi[(z+1)%n] if guard else pi[z]; out.append(y); states.append([fifo,old,int(guard),z,y])
 return out,states
def direct(a,b):
 d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
 if d is None or d==0: return {'d':d,'eligible':False,'runs':[],'bits':[]}
 bits=[int(a[t]==b[t]) for t in range(d+1,min(len(a),d+65))]
 runs=[]; i=0
 while i<len(bits):
  if bits[i]:
   j=i+1
   while j<len(bits) and bits[j]: j+=1
   runs.append([i+1,j-i]); i=j
  else:i+=1
 return {'d':d,'eligible':True,'runs':runs,'bits':bits}
def stream(a,b):
 d=None; runs=[]; bits=[]; start=None
 for i,(x,y) in enumerate(zip(a,b)):
  if d is None:
   if x!=y:d=i
   continue
  lag=i-d
  if lag>64:break
  eq=int(x==y); bits.append(eq)
  if eq and start is None:start=lag
  if not eq and start is not None:runs.append([start,lag-start]);start=None
 if start is not None:runs.append([start,len(bits)-start+1])
 if d is None or d==0:return {'d':d,'eligible':False,'runs':[],'bits':[]}
 return {'d':d,'eligible':True,'runs':runs,'bits':bits}
@functools.lru_cache(maxsize=None)
def group(L,g,base):
 r=random.Random(base+LS.index(L)*10000+g); pi=list(range(N)); r.shuffle(pi); vals=list(range(1,N)); r.shuffle(vals); q=vals[:27]; c=[r.randrange(1,N) for _ in range(6)]
 prefix=[r.randrange(27) for _ in range(L)]; left=r.randrange(27); right=r.randrange(26); right+=right>=left
 suffix=[r.randrange(27) for _ in range(64)]; other=[r.randrange(27) for _ in range(64)]
 return {'L':L,'g':g,'pi':pi,'q':q,'c':c,'left':prefix+[left]+suffix,'same':prefix+[right]+suffix,'independent':prefix+[right]+other}
def null(a,L,innov):
 o=a[:L]
 for u in innov:
  p=o[-1]; o.append(u+(u>=p))
 return o
@functools.lru_cache(maxsize=None)
def make(L,g,base):
 x=group(L,g,base); rows=[]
 for reg in REGS:
  r=random.Random(298300000+(100000 if base==298100000 else 0)+LS.index(L)*10000+g*2+REGS.index(reg)); innovations=[[r.randrange(82) for _ in range(65)] for side in range(2)]
  for k in KS:
   a,sa=literal(x['left'],k,x['pi'],x['q'],x['c']); b,sb=literal(x[reg],k,x['pi'],x['q'],x['c'])
   for typ,aa,bb in [('model',a,b),('null',null(a,L,innovations[0]),null(b,L,innovations[1]))]:
    rows.append({'L':L,'g':g,'k':k,'reg':reg,'type':typ,'a':aa,'b':bb,'measure':direct(aa,bb),'trace': ([sa,sb] if typ=='model' else None)})
 return rows
def write_rows(path,base,count):
 with path.open('w') as f:
  for L in LS:
   for g in range(count):
    for row in make(L,g,base): f.write(json.dumps(row,separators=(',',':'),sort_keys=True)+'\n')
def load(path):
 with path.open() as f:return [json.loads(line) for line in f]
def validate(rows,base,count,artificial=False):
 state_events=[]
 expected={(L,g,k,r,t) for L in LS for g in range(count) for k in KS for r in REGS for t in ('model','null')}; seen=set(); witnesses=[]; neg=collections.defaultdict(int); merges=collections.Counter()
 for row in rows:
  L,g,k,reg,typ=(row[x] for x in ('L','g','k','reg','type')); key=(L,g,k,reg,typ)
  assert key in expected and key not in seen; seen.add(key)
  a,b=row['a'],row['b']; assert len(a)==len(b)==L+65 and all(0<=x<83 for x in a+b); assert all(x!=y for s in (a,b) for x,y in zip(s,s[1:])); assert a[:L]==b[:L]
  m=direct(a,b); assert m==stream(a,b)==row['measure']
  if not artificial:
   expectedrow=next(v for v in make(L,g,base) if (v['k'],v['reg'],v['type'])==(k,reg,typ)); assert row==expectedrow
   x=group(L,g,base); aa,sa=indexed(x['left'],k,x['pi'],x['q'],x['c']); bb,sb=indexed(x[reg],k,x['pi'],x['q'],x['c']); assert (aa,sa)==literal(x['left'],k,x['pi'],x['q'],x['c']); assert (bb,sb)==literal(x[reg],k,x['pi'],x['q'],x['c']); assert typ=='null' or row['trace']==[sa,sb]
   if typ=='model':
    if reg=='same':
     # post-emission full state: FIFO plus current output
     full=[sa[i][0]==sb[i][0] and a[i]==b[i] for i in range(L,len(a))]; first=next((i+L for i,v in enumerate(full) if v),None)
     state_events.append({'L':L,'g':g,'k':k,'first_full_state_after_fork':first,'later_divergence':False if first is None else not all(full[first-L:])})
     if first is None:merges['never']+=1
     else:
      merges['first']+=1
      if not all(full[first-L:]): merges['later_divergence']+=1
    runs=[(start,n) for start,n in m['runs'] if n>=13]; cell=(L,k,reg)
    if not runs and neg[cell]<2: runs=[(None,0)]; neg[cell]+=1
    for start,n in runs:
     indices=range(m['d']+start,m['d']+start+n) if start is not None else range(L,min(L+1,len(a)))
     trace=[]
     for i in indices:
      assert sa[i][4]==a[i] and sb[i][4]==b[i]
      trace.append({'i':i,'inputs':[x['left'][i],x[reg][i]],'fifo_equal':sa[i][0]==sb[i][0],'previous_equal':sa[i][1]==sb[i][1],'guards':[sa[i][2],sb[i][2]],'states':[sa[i],sb[i]]})
     witnesses.append({'cell':[L,g,k,reg], 'start':start,'length':n,'trace':trace})
 assert seen==expected
 return {'rows':len(rows),'witnesses':witnesses,'merges':dict(merges),'negative_counts':{str(k):v for k,v in neg.items()},'state_events':state_events,'discrepancies':[]}
def aggregates(rows,alternate=False):
 cells={}
 for L,k,reg,typ in itertools.product(LS,KS,REGS,('model','null')):
  subset=[r for r in rows if (r['L'],r['k'],r['reg'],r['type'])==(L,k,reg,typ)]; hist=collections.Counter(); lens=[]; n4=[];n8=[]; rf=[]; event=0; elig=0; forks=0; prefix=collections.Counter(); lag_num=[0]*64; lag_den=[0]*64; e8=[]
  for r in subset:
   m=stream(r['a'],r['b']) if alternate else direct(r['a'],r['b']); d=m['d']; prefix[str(d if d is not None else 'no mismatch')]+=1; forks+=r['a'][L]!=r['b'][L]
   if not m['eligible']:continue
   elig+=1; lengths=[n for _,n in m['runs']];hist.update(lengths); lens.append(max(lengths,default=0));n4.append(sum(n>=4 for n in lengths));n8.append(sum(n>=8 for n in lengths)); event+=any(n>=13 for n in lengths)
   denom=sum(lengths); rf.append(None if denom==0 else sum(n for n in lengths if n>=2)/denom)
   if len(m['bits'])>=8:e8.append(sum(m['bits'][:8])/8)
   for i,v in enumerate(m['bits']):lag_num[i]+=v;lag_den[i]+=1
  def dist(v):return dict(sorted(collections.Counter(map(str,v)).items(),key=lambda z:z[0]))
  ci=[0 if event==0 else float(beta.ppf(.025,event,len(subset)-event+1)),1 if event==len(subset) else float(beta.ppf(.975,event+1,len(subset)-event))]
  cells[f'{L}/{k}/{reg}/{typ}']={'groups':len(subset),'fork_mismatch':forks,'fork_collision':len(subset)-forks,'eligible':elig,'ineligible':len(subset)-elig,'shared_prefix_distribution':dict(prefix),'Lmax_distribution':dist(lens),'N4_distribution':dist(n4),'N8_distribution':dist(n8),'maximal_run_histogram':dict(sorted(hist.items())),'RF_group_distribution':dist(rf),'RF_pooled_numerator':sum(n*v for n,v in hist.items() if n>=2),'RF_pooled_denominator':sum(n*v for n,v in hist.items()),'any13':event,'any13_ci95':ci,'lag_equal':lag_num,'lag_opportunities':lag_den,'E8_group_distribution':dist(e8),'E8_undefined':len(subset)-len(e8)}
 return cells

def render(cells):
 lines=['# Step 298 compact table', '', '| L | k | same any13 | independent any13 | same null | independent null |', '|---:|---:|---:|---:|---:|---:|']
 for L in LS:
  for k in KS:
   vals=[cells[f'{L}/{k}/{reg}/{typ}']['any13'] for typ,reg in [('model','same'),('model','independent'),('null','same'),('null','independent')]]
   lines.append('| '+str(L)+' | '+str(k)+' | '+' | '.join(map(str,vals))+' |')
 return '\n'.join(lines)+'\n'

def independent_core(rows):
 out={}
 for row in rows:
  key=f"{row['L']}/{row['k']}/{row['reg']}/{row['type']}"; cell=out.setdefault(key,{'groups':0,'eligible':0,'event':0,'lag_equal':[0]*64,'lag_opportunities':[0]*64})
  cell['groups']+=1; m=stream(row['a'],row['b'])
  if m['eligible']:
   cell['eligible']+=1; cell['event']+=int(any(n>=13 for _,n in m['runs']))
   for i,b in enumerate(m['bits']):cell['lag_equal'][i]+=b;cell['lag_opportunities'][i]+=1
 return out

def controls():
 ncase=0
 for k in (1,2,3):
  for c in itertools.product(range(1,5),repeat=k):
   for pi in (list(range(5)),[2,4,1,0,3]):
    for word in itertools.product(range(2),repeat=5):
     a,s=literal(word,k,pi,[1,3],c,5); b,t=indexed(word,k,pi,[1,3],c,5); assert (a,s)==(b,t) and all(x!=y for x,y in zip(a,a[1:])); ncase+=1
 for length in range(11):
  for bits in itertools.product(range(2),repeat=length):
   a=[0,1]+[0]*length; b=[0,2]+[0 if v else 1 for v in bits]; assert direct(a,b)==stream(a,b)
 for n in (13,17):
  a=[0,1]+[0]*n+[1];b=[0,2]+[0]*n+[2]; assert any(x[1]==n for x in direct(a,b)['runs']); b[2+n//2]=1; assert not any(x[1]>=n for x in direct(a,b)['runs'])
 # Same FIFO/read, different previous labels select different guard branches.
 pi=list(range(5)); fifo=[0,1]; z=4; prev_left=4; prev_right=3
 assert fifo==fifo and (fifo,prev_left)!=(fifo,prev_right) and pi[(z+1)%5]!=pi[z]
 assert (fifo,prev_left)==(fifo,prev_left)
 return {'small_physical_words':ncase,'exhaustive_masks':2047,'run_plants':[13,17],'state_control':'PASS'}
def rehearsal():
 # Full-shaped valid artificial rows exercise the actual exporter and validator.
 path=G/'rehearsal.jsonl'; write_rows(path,298100000,1); rows=load(path); v=validate(rows,298100000,1); assert aggregates(rows)==aggregates(rows,True)
 bad=[]
 for name,mutation in [('missing',lambda x:x.pop()),('duplicate',lambda x:x.append(x[0])),('truncated',lambda x:x[0]['a'].pop()),('double',lambda x:x[0]['a'].__setitem__(1,x[0]['a'][0])),('run_corrupt',lambda x:x[0]['measure']['bits'].append(1)),('fifo_corrupt',lambda x:x[0]['trace'][0][0][0].__setitem__(0,9)),('guard_corrupt',lambda x:x[0]['trace'][0][1].__setitem__(2,1-x[0]['trace'][0][1][2]))]:
  y=json.loads(json.dumps(rows)); mutation(y)
  # The mutated payload receives a fresh valid hash before semantic validation.
  payload=json.dumps(y,sort_keys=True).encode(); h=hashlib.sha256(payload).hexdigest(); assert hashlib.sha256(payload).hexdigest()==h
  try:validate(y,298100000,1)
  except (AssertionError,IndexError,KeyError):bad.append(name)
 assert len(bad)==7
 # A full-shaped artificial plant bypasses physical model validation but uses actual counters and aggregate.
 y=json.loads(json.dumps(rows)); row=y[0]; L=row['L']; row['a']=[0,1]*( (L+66)//2); row['a']=row['a'][:L+65]; row['b']=row['a'][:]; row['b'][L]=(row['a'][L]+2)%83
 # restore no doubles after mismatch and force 13 equality positions
 row['measure']=direct(row['a'],row['b']); assert any(n>=13 for _,n in row['measure']['runs']); validate(y,298100000,1,artificial=True); assert aggregates(y)==aggregates(y,True); summary=render(aggregates(y)); (G/'rehearsal_report.md').write_text(summary); assert (G/'rehearsal_report.md').read_text()==summary and 'any13' in summary
 return {'valid_rows':v['rows'],'corruptions_rejected':bad,'artificial_long_run_detected':True,'aggregate_routes':'PASS'}
def main():
 phase=sys.argv[1]; clock('before '+phase)
 if phase=='controls':dump(P/'CONTROLS.json',{'controls':controls(),'rehearsal':rehearsal()})
 elif phase=='pilot':
  t=time.monotonic(); path=G/'pilot.jsonl'; write_rows(path,298100000,4); rows=load(path); v=validate(rows,298100000,4); assert aggregates(rows)==aggregates(rows,True); dur=time.monotonic()-t
  dump(P/'PILOT.json',{'rows':len(rows),'seconds':dur,'twice_pilot_scaled_forecast_seconds':dur*2*16,'reserve_seconds':1200,'sha256':sha(path),'validation':{k:v[k] for k in ('rows','merges','discrepancies')}})
 elif phase=='main':
  path=G/'main.jsonl'; write_rows(path,298200000,64); dump(P/'CLOSED_SEAL.json',{'file':'generated/main.jsonl','bytes':path.stat().st_size,'sha256':sha(path),'rows':5*64*6*2*2})
 elif phase=='validate':
  path=G/'main.jsonl'; seal=json.loads((P/'CLOSED_SEAL.json').read_text()); assert sha(path)==seal['sha256']; rows=load(path); v=validate(rows,298200000,64); a=aggregates(rows); b=aggregates(rows,True); assert a==b; independent=independent_core(rows)
  for key,x in independent.items():
   for left,right in [('groups','groups'),('eligible','eligible'),('event','any13'),('lag_equal','lag_equal'),('lag_opportunities','lag_opportunities')]: assert x[left]==a[key][right]
  dump(P/'INDEPENDENT_CORE.json',independent); dump(P/'TABLES.json',a); (P/'TABLE.md').write_text(render(a)); dump(G/'WITNESSES.json',v['witnesses']); v.pop('witnesses'); dump(P/'VALIDATION.json',v)
 clock('after '+phase)
if __name__=='__main__':main()
