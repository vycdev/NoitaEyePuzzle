#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent exposed-cohort recount; no producer scientific reducers."""
import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','VECLIB_MAXIMUM_THREADS'): os.environ[x]='1'
import collections, itertools, json, pathlib, sys, time, datetime, hashlib
from fractions import Fraction
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030')
BOOKS=[1400,1342,5186,11940,13691,13920,36190,7000,45046]
ARMS=('R_6_3','K0','R_6_3_NULL'); PAIRS=(('R_6_3','K0'),('R_6_3','R_6_3_NULL'))
EXPECTED_LENGTHS=None
BASE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def stamp(stage):
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def put(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lags(seq):
 hit=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(seq,2):
  n=min(len(a),len(b)); p=0
  while p<n and a[p]==b[p]:p+=1
  if not 0<p<n:continue
  for k in range(64):
   t=p+1+k
   if t<n:opp[k]+=1;hit[k]+=int(a[t]==b[t])
 return hit,opp
def lags2(seq):
 events=[(i,j,next((k for k,(x,y) in enumerate(zip(seq[i],seq[j])) if x!=y),None)) for i in range(9) for j in range(i+1,9)]
 return ([sum(int(seq[i][p+1+k]==seq[j][p+1+k]) for i,j,p in events if p is not None and p>0 and p+1+k<min(len(seq[i]),len(seq[j]))) for k in range(64)], [sum(1 for i,j,p in events if p is not None and p>0 and p+1+k<min(len(seq[i]),len(seq[j]))) for k in range(64)])
def graph(seq,H):
 maps=[dict(h['arrows']) for h in H]; standard=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) in BASE for h in H]
 offsets=collections.defaultdict(set); edges=[]; nc=0
 for n,h in enumerate(H):
  f=maps[n];offsets[(h['i'],h['j'])].add(h['offset'])
  for j in range(n):
   if standard[n] and standard[j]:continue
   g=maps[j]
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g:nc+=int(f[g[x]]!=g[f[x]])
  edges.append((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*n))
  edges.append((h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*n+1))
 adj=collections.defaultdict(list)
 for e in edges:adj[e[0]].append(e)
 best=bad=0
 for a,b,lo,hi,shift,f,idx in edges:
  for z in adj[b]:
   if z[1]==a:continue
   for q in adj[z[1]]:
    if q[1]!=a or shift+z[4]+q[4]!=0:continue
    start=max(lo,z[2]-shift,q[2]-shift-z[4]); end=min(hi,z[3]-shift,q[3]-shift-z[4]); labels=set(seq[a][start:end]) if start<end else set()
    fails=sum(q[5][z[5][f[x]]]!=x for x in labels);bad+=fails
    if not fails:best=max(best,len(labels))
 closures=0
 def visit(root,at,seen,shift,lo,hi,first,last,depth):
  nonlocal closures
  for e in adj[at]:
   if closures>=69:return
   if e[6]==last^1:continue
   l=max(lo,e[2]-shift);r=min(hi,e[3]-shift)
   if l>=r:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift+e[4],l,r,first,e[6],depth+1)
 for root in range(9):
  for e in adj[root]:
   if e[1]>root and closures<69:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
 return {'passages':len(H),'extras':sum(not x for x in standard),'closures':closures,'closure_status':'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad,'max_offsets':max(map(len,offsets.values()),default=0)}
def measure(p):
 seq=p['S']; hits,opp=lags(seq); gh=graph(seq,p['H']); s2=sum(hits[:32]); denom1=sum(opp[:4]);denom2=sum(opp[4:8]); doubles=sum(sum(a==b for a,b in zip(s,s[1:])) for s in seq)
 joint=(gh['passages']>=18 and gh['extras']>=13 and gh['closures']>=69 and gh['closure_status']!='UNKNOWN' and gh['noncommuting']>=119 and gh['triangle_agreements']>=25 and gh['triangle_failures']==0)
 corner=None if not denom1 or not denom2 else (joint and doubles==0 and 45<=s2<=95 and sum(hits[:4])*144<=6*denom1 and sum(hits[4:8])*144>=8*denom2)
 return dict(id=p['id'],trial=p['trial'],language=p['language'],book=BOOKS[p['trial']%9],J5=joint,C5=corner,S2=s2,lag_hits=hits,lag_opportunities=opp,doubles=doubles,**gh)
def summary(rows,deleted=None):
 rs=[r for r in rows if r['book']!=deleted]; groups=collections.defaultdict(dict)
 for r in rs:
  if r['id'] in groups[r['trial']]:raise ValueError('duplicate arm')
  groups[r['trial']][r['id']]=r
 if not groups:return {'status':'EMPTY'}
 if any(set(g)!=set(ARMS) for g in groups.values()):return {'status':'MISSING'}
 if any(r['C5'] is None for g in groups.values() for r in g.values()):return {'status':'UNDEFINED'}
 by=collections.defaultdict(list)
 for t,g in groups.items():
  one=g[ARMS[0]]
  if any((r['trial'],r['book'],r['language'])!=(t,one['book'],one['language']) for r in g.values()):raise ValueError('pair mismatch')
  by[one['language'],one['book']].append(g)
 if {x[0] for x in by} != {'en','fi'}:return {'status':'MISSING_LANGUAGE'}
 counts={l:sum(k[0]==l for k in by) for l in ('en','fi')};out={'status':'SUCCESS','n':len(groups),'weight_sum':str(sum((Fraction(1,2*counts[l]*len(gs))*len(gs) for (l,b),gs in by.items()),Fraction())),'books':{},'contrasts':{}}
 for (l,b),gs in sorted(by.items()):
  w=Fraction(1,2*counts[l]*len(gs)); d={'language':l,'n':len(gs),'weight_each':str(w),'weight_sum':str(w*len(gs)),'arms':{a:{'C5':sum(g[a]['C5'] for g in gs),'J5':sum(g[a]['J5'] for g in gs),'S2_sum':sum(g[a]['S2'] for g in gs)} for a in ARMS},'paired':{}}
  for a,c in PAIRS:
   d['paired'][c]={str(x)+str(y):sum(g[a]['C5']==x and g[c]['C5']==y for g in gs) for x in (0,1) for y in (0,1)}
  out['books'][str(b)]=d
 for a,c in PAIRS:
  allocation=Fraction(sum(int(g[a]['C5'])-int(g[c]['C5']) for g in groups.values()),len(groups)); equal=sum((Fraction(sum(int(g[a]['C5'])-int(g[c]['C5']) for g in gs),2*counts[l]*len(gs)) for (l,b),gs in by.items()),Fraction())
  out['contrasts'][c]={'allocation':str(allocation),'equal_book':str(equal)}
 return out
def writer(rows,dest,status=None):
 # This same production writer owns fixtures, pilot and full output.
 dest.mkdir(parents=True,exist_ok=True)
 s={'status':status} if status else summary(rows)
 if s['status']=='SUCCESS':
  s['deletions']={str(b):summary(rows,b) for b in sorted({r['book'] for r in rows})}
  s['languages']={}
  for lang in ('en','fi'):
   bs=[v for v in s['books'].values() if v['language']==lang];n=sum(v['n'] for v in bs)
   s['languages'][lang]={'n':n,'arms':{a:{k:sum(v['arms'][a][k] for v in bs) for k in ('C5','J5','S2_sum')} for a in ARMS},'paired':{ref:{k:sum(v['paired'][ref][k] for v in bs) for k in ('00','01','10','11')} for ref in ARMS[1:]}}
 put(dest/'tables.json',s)
 md='# Census table\n\nStatus: '+s['status']+'\n'
 if s['status']=='SUCCESS':
  md+='\n| Reference | Allocation | Equal book |\n|---|---:|---:|\n'
  for ref in ARMS[1:]:md+=f"| {ref} | {s['contrasts'][ref]['allocation']} | {s['contrasts'][ref]['equal_book']} |\n"
  md+='\nC5/J5/S2 sums are ordered R_6_3, K0, R_6_3_NULL. Paired outcomes are 00/01/10/11.\n\n| Book | Language | n | C5 | J5 | S2 sum | vs K0 | vs null | Weight per block |\n|---:|---|---:|---|---|---|---|---|---|\n'
  for b,v in s['books'].items():
   metrics=['/'.join(str(v['arms'][a][k]) for a in ARMS) for k in ('C5','J5','S2_sum')];pairs=['/'.join(str(v['paired'][ref][k]) for k in ('00','01','10','11')) for ref in ARMS[1:]]
   md+=f"| {b} | {v['language']} | {v['n']} | {' | '.join(metrics+pairs)} | {v['weight_each']} |\n"
  md+='\n| Deleted book | Retained n | Weight sum | K0 allocation / equal book | Null allocation / equal book |\n|---:|---:|---:|---|---|\n'
  for b,v in s['deletions'].items():
   if v['status']!='SUCCESS':md+=f"| {b} | — | — | {v['status']} | {v['status']} |\n";continue
   a=v['contrasts']['K0'];n=v['contrasts']['R_6_3_NULL'];md+=f"| {b} | {v['n']} | {v['weight_sum']} | {a['allocation']} / {a['equal_book']} | {n['allocation']} / {n['equal_book']} |\n"
 (dest/'table.md').write_text(md);return s
def fixture():
 # Independent arithmetic: A has four +1s, B has one -1, C has one 0;
 # language allocation 3:1, so allocation=1/2, equal-book=0.
 # deleting A produces -1/2, and deleting B produces +1/2.
 def block(t,l,b,a,c,n):return [dict(trial=t,language=l,book=b,id=k,C5=v,J5=v,S2=60) for k,v in zip(ARMS,(a,c,n))]
 r=[]
 for i in range(4):r+=block(i,'en',1400,1,0,i%2)
 r+=block(4,'en',1342,0,1,0);r+=block(5,'fi',11940,1,1,1)
 z=writer(r,G/'fixtures/success');assert z['contrasts']['K0']=={'allocation':'1/2','equal_book':'0'}
 assert z['deletions']['1400']['contrasts']['K0']['equal_book']=='-1/2'
 assert z['deletions']['1342']['contrasts']['K0']['equal_book']=='1/2'
 assert writer([],G/'fixtures/empty')['status']=='EMPTY';assert writer(r[:-1],G/'fixtures/missing')['status']=='MISSING'
 assert measure({'id':'R_6_3','trial':0,'language':'en','S':[[] for _ in range(9)],'H':[]})['C5'] is None
 u=[dict(x) for x in r];u[0]['C5']=None;assert writer(u,G/'fixtures/undefined')['status']=='UNDEFINED'
 assert writer(r,G/'fixtures/failed',status='FAILED_CONTROL')['status']=='FAILED_CONTROL';assert writer(r,G/'fixtures/budget',status='BUDGET')['status']=='BUDGET'
 # book-only shift: one EN book has d=1, every other book zero.
 q=[]
 for i in range(4):q+=block(i,'en',1400,1,0,0)
 q+=block(4,'en',1342,0,0,0);q+=block(5,'fi',11940,0,0,0); zz=writer(q,G/'fixtures/book_only')
 assert zz['contrasts']['K0']=={'allocation':'2/3','equal_book':'1/4'} and zz['deletions']['1400']['contrasts']['K0']['equal_book']=='0'
 assert zz['weight_sum']=='1' and all(v['weight_sum']=='1' if v['status']=='SUCCESS' else v['status']=='MISSING_LANGUAGE' for v in zz['deletions'].values())
 return {'fixture':'PASS','arithmetic':'independently enumerated 4 positive, 1 negative, 1 zero; deletion changes language book count','writer_branches':['SUCCESS','EMPTY','MISSING','FAILED_CONTROL','BUDGET']}
if __name__=='__main__':
 stamp('controls_before');put(D/'CONTROLS.json',fixture());stamp('controls_checkpoint')

def nullcheck(q,p):
 P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
 for i,(child,parent) in enumerate(zip(q['S'],p['S'])):
  stops=[]
  for j,other in enumerate(p['S']):
   if i==j:continue
   stop=next((k for k,(x,y) in enumerate(zip(parent,other)) if x!=y),min(len(parent),len(other)));stops.append(stop)
  assert child[:max(stops)+1]==parent[:max(stops)+1]
  assert collections.Counter(child)==collections.Counter(parent)
  assert all(x!=y for x,y in zip(child,child[1:]))
 for h in p['H']:
  for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):
   assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
