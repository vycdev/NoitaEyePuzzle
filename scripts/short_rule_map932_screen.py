"""Frozen serial synthetic screen; all task outputs are owned by step932."""
from short_rule_map932_common import *
from short_rule_map932_reference import expand
from short_rule_map932_physical import rebuild_key,physical_encrypt
import gzip,urllib.request

class Hit(C.Structure):
 _fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
FIELDS=['i','j','s','t','u','v','d','n','rich','literal']
def build():
 clock('stage2_build_before');t=time.monotonic()
 for name in ['counter','independent']:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/f'scripts/short_rule_map932_{name}.cpp'),'-o',str(G/f'{name}.dylib')],check=True)
 charge('stage2_build',time.monotonic()-t);clock('stage2_build_complete')
class Counter:
 def __init__(self):
  self.lib=C.CDLL(str(G/'counter.dylib'));self.lib.discover.argtypes=[C.c_void_p,C.c_void_p,C.c_int];self.lib.self932.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
  self.lib.encode932.argtypes=[C.c_void_p,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
 def encode(self,pt,k):
  A=len(k['read']);d=(C.c_int*83)(*k['deck']);r=(C.c_int*A)(*k['read']);a=(C.c_int*(A*83))(*sum(k['actions'],[]));s=(C.c_int*83)(*k['S']);out=[]
  for body in pt:
   p=(C.c_int*len(body))(*body);q=(C.c_int*len(body))();self.lib.encode932(p,len(body),d,r,a,A,q);out.append(list(q))
  return out
 def count(self,ct,selfmode=False):
  a=(C.c_int*1027)(*sum(ct,[]));h=(Hit*4096)();n=(self.lib.self932 if selfmode else self.lib.discover)(a,h,4096);assert n>=0,'COUNTER_CAP'
  return [{f:int(getattr(x,f))for f in FIELDS}for x in h[:n]]

def partition(a,b):
 f={};inv={}
 for x,y in zip(a,b):
  if x in f and f[x]!=y or y in inv and inv[y]!=x:return False
  f[x]=y;inv[y]=x
 return True
def groups(pad,headers=True):
 parent=list(range(1027))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):
  a,b=find(x),find(y)
  if a!=b:parent[max(a,b)]=min(a,b)
 if headers:
  for i,j,n in TREE:
   for z in range(n):join(OFF[i]+z,OFF[j]+z)
 for h in form()['passages']:
  for z in range(-pad,h['length']):join(OFF[h['i']]+h['start']+z,OFF[h['j']]+h['other_start']+z)
 g=collections.defaultdict(list)
 for z in range(1027):g[find(z)].append(z)
 return list(g.values())
def project(pt,pad):
 flat=sum(pt,[]);out=flat[:]
 for g in groups(pad):
  for z in g:out[z]=flat[g[0]]
 return split(out)
BOOKS={27:35,30:11940};BOOKCACHE={}
def provision():
 clock('stage2_sources_before');rows=[]
 forbidden={1661,219,74,120,13663,10863,76,36190,45046,161,1342,46,145,55,280,829}
 assert not set(BOOKS.values())&forbidden
 for A,bid in BOOKS.items():
  p=G/f'books/pg{bid}.txt';url=f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt'
  if not p.exists():p.write_bytes(urllib.request.urlopen(url,timeout=60).read())
  raw=p.read_text(encoding='utf-8-sig');s=re.search(r'\*\*\* START OF .*?\*\*\*',raw);e=re.search(r'\*\*\* END OF .*?\*\*\*',raw);assert s and e
  title=re.search(r'^Title:\s*(.*)',raw,re.M);text=normalize(raw[s.end():e.start()],A);out=G/f'books/text{bid}.txt';out.write_text(text)
  rows.append(dict(A=A,book=bid,title=title.group(1)if title else None,url=url,raw_sha256=sha(p),normalized_sha256=sha(out),characters=len(text),disjoint_918_923_926=True))
 write(R/'BOOKS.json',rows);clock('stage2_sources_complete',books=len(rows))
def book(A):
 if A not in BOOKCACHE:
  text=(G/f'books/text{BOOKS[A]}.txt').read_text();BOOKCACHE[A]=(text,[i for i,c in enumerate(text)if i==0 or text[i-1]==' '])
 return BOOKCACHE[A]
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def source(A,seed):
 text,starts=book(A);rng=random.Random(seed);abc=alphabet(A);out=['']*9
 def grow(node,start,exclude=()):
  if isinstance(node,int):ids=[node];end=L[node];children=[]
  else:ids,end,children=node
  for attempt in range(1000):
   pos=rng.choice(starts)
   if pos+end-start<len(text)and abc.index(text[pos])not in exclude:break
  else:raise ValueError('WORD_WINDOW_EXHAUSTED')
  piece=text[pos:pos+end-start]
  for b in ids:out[b]+=piece
  seen=[]
  for child in children:seen.append(grow(child,end,seen))
  return abc.index(piece[0])
 grow(TOPO,0);pt=[[abc.index(c)for c in body]for body in out]
 assert all(pt[i][:n]==pt[j][:n]and pt[i][n]!=pt[j][n]for i,j,n in TREE)
 return pt

