import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json, pathlib, hashlib, collections, itertools, random, time, datetime, sys, subprocess
P=pathlib.Path(__file__).resolve().parent; R=P.parent.parent; G=P/'generated'; OLD=R/'results/dice24_five_six_floor_fresh_20261030'; EX=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030/generated'); START=1793353874
sys.path.insert(0,str(OLD)); from physical616 import verify
ARMS=('DICE24','DICE24_NULL','K0','K0_NULL'); LENS=[98,102,117,101,136,123,118,119,113]
def save(p,x): p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def clock(stage):
 t=time.time(); r={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':round(t-START,2)}; print(r,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 if t-START>=10800: raise TimeoutError(stage)
def lines(p):return [json.loads(s) for s in p.read_text().splitlines()]
def sha(p):
 b=p.read_bytes();return len(b),hashlib.sha256(b).hexdigest()
def auth():
 man=json.loads((OLD/'GENERATED_MANIFEST.json').read_text()); names=['main.jobs.json','main.jsonl','main_audit.input.json','main_audit.discovery.json','main.log','main.jsonl.IO.json','archived.json','archived_discovery.json']; pins={}
 for n in names:
  e=next(x for x in man['files'] if x['path']=='generated/'+n); got=sha(EX/n);assert got==(e['bytes'],e['sha256']);pins[n]=list(got)
 for n in ('FREEZE.json','ROWS.json','GENERATED_MANIFEST.json','PIPELINE_INPUT_CLOSURE.json','REPRODUCE.md'):
  pins['committed/'+n]=list(sha(OLD/n))
 for e in json.loads((OLD/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']:
  assert sha(R/e['path'])==(e['bytes'],e['sha256']),e['path']
 jobs=json.loads((EX/'main.jobs.json').read_text()); q=lines(EX/'main.jsonl'); rows=json.loads((OLD/'ROWS.json').read_text());
 expected=[(t,a) for l in ('en','fi') for t in [i for i in range(616100000,616101000) if (i%9<3)==(l=='en')][:64] for a in ('K0','DICE24')];assert len(jobs)==len(expected)==len(set(expected)) and {(x['trial'],x['id']) for x in jobs}==set(expected) and all(x['stage']=='main' for x in jobs)
 want={(t,a+s) for t,a in expected for s in ('','_NULL')}; by={(x['trial'],x['id']):x for x in q};br={(x['trial'],x['id']):x for x in rows};assert len(q)==len(by)==len(rows)==len(br)==512 and set(by)==set(br)==want
 groups=collections.Counter(); books={}
 for t in sorted(set(x[0] for x in expected)):
  v=[by[t,a] for a in ARMS]; lang='en' if t%9<3 else 'fi';assert all(x['stage']=='main' and x['language']==lang and x['book']==v[0]['book'] and x['source_hash']==v[0]['source_hash'] for x in v);assert v[0]['book']['language']==lang
  assert all(x.get('FAIL') or list(map(len,x['S']))==LENS for x in v);assert all(br[t,a]['language']==lang and (br[t,a].get('FAIL') or br[t,a]['book']==v[0]['book']) for a in ARMS)
  assert v[0]['pt']==v[2]['pt']; h=hashlib.sha256(json.dumps(v[0]['pt'],separators=(',',':')).encode()).hexdigest();assert h==v[0]['source_hash']; groups[lang]+=1;books[str(v[0]['book']['id'])]=books.get(str(v[0]['book']['id']),0)+1
 assert groups=={'en':64,'fi':64} and len(books)==9
 save(P/'AUTH.json',{'status':'PASS','pins':pins,'closure_files_checked':len(json.loads((OLD/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']),'jobs':len(jobs),'carriers':len(q),'language_blocks':groups,'book_blocks':books,'identity_rule':'packet book metadata, shared source hash and physical plaintext in each job block; no row-order allocation','lengths':LENS})
 return q,by,br,jobs
A={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def recount(q):
 if q.get('FAIL'): return {'FAIL':True}
 S,H=q['S'],q['H']; edges=collections.defaultdict(list); maps=[]; extra=[]; offsets=collections.defaultdict(set)
 for h in H:
  i,j,x,y,n=(h[k] for k in ('i','j','start','other_start','length'));a=S[i][x:x+n];b=S[j][y:y+n];f=dict(zip(a,b)); inv=dict(zip(b,a));assert len(a)==n and all(f[u]==v and inv[v]==u for u,v in zip(a,b)); assert h['end']==x+n and h['other_end']==y+n and h['offset']==y-x and h['arrows']==sorted(map(list,f.items())) and h['distinct']==len(f) and h['strength']==n-len(f)>=3 and h['literal_equalities']==sum(u==v for u,v in zip(a,b)) and h['literal_equalities']*4<=n and n>=24
  m=len(maps);maps.append(f); extra.append((i,j,x,y,n) not in A);offsets[i,j].add(y-x)
  edges[i].append((j,x,x+n,y-x,f,2*m));edges[j].append((i,y,y+n,x-y,inv,2*m+1))
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if extra[i] or extra[j]:
   f,g=maps[i],maps[j]
   for z in f.keys() & g.keys():
    if f[z] in g and g[z] in f and f[g[z]]!=g[f[z]]:nc+=1
 support=conflict=0
 for a in edges:
  for b,l1,h1,d1,f,_ in edges[a]:
   for c,l2,h2,d2,g,_ in edges[b]:
    if c==a:continue
    for dest,l3,h3,d3,k,_ in edges[c]:
     if dest!=a or d1+d2+d3:continue
     lo=max(l1,l2-d1,l3-d1-d2);hi=min(h1,h2-d1,h3-d1-d2)
     if lo>=hi:continue
     vals=[k[g[f[z]]]==z for z in set(S[a][lo:hi])];conflict+=vals.count(False)
     if all(vals):support=max(support,len(vals))
 found=nodes=0;unknown=False
 def walk(root,at,seen,shift,lo,hi,first,prev,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for b,l,h,d,f,e in edges[at]:
   if e==(prev^1):continue
   ll=max(lo,l-shift);hh=min(hi,h-shift)
   if ll>=hh:continue
   if b==root:
    if depth+1<=8 and shift+d==0 and first<(e^1):found+=1
   elif depth+1<8 and b>root and b not in seen:walk(root,b,seen|{b},shift+d,ll,hh,first,e,depth+1)
   if found>=70 or unknown:return
 for root in range(len(S)):
  for b,l,h,d,f,e in edges[root]:
   if b>root:walk(root,b,{root,b},d,l,h,e,e,1)
   if found>=70 or unknown:break
  if found>=70 or unknown:break
 hit=[0]*64;opp=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b)); p=0
  while p<n and a[p]==b[p]:p+=1
  if not p or p==n:continue
  for lag in range(1,65):
   j=p+lag
   if j<n:opp[lag-1]+=1;hit[lag-1]+=a[j]==b[j]
 bins=[(0,4),(4,8),(8,16),(16,32),(32,64)];counts=[sum(hit[a:b]) for a,b in bins];opps=[sum(opp[a:b]) for a,b in bins];rates=[x/y if y else None for x,y in zip(counts,opps)];s2=sum(hit[:32]);maxoff=max((len(v) for v in offsets.values()),default=0)
 valid=not unknown and len(H)>=18 and sum(extra)>=13 and found>=69 and nc>=119 and support>=25 and conflict==0
 corner=valid and 45<=s2<=95 and rates[0] is not None and rates[1] is not None and counts[0]*144<=6*opps[0] and counts[1]*144>=8*opps[1]
 return dict(passages=len(H),extras=sum(extra),closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT',noncommuting=nc,triangle_agreements=support,triangle_failures=conflict,max_offsets=maxoff,pair_offsets={f'{i},{j}':sorted(v) for (i,j),v in offsets.items()},S2=s2,counts=counts,opportunities=opps,occupancy=rates,E8=sum(hit[:8])/s2 if s2 else None,J5=valid,J6=valid and maxoff>=4,C5=corner,C6=corner and maxoff>=4)
def nullcheck(q,p):
 r=q['null_receipt'];P=r['P'];assert sorted(P)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=x<=100000 for x in r['attempts'])
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]));opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
 for h in p['H']:
  for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][x:x+h['length']]==[P[v] for v in p['S'][i][x:x+h['length']]]
def runrows(q,by,base):
 out=[];chars=0
 for x in q:
  if not x.get('FAIL'):
   if x['control']:nullcheck(x,by[x['trial'],x['parent_id']])
   else:chars+=verify(x)
  z=recount(x);old=base[x['trial'],x['id']];assert all(old.get(k)==v for k,v in z.items()),(x['trial'],x['id'],[(k,v,old.get(k)) for k,v in z.items() if old.get(k)!=v]);out.append({'trial':x['trial'],'id':x['id'],'book':x['book'],'language':x['language'],**z})
 return out,chars
def blocks(rows):
 d={}
 for x in rows:
  t=x['trial'];b=d.setdefault(t,{'book':str(x['book']['id']),'language':x['language'],'arms':{}});assert b['book']==str(x['book']['id']) and b['language']==x['language'] and x['id'] not in b['arms'];b['arms'][x['id']]=None if x.get('FAIL') else int(x['C5'])
 return list(d.values())
def calc(bs,a='DICE24',b='DICE24_NULL',exclude=None):
 bs=[x for x in bs if x['book']!=exclude]; per=collections.defaultdict(list)
 for x in bs:per[(x['language'],x['book'])].append(x)
 n=len(bs);lo=hi=0; counts=collections.Counter();by={}
 for (lang,book),xs in sorted(per.items()):
  vals=[]
  for x in xs:
   u=x['arms'].get(a);v=x['arms'].get(b)
   if u is None or v is None:counts['undefined']+=1;lo+=(u if u is not None else 0)-(v if v is not None else 1);hi+=(u if u is not None else 1)-(v if v is not None else 0);vals.append(None)
   else: counts[str(u)+str(v)]+=1;lo+=u-v;hi+=u-v;vals.append(u-v)
  by[book]={'language':lang,'n':len(xs),'net':sum(v for v in vals if v is not None),'undefined':vals.count(None),'difference':sum(v for v in vals if v is not None)/len(vals) if None not in vals else None}
 langs={l:[v for v in by.values() if v['language']==l] for l in ('en','fi')}
 weighted=sum(sum(v['difference'] for v in langs[l])/len(langs[l]) for l in langs)/2 if all(langs[l] and all(v['difference'] is not None for v in langs[l]) for l in langs) else None
 return {'n':n,'outcomes':dict(counts),'bounds':[lo/n,hi/n] if n else None,'mixture':lo/n if n and lo==hi else None,'equal_book_language_half':weighted,'books':by}
def tables(bs,B=5000):
 books=sorted({x['book'] for x in bs});out={}
 for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
  key=a+'-'+b;full=calc(bs,a,b);delete={k:calc(bs,a,b,k) for k in books};langs={l:calc([x for x in bs if x['language']==l],a,b) for l in ('en','fi')};rng=random.Random(636030); groups={k:[x for x in bs if x['book']==k] for k in books};res={k:[] for k in ['full']+books};undef=collections.Counter()
  for _ in range(B):
   sample=[rng.choice(xs) for xs in groups.values() for _ in xs]
   for k in res:
    z=calc(sample,a,b,None if k=='full' else k)
    if z['mixture'] is None or z['equal_book_language_half'] is None:undef[k]+=1
    else:res[k].append((z['mixture'],z['equal_book_language_half']))
  intervals={}
  for k,v in res.items():
   intervals[k]=[[sorted(z[i] for z in v)[int((len(v)-1)*p)] for p in (.025,.975)] for i in (0,1)] if v else None
  out[key]={'full':full,'language':langs,'deletions':delete,'intervals':intervals,'undefined_resamples':dict(undef),'B':B}
 return out
def write_report(t,path):
 z=t['DICE24-DICE24_NULL']; f=z['full']; s=['# DICE24 book leverage tables','',f"Full: {f['n']} blocks; mixture {f['mixture']}; equal-book {f['equal_book_language_half']}; paired outcomes {f['outcomes']}.",'','| Book | Language | n | net | mean | delete mixture | delete equal-book |','|---|---|---:|---:|---:|---:|---:|']
 for book,v in f['books'].items():
  d=z['deletions'][book];s.append(f"| {book} | {v['language']} | {v['n']} | {v['net']} | {v['difference']} | {d['mixture']} | {d['equal_book_language_half']} |")
 path.write_text('\n'.join(s)+'\n')
def second_lag(S):
 events=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];end=min(len(a),len(b));common=next((p for p in range(end) if a[p]!=b[p]),end)
   if 0<common<end:
    events.extend((offset,a[common+offset]==b[common+offset]) for offset in range(1,min(64,end-common-1)+1))
 cuts=[(1,4),(5,8),(9,16),(17,32),(33,64)];return [sum(ok for d,ok in events if a<=d<=b) for a,b in cuts],[sum(1 for d,ok in events if a<=d<=b) for a,b in cuts]
def controls():
 def block(i,l,book,a,b):return {'trial':i,'book':book,'language':l,'arms':{'DICE24':a,'DICE24_NULL':b,'K0':0,'K0_NULL':0}}
 # Unequal sizes: all signal lies in book A, and the direct enumeration is 3/6 and (1+0)/2/2 = 1/4.
 x=[block(i,'en','A',1,0) for i in range(3)]+[block(3,'en','B',0,0)]+[block(i,'fi','C',0,0) for i in (4,5)]
 direct=sum(q['arms']['DICE24']-q['arms']['DICE24_NULL'] for q in x)/len(x);equal=((3/3+0/1)/2+(0/2))/2;z=calc(x); assert direct==.5 and equal==.25 and z['mixture']==direct and z['equal_book_language_half']==equal and calc(x,exclude='A')['mixture']==0 and calc(x,exclude='A')['equal_book_language_half']==0
 rev=[{**q,'arms':{**q['arms'],'DICE24':q['arms']['DICE24_NULL'],'DICE24_NULL':q['arms']['DICE24']}} for q in x];assert calc(rev)['mixture']==-.5
 mixed=x+[block(7,'fi','C',0,1)];assert calc(mixed)['outcomes']=={'10':3,'00':3,'01':1}
 missing=[{**x[0],'arms':{'DICE24':1}}]+x[1:];assert calc(missing)['mixture'] is None and calc(missing)['bounds']==[2/6,3/6] and calc([])['bounds'] is None and calc(x,exclude='C')['equal_book_language_half'] is None
 # Run intentionally defective reducers against explicit expected outputs.
 def wrong_row_pair(v):
  left=sorted(q['arms']['DICE24'] for q in v);right=sorted(q['arms']['DICE24_NULL'] for q in v);return collections.Counter(str(a)+str(b) for a,b in zip(left,right))
 p=[block(0,'en','A',1,1),block(1,'en','A',0,0),block(2,'fi','C',1,0),block(3,'fi','C',0,1)];truth=calc(p)['outcomes'];wrong={}
 wrong['row_level_pairing']=dict(wrong_row_pair(p))!=truth
 altered=[{**q,'book':('B' if q['book']=='A' else q['book'])} for q in x];wrong['wrong_book_id']=calc(altered,exclude='A')['mixture']!=0
 wrong['conditional_denominator']=sum(q['arms']['DICE24']-q['arms']['DICE24_NULL'] for q in x)/sum(q['arms']['DICE24']!=q['arms']['DICE24_NULL'] for q in x)!=direct
 wrong['deletion_normalization']=sum(q['arms']['DICE24']-q['arms']['DICE24_NULL'] for q in x if q['book']!='B')/len(x)!=calc(x,exclude='B')['mixture']
 wrong['weight_normalization']=(sum(q['arms']['DICE24']-q['arms']['DICE24_NULL'] for q in x)/len(x))!=equal
 assert all(wrong.values()),wrong
 for rows,name in [(x,'success'),(missing,'failure'),([],'empty')]:
  z=calc(rows);save(G/(name+'_fixture.json'),rows); save(G/(name+'_tables.json'),z);(G/(name+'_report.md')).write_text('# Fixture\n\n'+json.dumps(z,sort_keys=True)+'\n');assert json.loads((G/(name+'_fixture.json')).read_text())==rows
 archive=json.loads((EX/'archived.json').read_text());dis=json.loads((EX/'archived_discovery.json').read_text());assert all(a['H']==b['H'] for a,b in zip(archive,dis));by={(q['trial'],q['id']):q for q in archive}; rr=[];chars=0
 for q in archive:
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']])
  else:chars+=verify(q)
  v=recount(q);rr.append({'trial':q['trial'],'id':q['id'],'book':q['book'],'language':q['language'],**v})
 saved=[q for q in lines(EX/'main.jsonl') if q['trial'] in (616100005,616100015,616100009,616100010)]; sb={(q['trial'],q['id']):q for q in saved}; prior={(q['trial'],q['id']):q for q in json.loads((OLD/'ROWS.json').read_text())}; sr,sc=runrows(saved,sb,prior);chars+=sc;assert any(x['C5'] for x in sr) and any(not x['C5'] for x in sr); save(G/'archived_recount.json',rr);save(G/'saved_fixture_rows.json',sr);a=tables(blocks(sr),B=10);save(G/'archived_tables.json',a);write_report(a,G/'archived_report.md')
 save(P/'CONTROLS.json',{'status':'PASS','direct_enumeration':{'mixture':direct,'equal_book':equal,'delete_A':0,'reversed':-.5},'wrong_reducers_detected':wrong,'missing_arm_bounds':[2/6,3/6],'zero_denominator':True,'archive_carriers':len(rr),'archive_corners':sum(r['C5'] for r in rr),'saved_fixture_carriers':len(sr),'saved_fixture_corners':sum(r['C5'] for r in sr),'harness_fix':'Older archive has zero C5; added four exposed main blocks containing corners and noncorners before pilot.','physical_characters':chars,'disk_writers':['success','failure','empty','archived']})
def discovercheck(q,name):
 inp=G/(name+'_input.json');out=G/(name+'_discovery.json');save(inp,[{'S':x['S']} for x in q if not x.get('FAIL')]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OLD/'discover.cjs'),str(inp),str(out)],check=True,cwd=R); d=json.loads(out.read_text());assert all(x['H']==y['H'] for x,y in zip((x for x in q if not x.get('FAIL')),d))
def pilot(q,by,base):
 ts=[]
 for lang in ('en','fi'):ts+=sorted({x['trial'] for x in q if x['language']==lang})[:2]
 sub=[x for x in q if x['trial'] in ts];start=time.monotonic();discovercheck(sub,'pilot');rr,chars=runrows(sub,by,base);t=tables(blocks(rr),B=100);save(G/'pilot_rows.json',rr);save(G/'pilot_tables.json',t);write_report(t,G/'pilot_report.md');duration=time.monotonic()-start
 forecast=duration*32*2+duration*2+1200+300; remaining=10800-(time.time()-START);status='PASS' if forecast<remaining else 'BUDGET_STOP';save(P/'PILOT.json',{'status':status,'blocks':4,'carriers':len(sub),'seconds':duration,'forecast_seconds':forecast,'forecast':'twice full census at pilot rate, eight-block validation at pilot rate, 300 seconds bootstrap/rebuild allowance, 1200 seconds delivery','remaining_seconds':remaining,'physical_characters':chars,'book_shift_control':'CONTROLS.json direct enumeration detected'});return status
if __name__=='__main__':
 clock('before_authentication');q,by,base,jobs=auth();clock('authentication_checkpoint');controls();clock('controls_checkpoint');clock('before_pilot');status=pilot(q,by,base);clock('pilot_checkpoint');
 if status!='PASS':sys.exit(0)
 clock('before_census');rr,chars=runrows(q,by,base);save(G/'rows.json',rr)
 # Check the previously authenticated independent discovery against every packet.
 dis=json.loads((EX/'main_audit.discovery.json').read_text());assert all(x['H']==y['H'] for x,y in zip((x for x in q if not x.get('FAIL')),dis));assert len(dis)==sum(not x.get('FAIL') for x in q)
 for x,r in zip(q,rr):
  if not x.get('FAIL'):assert second_lag(x['S'])==(r['counts'],r['opportunities'])
 clock('counter_checkpoint');bs=blocks(rr);t=tables(bs);save(P/'TABLES.json',t);write_report(t,G/'report.md');clock('census_checkpoint')
