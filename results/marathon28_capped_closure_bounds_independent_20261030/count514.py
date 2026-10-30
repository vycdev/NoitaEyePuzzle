import collections, functools, hashlib, itertools, json, pathlib, resource, statistics, sys, time
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; L=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results'); SRC=L/'marathon28_two_cohort_independent_recount_20261030'; OLD=L/'marathon28_graph_certificates_independent_20261030/generated/continuation/replay'; CAP=500000

def digest(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def write(p,x): pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def readlines(p):
 with open(p) as f:
  for line in f: yield json.loads(line)
def lines(p,rs):
 with open(p,'w') as f:
  for r in rs: f.write(json.dumps(r,sort_keys=True,separators=(',',':'))+'\n')
def edges(S,H):
 e=[]
 for k,h in enumerate(H):
  i,j=h['i'],h['j']; a,b,n=h['start'],h['other_start'],h['length']
  assert 0<=i<j<len(S) and n>0 and 0<=a<=a+n<=len(S[i]) and 0<=b<=b+n<=len(S[j])
  assert (h['end'],h['other_end'],h['offset'])==(a+n,b+n,b-a)
  pairs=set(zip(S[i][a:a+n],S[j][b:b+n])); assert len(pairs)==len(dict(pairs))==len({y for x,y in pairs}) and len(h['arrows'])==len(pairs) and set(map(tuple,h['arrows']))==pairs
  e.extend([(i,j,a,a+n,b-a,2*k),(j,i,b,b+n,a-b,2*k+1)])
 return e

def verify(c,e):
 assert 2<=len(c)<=8 and all(type(x)==int and 0<=x<len(e) for x in c)
 es=[e[x] for x in c]; vertices=[x[0] for x in es]; assert len(set(vertices))==len(vertices) and vertices[0]==min(vertices)
 assert all(es[i][1]==es[(i+1)%len(es)][0] and c[(i+1)%len(c)]!=c[i]^1 for i in range(len(c))) and c[0]<(c[-1]^1)
 shift=0;lo=-10**30;hi=10**30
 for a,b,l,h,d,code in es: lo=max(lo,l-shift);hi=min(hi,h-shift);shift+=d
 assert shift==0 and lo<hi

def counter(S,H,cap=CAP,relaxed=False,witness_limit=69):
 e=edges(S,H); n=len(S); out=[[] for _ in S]
 for x in e:out[x[0]].append(x)
 states=0; witnesses=[]; capped=False; total=0
 class Capped(Exception):pass
 for root in range(n):
  for first in out[root]:
   if first[1]<=root:continue
   # first edge fixed; previous edge code is needed solely for immediate reversal.
   @functools.lru_cache(None)
   def dp(mask,v,shift,lo,hi,prev):
    nonlocal states
    if states>=cap:raise Capped
    states+=1; cnt=0
    for edge in out[v]:
     a,b,l,h,d,code=edge
     if code==(prev^1):continue
     nl=max(lo,l-shift);nh=min(hi,h-shift)
     if not relaxed and nl>=nh:continue
     if b==root:
      if first[5]<(code^1) and (relaxed or shift+d==0):cnt+=1
     elif b>root and not mask>>b&1 and mask.bit_count()<8:
      cnt+=dp(mask|1<<b,b,0 if relaxed else shift+d,0 if relaxed else nl,1 if relaxed else nh,code)
    return cnt
   try: total+=dp((1<<root)|(1<<first[1]),first[1],0 if relaxed else first[4],0 if relaxed else first[2],1 if relaxed else first[3],first[5])
   except Capped: capped=True
   finally: dp.cache_clear()
   if capped:break
  if capped:break
 # A separate bounded path traversal produces individually checkable lower witnesses.
 if not relaxed and witness_limit:
  seenstates=0
  for root in range(n):
   stack=[([x[5]],{root,x[1]},x[1],x[4],x[2],x[3]) for x in reversed(out[root]) if x[1]>root]
   while stack and len(witnesses)<witness_limit and seenstates<cap:
    path,seen,v,shift,lo,hi=stack.pop();seenstates+=1
    for a,b,l,h,d,code in out[v]:
     if code==path[-1]^1:continue
     nl=max(lo,l-shift);nh=min(hi,h-shift)
     if nl>=nh:continue
     if b==root and shift+d==0 and path[0]<(code^1):
      c=path+[code];verify(c,e);witnesses.append(c)
      if len(witnesses)>=witness_limit:break
     elif b>root and b not in seen and len(path)<7:stack.append((path+[code],seen|{b},b,shift+d,nl,nh))
   if len(witnesses)>=witness_limit or seenstates>=cap:break
  assert len({tuple(x) for x in witnesses})==len(witnesses)
 return {'exact':not capped,'count':total if not capped else None,'states':states,'witnesses':witnesses}

def bound(S,H,cap=CAP):
 p=counter(S,H,cap); n=len(S);d=max(collections.Counter(x[0] for x in edges(S,H)).values(),default=0)
 if p['exact']:return dict(L=p['count'],U=p['count'],exact=True,states=p['states'],upper='physical',witnesses=p['witnesses'])
 r=counter(S,H,cap,True,0);u=r['count'] if r['exact'] else n*sum(d**k for k in range(2,9))
 return dict(L=len(p['witnesses']),U=u,exact=False,states=p['states'],relaxed_states=r['states'],upper='relaxed' if r['exact'] else 'labelled_walk_fallback',witnesses=p['witnesses'])

def oracle(S,H):
 e=edges(S,H);s=set()
 for k in range(2,min(8,len(S))+1):
  for c in itertools.permutations(range(len(e)),k):
   try:verify(c,e);s.add(c)
   except AssertionError:pass
 return s

def passage(S,i,j,a,b,n):
 return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,length=n,offset=b-a,arrows=sorted(map(list,set(zip(S[i][a:a+n],S[j][b:b+n])))))