def mapmetrics(hits):
 parent=list(range(1027))
 def find(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 intervals=collections.defaultdict(list)
 for h in hits:
  intervals[h['i'],h['j'],h['d']].append((h['s'],h['t']))
  for z in range(h['n']):
   a,b=find(OFF[h['i']]+h['s']+z),find(OFF[h['j']]+h['u']+z);parent[b]=a
 M=0
 for spans in intervals.values():
  last=-1
  for lo,hi in sorted(spans):
   if lo>=last:M+=1
   last=max(last,hi)
 g=collections.defaultdict(list)
 for z in range(1027):g[find(z)].append(z)
 ng=[v for v in g.values()if len(v)>1];body=lambda x:next(i for i in range(9)if OFF[i]<=x<OFF[i]+L[i])
 usedb={body(z)for v in ng for z in v};conf=all({body(z)for z in v}<={0,1,2}or{body(z)for z in v}<={4,6,7,8}for v in ng)
 Rn=sum(map(len,ng));Jn=len(ng);largest=max(map(len,ng),default=1);unused=9-len(usedb)
 return dict(M=M,R=Rn,J=Jn,largest=largest,unused=unused,confined=conf,MAPW=M>=12 and 327<=Rn<=399 and 100<=Jn<=122 and largest<=5 and unused>=2 and conf)
def covered(hits,h,length=None):
 n=h['length']if length is None else length
 return any(x['i']==h['i']and x['j']==h['j']and x['d']==h['offset']and x['n']>=25 and x['d']!=0 and min(x['t'],h['start']+n)-max(x['s'],h['start'])>=25 for x in hits)
def summary(ct,pt,hits,selfhits):
 qual=[h for h in hits if h['n']>=25 and h['d']!=0];selfqual=[h for h in selfhits if h['n']>=25]
 equal=0
 for h in qual:
  assert partition(ct[h['i']][h['s']:h['t']],ct[h['j']][h['u']:h['v']])
  equal+=pt[h['i']][h['s']:h['t']]==pt[h['j']][h['u']:h['v']]
 return dict(raw_hits=len(hits),qualifying=len(qual),self_qualifying=len(selfqual),equal_plaintext_hits=equal,different_plaintext_hits=len(qual)-equal,lengths=dict(collections.Counter(h['n']for h in qual)),target_flags=[covered(hits,h)for h in form()['passages']],same_body_flags=[covered(selfhits,h)for h in form()['same_body']],adjacent_doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),**mapmetrics(hits))
def make_record(counter,rule,A,index,arm,pt,k,probe=None):
 ct=counter.encode(pt,k);hits=counter.count(ct);selfhits=counter.count(ct,True);s=summary(ct,pt,hits,selfhits)
 if probe is not None:
  hs=selfhits if probe['i']==probe['j']else hits;s['probe_discovered']=covered(hs,probe,30)
  a=ct[probe['i']][probe['start']+3:probe['start']+30];b=ct[probe['j']][probe['other_start']+3:probe['other_start']+30];s['guaranteed_tail']=partition(a,b);assert s['guaranteed_tail']
 if arm=='JOINT_PAD':
  s['exact_relations']=[partition(ct[h['i']][h['start']:h['end']],ct[h['j']][h['other_start']:h['other_end']])for h in form()['passages']];assert all(s['exact_relations'])
 assert s['adjacent_doubles']==0
 return dict(rule=rule,A=A,index=index,arm=arm,probe=probe,plaintext=pt,ciphertext=ct,hits=hits,self_hits=selfhits,summary=s)