def physical(p):
 sys.path.insert(0,str(ROOT/'reused611'))
 from second599 import verify
 return verify(p)
def load():
 jobs=json.load(open(ROOT/'generated/confirmation/jobs.json')); assert len(jobs)==2048
 expected=collections.Counter((j['trial'],j['id']) for j in jobs);assert len(expected)==2048 and all(v==1 for v in expected.values())
 tids=sorted({j['trial'] for j in jobs});assert len(tids)==512 and collections.Counter('en' if t%9<3 else 'fi' for t in tids)=={'en':256,'fi':256}
 packets={};lens=(98,102,117,101,136,123,118,119,113)
 for line in open(ROOT/'generated/confirmation/packets.jsonl'):
  p=json.loads(line);t=p['trial'];id=p['id'];assert p['stage']=='confirmation' and (t,id.removesuffix('_NULL')) in expected
  assert (t,id) not in packets and tuple(map(len,p['S']))==lens and len(p['S'])==9
  assert p['language']==('en' if t%9<3 else 'fi') and p['book']['id']==BOOKS[t%9] and p['book']['language']==p['language'];packets[t,id]=p
 assert len(packets)==4096
 for t in tids:
  originals=[packets[t,a] for a in ('K0','LF4_TC6','QT_TC6_3','R_6_3')];q=originals[0]
  for p in originals:
   assert p['source_hash']==q['source_hash'] and p['pt']==q['pt'] and p['key']['deck']==q['key']['deck'] and p['language']==q['language']
   assert hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest()==p['source_hash']
   assert hashlib.sha256(json.dumps(p['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest()==p['key_hash']
   assert tuple(map(len,p['pt']))==lens
  for a in ('K0','LF4_TC6','QT_TC6_3','R_6_3'):
   p=packets[t,a];n=packets[t,a+'_NULL'];assert n['parent_id']==a and n['control'] and n['source_hash']==p['source_hash'] and n['book']==p['book']
 return tids,packets

def sensitivity():
 def block(t,l,b,a,c,n):return [dict(trial=t,language=l,book=b,id=k,C5=v,J5=v,S2=60) for k,v in zip(ARMS,(a,c,n))]
 # Four paired states plus unequal strata, with the EN 1400 book alone shifted.
 rs=[]
 for t in range(256):
  l='en' if t<128 else 'fi'; b=1400 if t<96 else 1342 if t<128 else 11940 if t<192 else 13691
  a,c=(1,0) if b==1400 else ((0,0),(0,1),(1,1))[t%3] if l=='en' else ((0,0),(1,1))[t%2];rs+=block(t,l,b,a,c,0)
 # duplicate complete table to 512, retaining pair structure
 rs+= [dict(r,trial=r['trial']+256) for r in rs]
 z=writer(rs,G/'fixtures/shape512'); reread=json.loads((G/'fixtures/shape512/tables.json').read_text());assert z==reread and z['n']==512
 assert Fraction(z['contrasts']['K0']['equal_book'])>0 and Fraction(z['deletions']['1400']['contrasts']['K0']['equal_book'])<0
 # Actual deliberately faulty calculations and fixtures.
 g=collections.defaultdict(dict)
 for r in rs:g[r['trial']][r['id']]=r
 correct=Fraction(z['contrasts']['K0']['equal_book']); perbook=z['books']; wrong_book=Fraction(sum(int(v['arms']['R_6_3']['C5'])-int(v['arms']['K0']['C5']) for v in perbook.values()),512)
 wrong_pair=sum(int(g[t]['R_6_3']['C5'])-int(g[(t+1)%512]['K0']['C5']) for t in g if g[t]['R_6_3']['C5'] or g[(t+1)%512]['K0']['C5'])
 correct_out=collections.Counter((g[t]['R_6_3']['C5'],g[t]['K0']['C5']) for t in g)
 bad_out=collections.Counter((g[t]['R_6_3']['C5'],g[(t+1)%512]['K0']['C5']) for t in g)
 misassigned=[dict(r,book=1342) if r['trial']==0 else dict(r) for r in rs]
 wrong_id=Fraction(summary(misassigned)['contrasts']['K0']['equal_book'])
 assert wrong_id!=correct and wrong_book!=correct and correct_out!=bad_out
 assert set(correct_out)=={(0,0),(0,1),(1,0),(1,1)}
 wrong_conditional=Fraction(correct_out[(1,0)]-correct_out[(0,1)],correct_out[(1,0)]+correct_out[(0,1)])
 assert wrong_conditional!=Fraction(z['contrasts']['K0']['allocation'])
 wrong_deletion=sum(Fraction(v['paired']['K0']['10']-v['paired']['K0']['01'],2*(2 if v['language']=='en' else 2)*v['n']) for b,v in perbook.items() if b!='1400')
 assert wrong_deletion!=Fraction(z['deletions']['1400']['contrasts']['K0']['equal_book'])
 assert sum(Fraction(1,2*2*v['n'])*v['n'] for b,v in perbook.items() if b!='1400')!=1
 return {'status':'PASS','blocks':512,'serializer':'production writer + JSON parse','faulty_reducers_rejected':['book assignment','pairing','conditional denominator','deletion normalization','weight normalization'],'correct_paired_outcomes':dict((str(k),v) for k,v in correct_out.items())}

def discover(S):
 cuts=[]
 for i,a in enumerate(S):
  cut=0
  for b in S[:i]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
   cut=max(cut,k)
  cuts.append(cut)
 found=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=S[i],S[j]
   for off in range(1-len(a),len(b)):
    begin=max(cuts[i],cuts[j]-off,0,-off);end=min(len(a),len(b)-off)
    if end-begin<24:continue
    previous=-1
    for start in range(begin,end):
     forward={};backward={};equal=0;pos=start
     while pos<end:
      x,y=a[pos],b[pos+off]
      if (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):break
      forward[x]=y;backward[y]=x;equal+=x==y;pos+=1
     length=pos-start
     if pos!=previous and length>=24 and equal*4<=length and length-len(forward)>=3:
      found.append(dict(i=i,j=j,start=start,end=pos,other_start=start+off,other_end=pos+off,offset=off,length=length,strength=length-len(forward),distinct=len(forward),literal_equalities=equal,arrows=[list(kv) for kv in sorted(forward.items())]))
     previous=pos
 return found

def bootstrap(rows,seed=64720261030,nrep=5000):
 import numpy as np
 rng=np.random.default_rng(seed);group=collections.defaultdict(dict)
 for r in rows:group[r['trial']][r['id']]=r
 by=collections.defaultdict(list)
 for t,g in sorted(group.items()):
  if set(g)!=set(ARMS):raise ValueError('missing arm')
  a=g[ARMS[0]];by[(a['language'],a['book'])].append([int(a['C5'])-int(g[c]['C5']) for c in ARMS[1:]])
 samples={}
 for key,vs in sorted(by.items()):
  a=np.array(vs,dtype='int16'); samples[key]=a[rng.integers(0,len(a),size=(nrep,len(a)))].sum(axis=1)
 out={}
 for drop in [None]+sorted({b for l,b in by}):
  keys=[x for x in by if x[1]!=drop];B={l:sum(k[0]==l for k in keys) for l in ('en','fi')}
  if not all(B.values()):out[str(drop)]=None;continue
  N=sum(len(by[k]) for k in keys);arr=sum((samples[k] for k in keys))/N
  eq=sum((samples[k]/(2*B[k[0]]*len(by[k])) for k in keys))
  out[str(drop)]={c:{'allocation':[float(x) for x in np.quantile(arr[:,i],[.025,.975])], 'equal_book':[float(x) for x in np.quantile(eq[:,i],[.025,.975])]} for i,c in enumerate(ARMS[1:])}
 return {'seed':seed,'resamples':nrep,'sampling':'whole matched blocks within trial-derived books; fixed quotas','intervals':out}