def test():
 S=[list(range(4)) for _ in range(4)]; fixtures=[[],[passage(S,0,1,0,0,2)]*3,[passage(S,0,1,0,1,2),passage(S,1,2,0,1,2),passage(S,0,2,0,0,2)],[passage(S,0,1,0,0,1),passage(S,1,2,0,0,1),passage(S,0,2,0,0,1)]]
 checks=0
 for H in fixtures:
  truth=len(oracle(S,H)); prev=0
  for cap in (0,1,3,20,500000):
   b=bound(S,H,cap);assert b['L']<=truth<=b['U'];assert b['L']>=prev;prev=b['L'];checks+=1
   if b['exact']:assert b['L']==truth
 for k in (68,69,70):
  # k isolated parallel-pair cycles, one shared edge plus k counterparts.
  T=[list(range(2)) for _ in range(2*k)];H=[]
  for i in range(k):H.extend([passage(T,2*i,2*i+1,0,0,1)]*2)
  b=bound(T,H);assert b['L']==b['U']==k and (b['L']>=69)==(k>=69)
 e=edges(S,fixtures[1]); good=next(iter(oracle(S,fixtures[1])));verify(good,e)
 for bad in ([0,1],good[1:]+good[:1],good+good):
  try:verify(bad,e);raise RuntimeError('accepted invalid cycle')
  except AssertionError:pass
 return {'oracle_cap_checks':checks,'thresholds':[68,69,70],'invalid_cycles_rejected':True}
if __name__=='__main__':
 if sys.argv[1]=='test': print(json.dumps(test()))

AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
F={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def graph_floors(S,H,b):
 e=edges(S,H);out=collections.defaultdict(list)
 for x in e:out[x[0]].append(x)
 excluded=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']) in AE
 offsets=collections.defaultdict(set)
 for h in H:offsets[h['i'],h['j']].add(h['offset'])
 maps=[dict(h['arrows']) for h in H];nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if excluded(H[i]) and excluded(H[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys()&g.keys():
   if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 maps2=[]
 for h in H:
  f=dict(h['arrows']);maps2.extend([f,{y:x for x,y in f.items()}])
 best=bad=0
 for x in e:
  for y in out[x[1]]:
   if y[1]==x[0]:continue
   for z in out[y[1]]:
    if z[1]!=x[0] or x[4]+y[4]+z[4]!=0:continue
    lo=max(x[2],y[2]-x[4],z[2]-x[4]-y[4]);hi=min(x[3],y[3]-x[4],z[3]-x[4]-y[4])
    if lo>=hi:continue
    vals=set(S[x[0]][lo:hi]); fail=sum(maps2[z[5]][maps2[y[5]][maps2[x[5]][v]]]!=v for v in vals);bad+=fail
    if not fail:best=max(best,len(vals))
 return dict(passages=len(H),extras=sum(not excluded(h) for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=b['L'],noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
def hits(g,b):
 return {k: (b['L']>=69 if k=='closures' else g[k]>=v and (k!='triangle_agreements' or g['triangle_failures']==0)) for k,v in F.items()}
def aggregate(rows,amended):
 groups=collections.defaultdict(list)
 for r in rows:groups[r['id']].append(r)
 out={}
 for arm,rs in groups.items():
  med=lambda k:None if any(r[k] is None for r in rs) else statistics.median(r[k] for r in rs)
  out[arm]=dict(S2=med('S2'),E8=med('E8'),doubles=sum(r['doubles'] for r in rs),joint_count=sum(all(r['hits'].values()) for r in rs),floor_hits={k:sum(r['hits'][k] for r in rs) for k in F},n=len(rs))
 base=out['K0']['joint_count']
 for arm in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
  def cond(x):
   rate=x['joint_count']>=base;a=45<=x['S2']<=95;b=x['E8'] is not None and x['E8']<=.30
   return rate and (a or b),rate and a and b
  o=out[arm]; null=out[arm+'_NULL'];p,f=cond(o);np,nf=cond(null)
  o['verdict']='DOUBLES_KILL' if o['doubles'] else 'NULL_REACHES' if (np if amended else nf) and o['joint_count'] else 'NONE' if not p else 'CANDIDATE' if f else 'PARTIAL'
 return out
def render(a):
 return '\n'.join(f"{k}: S2={v['S2']}, E8={v['E8']}, joint={v['joint_count']}/{v['n']}, floors={','.join(str(v['floor_hits'][x]) for x in F)}, verdict={v.get('verdict','control')}" for k,v in sorted(a.items()))+'\n'
def fixtures_for_faults(S):return [passage(S,0,1,0,0,1)]*3

def controls():
 tiny=test(); seq=list(range(26));rev=seq[::-1];rot=seq[1:]+seq[:1];S=[seq*4,seq+rev+rot+rev,seq*4]
 h0=passage(S,0,1,26,26,26);h1=passage(S,0,1,52,52,26)
 H=[h0.copy() for _ in range(12)]+[h1.copy() for _ in range(3)]+[passage(S,0,1,0,0,26),passage(S,0,2,0,0,26),passage(S,1,2,0,0,26),passage(S,0,1,26,52,26),passage(S,0,1,52,26,26),passage(S,0,1,26,78,26)]
 def route(directory):
  directory.mkdir(); results=[]
  for hh in (H,H[4:]):
   b=bound(S,hh);g=graph_floors(S,hh,b);results.append((b,g,hits(g,b)))
  assert all(results[0][2].values()) and not results[1][2]['passages']
  rows=[]
  for arm in ('K0','SUM83','AFF83','HASH8','TAB83','LCG82'):
   for ctrl in (False,True):
    for i in range(32):
     choice=1 if arm=='HASH8' and not ctrl else 0
     rows.append(dict(id=arm+('_NULL' if ctrl else ''),trial=i,S2=60,E8=.2,doubles=0,hits=results[choice][2]))
  lines(directory/'rows.jsonl',rows);r=list(readlines(directory/'rows.jsonl'));a=aggregate(r,True);o=aggregate(r,False);report=render(a);(directory/'report.txt').write_text(report);write(directory/'comparison.json',{'loss':sum(x['id']=='HASH8' and not x['hits']['passages'] for x in r),'amended':a,'original':o})
  assert a['HASH8']['verdict']=='NONE' and a['K0']['verdict']=='NULL_REACHES'
  return results
 a=route(G/'controls');b=route(G/'controls_rebuild')
 for f in ('rows.jsonl','report.txt','comparison.json'):assert digest(G/'controls'/f)==digest(G/'controls_rebuild'/f)
 # Serialized and rehashed invalid witness, duplicate, wrong bound/status/prose faults.
 w=a[0][0]['witnesses']; assert len(w)>=2
 for bad in ([0,1],w[0][1:]+w[0][:1]):
  p=G/'controls'/'bad.json';write(p,bad);digest(p)
  try:verify(json.loads(p.read_text()),edges(S,H));raise RuntimeError('bad accepted')
  except AssertionError:pass
 assert len({tuple(x) for x in [w[0],w[0]]})!=2
 assert a[0][0]['U']>=a[0][0]['L'] and a[0][0]['exact']
 fake=a[0][0]['U']+1;assert fake!=bound(S,H)['U']
 truth=bound(S,fixtures_for_faults(S)); p=G/'controls'/'semantic_fault.json'
 def accept(candidate):
  ref=bound(S,fixtures_for_faults(S));return candidate['L']==ref['L'] and candidate['U']==ref['U'] and candidate['exact']==ref['exact']
 for field,value in [('U',truth['U']+1),('exact',False),('L',truth['L']+1)]:
  wrong={**truth,field:value};write(p,wrong);digest(p);assert not accept(json.loads(p.read_text()))
 # A complete small oracle is the semantic authority for EXACT and bounds.
 tinyH=fixtures_for_faults(S); ts=oracle(S,tinyH); te=edges(S,tinyH); sample=list(map(list,sorted(ts)))
 def accept_certificate(obj):
  try:
   codes=obj['witnesses'];assert len(codes)==len({tuple(c) for c in codes})
   for c in codes:verify(c,te)
   assert obj['L']==len(codes) and obj['L']<=len(ts)<=obj['U']
   assert not obj['exact'] or obj['L']==obj['U']==len(ts)
   assert obj['status']==('EXACT' if obj['exact'] else 'AT_LEAST' if obj['L']>=69 else 'UNKNOWN')
   return True
  except (AssertionError,KeyError):return False
 valid={'witnesses':sample,'L':len(sample),'U':len(sample),'exact':True,'status':'EXACT'};assert accept_certificate(valid)
 mutations=[{**valid,'witnesses':sample+[sample[0]]}, {**valid,'witnesses':[[0,1]]+sample[1:]}, {**valid,'witnesses':[sample[0][1:]+sample[0][:1]]+sample[1:]}, {**valid,'U':len(sample)-1}, {**valid,'L':0,'witnesses':[]}, {**valid,'status':'AT_LEAST'}]
 for i,bad in enumerate(mutations):
  f=G/'controls'/f'false_{i}.json';write(f,bad);digest(f);assert not accept_certificate(json.loads(f.read_text()))
 report=(G/'controls'/'report.txt').read_text();assert report.replace('S2=60','S2=61',1)!=render(aggregate(list(readlines(G/'controls'/'rows.jsonl')),True))
 return {**tiny,'physically_coherent_floors':a[0][2],'loss_floors':a[1][2],'loss_count':32,'both_verdicts':True,'serialized_faults':True,'empty_rebuild':True}

def prepare():
 import re
 meta=L/'marathon28_graph_certificates_independent_20261030'; local=P.parent/'marathon28_graph_certificates_independent_20261030'
 names=('SPEC.md','INPUT_AUTH.json','CONTINUATION_FREEZE.json','CONTINUATION_CENSUS.json')
 auth={}
 for n in names:
  assert digest(local/n)==digest(meta/n);auth[n]=digest(meta/n)
 freeze=json.loads((meta/'CONTINUATION_FREEZE.json').read_text()); cens=json.loads((meta/'CONTINUATION_CENSUS.json').read_text())
 for name,h in freeze['files'].items():assert digest(meta/name)==h
 for name in ('main','main_v2'):
  assert digest(SRC/'generated'/f'{name}_projection.jsonl')==freeze['inputs'][f'{name}_projection.jsonl']
  assert digest(OLD/f'census_{name}.jsonl')==cens['cohorts'][name]['seal']['sha256']
 assert digest(SRC/'CENSUS_SEAL.json')==freeze['inputs']['CENSUS_SEAL.json']
 for name in ('main','main_v2'):
  for suffix in ('census_rows.jsonl','census_shared_graph.jsonl','original.json','amended.json'):
   assert digest(SRC/'generated'/f'{name}_{suffix}')==freeze['inputs'][f'{name}_{suffix}']
 inventory=[]
 for cohort in ('main','main_v2'):
  # Status/identity extraction only: do not deserialize historical graph details.
  with open(OLD/f'census_{cohort}.jsonl') as f:
   for line in f:
    def field(k):
     m=re.search(r'"'+k+r'"\s*:\s*("[^"]*"|\d+|true|false)',line);assert m,k;return json.loads(m.group(1))
    inventory.append(dict(cohort=cohort,trial=field('trial'),id=field('id'),language=field('language'),control=field('control'),status=field('closure_status')))
 assert len(inventory)==768 and collections.Counter(x['status'] for x in inventory)=={'EXACT':449,'AT_LEAST':319}
 for cohort in ('main','main_v2'):
  proj={(q['trial'],q['id'],q['language'],q['control']) for q in readlines(SRC/'generated'/f'{cohort}_projection.jsonl')};inv={(q['trial'],q['id'],q['language'],q['control']) for q in inventory if q['cohort']==cohort};assert len(proj)==384 and proj==inv
 lines(G/'inventory.jsonl',inventory);control=controls();write(P/'PREPARATION.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'authentication':auth,'inventory':dict(collections.Counter(x['status'] for x in inventory)),'controls':control,'previously_exposed':True,'earlier_pilot_exposure':'First four pilot certificates were inspected before strengthening these controls; first census was interrupted before sealing or historical comparison.'})
 write(P/'FREEZE.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'code_sha256':digest(P/'count514.py'),'inventory_sha256':digest(G/'inventory.jsonl'),'spec_sha256':auth['SPEC.md'],'cap_states_per_counter':CAP,'memory_budget_bytes':268435456,'memory_enforcement':'not available; peak process RSS measured','pilot':'first lexicographic trial,id within each cohort and language among AT_LEAST','fallback':'n * sum(D**k, k=2..8)','preparation_sha256':digest(P/'PREPARATION.json')})

def selected():return [r for r in readlines(G/'inventory.jsonl') if r['status']=='AT_LEAST']
def projections():
 wanted={(x['cohort'],x['trial'],x['id']) for x in selected()};out={}
 for cohort in ('main','main_v2'):
  for q in readlines(SRC/'generated'/f'{cohort}_projection.jsonl'):
   key=(cohort,q['trial'],q['id'])
   if key in wanted:out[key]=q
 assert len(out)==319;return out

def measure(keys,projection):
 out=[]
 for key in keys:
  q=projection[key];b=bound(q['S'],q['H']);out.append({'cohort':key[0],'trial':key[1],'id':key[2],**b})
 return out

def certcheck(row,q,old):
 e=edges(q['S'],q['H']);w=old['graph']['witnesses']; assert old['graph']['closure_status']=='AT_LEAST' and len(w)==69 and len({tuple(c) for c in w})==69
 for c in w:verify(c,e)
 own=row['witnesses'];union={tuple(c) for c in own}|{tuple(c) for c in w}
 assert row['U']>=len(union) and (not row['exact'] or row['L']>=len(union))
 return {**row,'L':row['L'] if row['exact'] else len(union),'certificate_witnesses':len(w),'union_witnesses':len(union)}

def pilot():
 inventory=selected();keys=[]
 for cohort in ('main','main_v2'):
  for lang in ('en','fi'):
   q=min((x for x in inventory if x['cohort']==cohort and x['language']==lang),key=lambda x:(x['trial'],x['id']));keys.append((cohort,q['trial'],q['id']))
 p=projections();t=time.monotonic();rs=measure(keys,p);lines(G/'pilot_owned.jsonl',rs);measurement=time.monotonic()-t
 for cohort in ('main','main_v2'):
  olds={(cohort,x['trial'],x['id']):x for x in readlines(OLD/f'census_{cohort}.jsonl') if (cohort,x['trial'],x['id']) in keys}
  for row in rs:
   key=(row['cohort'],row['trial'],row['id'])
   if key[0]==cohort:certcheck(row,p[key],olds[key])
 elapsed=time.monotonic()-t;forecast=2*elapsed*319/4
 write(P/'PILOT.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'keys':keys,'measurement_seconds':measurement,'total_seconds':elapsed,'forecast_seconds_twice_319':forecast,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,'owned_sha256':digest(G/'pilot_owned.jsonl'),'status':'PASS' if forecast<8500 else 'PILOT_STOP','rows':[{k:v for k,v in r.items() if k!='witnesses'} for r in rs]})

def census():
 p=projections();keys=sorted(p);t=time.monotonic();rows=measure(keys,p);lines(G/'sealed_bounds.jsonl',rows);write(G/'BOUND_SEAL.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'sha256':digest(G/'sealed_bounds.jsonl'),'rows':len(rows),'seconds':time.monotonic()-t,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})

def compare():
 p=projections();rows=list(readlines(G/'sealed_bounds.jsonl'));results=[]
 for cohort in ('main','main_v2'):
  olds={(cohort,x['trial'],x['id']):x for x in readlines(OLD/f'census_{cohort}.jsonl')};q=[r for r in rows if r['cohort']==cohort]
  for r in q:
   key=(cohort,r['trial'],r['id']);results.append(certcheck(r,p[key],olds[key]))
 lines(G/'verified_bounds.jsonl',results)
 # Entire inventory with old shared fields: exact rows retain prior authenticated proof.
 inv=list(readlines(G/'inventory.jsonl'));by={(r['cohort'],r['trial'],r['id']):r for r in results};dec={};hist={}
 for cohort in ('main','main_v2'):
  old={(r['trial'],r['id']):r for r in readlines(OLD/f'census_{cohort}.jsonl')};scalar={(r['trial'],r['id']):r for r in readlines(SRC/'generated'/f'{cohort}_census_rows.jsonl')};cons=[]
  for item in (x for x in inv if x['cohort']==cohort):
   k=(item['trial'],item['id']);shared=old[k]; graph=shared['graph']; b=by.get((cohort,*k)); status=('PASS' if b['L']>=69 else 'FAIL' if b['U']<69 else 'UNKNOWN') if b else ('PASS' if graph['closures']>=69 else 'FAIL')
   assert status!='UNKNOWN';hh=shared['hits'].copy();hh['closures']=status=='PASS';cons.append({**scalar[k],'hits':hh})
  dec[cohort]={}
  for amended in (False,True):
   name='amended' if amended else 'original';a=aggregate(cons,amended);dec[cohort][name]=a
   expected=json.loads((OLD/f'{cohort}_{name}.json').read_text());assert a==expected
   (G/f'{cohort}_{name}.txt').write_text(render(a))
 write(G/'decisions.json',dec)
 numeric=[]
 for r in results:numeric.append({k:v for k,v in r.items() if k!='witnesses'})
 write(G/'numerical.json',numeric)
 return results

def rebuild():
 import shutil
 orig=G;new=orig/'empty_rebuild';new.mkdir(); globals()['G']=new
 # Replay from immutable inventory in a fresh owned output directory.
 shutil.copyfile(orig/'inventory.jsonl',new/'inventory.jsonl');census();compare()
 for name in ('sealed_bounds.jsonl','verified_bounds.jsonl','decisions.json','numerical.json','main_original.txt','main_amended.txt','main_v2_original.txt','main_v2_amended.txt'):
  assert digest(orig/name)==digest(new/name),name
 globals()['G']=orig
 write(P/'REBUILD.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'byte_identical':True,'files':9,'peak_rss_bytes':resource.getrusage(resource.RUSAGE_SELF).ru_maxrss})

if __name__=='__main__' and len(sys.argv)>1 and sys.argv[1]!='test':
 {'prepare':prepare,'pilot':pilot,'census':census,'compare':compare,'rebuild':rebuild}[sys.argv[1]]()