def run(stage):
 clock('stage2_'+stage+'_before');t=time.monotonic();counter=Counter();n=4 if stage=='pilot'else 32;seedbase=932100000 if stage=='pilot'else 932200000;rows=[];controls=[]
 pinfiles=['MAP_THEORY.md','SCREEN.md'];assert all(sha(R/s)==read(R/'THEORY_FREEZE.json')['files'][s]for s in pinfiles)
 targets=form()['passages']+form()['same_body']
 outpath=G/f'{stage}_packets.jsonl.gz'
 with gzip.open(outpath,'wt',compresslevel=3)as out:
  for ri,rule in enumerate(RULES):
   for A in [27,30]:
    clock('stage2_'+stage+'_'+rule+f'_{A}_before');start=len(rows)
    for i in range(n):
     assert used()+time.monotonic()-t<2400,'NUMERICAL_RESERVE'
     seed=seedbase+ri*100000+A*1000+i;kk=sample(A,seed);k=expand(params(kk,rule));pt=source(A,seed+5000000)
     if i==0:
      ph=rebuild_key(params(kk,rule));assert all(k[x]==ph[x]for x in ph);ct=counter.encode(pt,k);assert ct==encode(pt,k)==physical_encrypt(pt,ph)
      twin={**k,'deck':[(x+1)%83 for x in k['deck']]};c2=counter.encode(pt,twin);assert all(partition(a,b)for a,b in zip(ct,c2))
      assert counter.encode(pt,k)==ct
      controls.append(dict(rule=rule,A=A,native_reference_physical_exact=True,zero_state_offset_isomorph=True,literal_reset_partition=True))
     for arm,p in [('FRESH',pt),('JOINT_RAW',project(pt,0)),('JOINT_PAD',project(pt,3))]:
      rec=make_record(counter,rule,A,i,arm,p,k);out.write(canon(rec)+'\n');rows.append({x:rec[x]for x in ['rule','A','index','arm','probe','summary']})
     for h in targets:
      p=[b[:]for b in pt];segment=pt[h['i']][h['start']:h['start']+30];assert len(segment)==30
      p[h['j']][h['other_start']:h['other_start']+30]=segment;assert list(map(len,p))==L
      rec=make_record(counter,rule,A,i,'SINGLE30',p,k,h);out.write(canon(rec)+'\n');rows.append({x:rec[x]for x in ['rule','A','index','arm','probe','summary']})
    clock('stage2_'+stage+'_'+rule+f'_{A}_complete',packets=len(rows)-start)
 stats={}
 for rule in RULES:
  stats[rule]={}
  for A in [27,30]:
   rr=[r for r in rows if r['rule']==rule and r['A']==A];arms={}
   for arm in ['FRESH','JOINT_RAW','JOINT_PAD','SINGLE30']:
    xs=[r for r in rr if r['arm']==arm];ss=[r['summary']for r in xs];num=sum(sum(s['target_flags'])for s in ss);den=18*len(xs)
    arms[arm]=dict(packets=len(xs),target_successes=num,target_trials=den,target_rate=num/den,qualifying=sum(s['qualifying']for s in ss),different_plaintext_hits=sum(s['different_plaintext_hits']for s in ss),length_histogram=dict(sum((collections.Counter(s['lengths'])for s in ss),collections.Counter())),MAPW_packets=sum(s['MAPW']for s in ss),all18_discovered=sum(all(s['target_flags'])for s in ss),adjacent_doubles=sum(s['adjacent_doubles']for s in ss))
    if arm=='SINGLE30':
     arms[arm]['probe_successes']=sum(s['probe_discovered']for s in ss);arms[arm]['probe_trials']=len(ss);arms[arm]['probe_rate']=arms[arm]['probe_successes']/len(ss);arms[arm]['guaranteed_tails']=sum(s['guaranteed_tail']for s in ss)
     for same in [False,True]:
      xx=[r for r in xs if(r['probe']['i']==r['probe']['j'])==same];arms[arm]['self'if same else'cross']=dict(successes=sum(r['summary']['probe_discovered']for r in xx),trials=len(xx))
   q=arms['JOINT_PAD']['target_rate'];null=arms['FRESH']['target_rate'];pilot_ok=q>null and arms['SINGLE30']['probe_successes']>0
   stats[rule][str(A)]=dict(keys=n,arms=arms,capacity_characters=276/q if q else None,capacity_limit=867,pilot_power=pilot_ok,label='MAP_COMPATIBLE'if q>=276/867 and null<=.01 and pilot_ok else'MAP_RARE',zero_key_upper95=1-.05**(1/n))
 if stage=='pilot':
  assert all(s['pilot_power']for v in stats.values()for s in v.values()),'PILOT_POWER_FAILED'
  write(R/'PILOT.json',dict(stats=stats,controls=controls,packets=len(rows),seconds=time.monotonic()-t,packet_sha256=sha(outpath)))
 else:
  labels={r:'MAP_COMPATIBLE'if all(s['label']=='MAP_COMPATIBLE'for s in v.values())else'MAP_RARE'for r,v in stats.items()}
  write(R/'SCREEN.json',dict(stats=stats,labels=labels,controls=controls,packets=len(rows),seconds=time.monotonic()-t,packet_sha256=sha(outpath),no_eye_access=True,framing='synthetic edited book windows; separate raw/padded joint maps and single30 probes',raw_map_endpoint_match_not_assumed=True))
 write(G/f'{stage}_rows.json',rows);charge('stage2_'+stage,time.monotonic()-t);clock('stage2_'+stage+'_complete',packets=len(rows))
if __name__=='__main__':
 {'build':build,'sources':provision,'pilot':lambda:run('pilot'),'main':lambda:run('main')}[sys.argv[1]]()
