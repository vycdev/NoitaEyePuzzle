import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[x]='1'
import json,math,statistics,hashlib,itertools,collections,subprocess,time,datetime,sys,pathlib,random
P=pathlib.Path(__file__).resolve().parent; G=P/'generated'; G.mkdir(exist_ok=True)
N=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements');T=(18,13,4,69,119,25)
ANCH={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def ck(s,**x):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=s,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),**x))+'\n')
def lines(p):return [json.loads(s) for s in p.open()]
def prefix(a,b):
 i=0
 while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
 return i
def lag(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  d=prefix(a,b);n=min(len(a),len(b))
  if not d or d==n:continue
  for k in range(1,min(65,n-d)):
   o[k-1]+=1;h[k-1]+=a[d+k]==b[d+k]
 s=sum(h[:32]);bins=[]
 for lo,hi in ((0,4),(4,8),(8,16),(16,32),(32,64)):
  num=sum(h[lo:hi]);den=sum(o[lo:hi]);bins.append({'count':num,'opportunities':den,'rate':num/den if den else None})
 return {'S2':s,'E8':sum(h[:8])/s if s else None,'lag_counts':h,'opportunities':o,'bins':bins,'late_minus_early':bins[1]['rate']-bins[0]['rate'] if bins[0]['rate'] is not None and bins[1]['rate'] is not None else None}
def graph(S,H):
 adj=collections.defaultdict(list);off=collections.defaultdict(set);edges=[];maps=[];extra=[]
 for z,h in enumerate(H):
  f=dict(h['arrows']);maps.append(f);extra.append((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCH);off[h['i'],h['j']].add(h['offset'])
  for e in ((h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*z),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in f.items()},2*z+1)):edges.append(e);adj[e[0]].append(e)
 non=0
 for i,j in itertools.combinations(range(len(H)),2):
  if not(extra[i] or extra[j]):continue
  f,g=maps[i],maps[j]
  non+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 best=bad=0
 for a,b,lo,hi,d,f,_ in edges:
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or d+v[4]+w[4]:continue
    l=max(lo,v[2]-d,w[2]-d-v[4]);r=min(hi,v[3]-d,w[3]-d-v[4])
    if l>=r:continue
    test=[w[5][v[5][f[x]]]==x for x in set(S[a][l:r])];bad+=test.count(False)
    if all(test):best=max(best,len(test))
 count=nodes=0;unknown=False
 def walk(root,at,seen,delta,lo,hi,first,last,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[at]:
   if e[6]==last^1:continue
   l=max(lo,e[2]-delta);r=min(hi,e[3]-delta)
   if l>=r:continue
   if e[1]==root:
    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):count+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:walk(root,e[1],seen|{e[1]},delta+e[4],l,r,first,e[6],depth+1)
   if unknown or count>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or count>=70:break
  if unknown or count>=70:break
 status='UNKNOWN' if unknown else 'AT_LEAST' if count>=70 else 'EXACT';values=(len(H),sum(extra),max(map(len,off.values()),default=0),count,non,best)
 hit={n:(None if n=='closures' and (status=='UNKNOWN' or status=='AT_LEAST' and v<t) else v>=t and (n!='triangle_agreements' or bad==0)) for n,v,t in zip(N,values,T)}
 return {'graph':dict(zip(N,values))|{'closure_status':status,'triangle_failures':bad},'hits':hit,'joint':False if False in hit.values() else None if None in hit.values() else True}
def coverage(pt,k):
 num=den=0
 for i,j in itertools.permutations(range(len(pt)),2):
  a,b=pt[i],pt[j];d=prefix(a,b); aa=a[d:];bb=b[d:];den+=len(aa);marks=set();words={tuple(bb[x:x+k]) for x in range(len(bb)-k+1)}
  for x in range(len(aa)-k+1):
   if tuple(aa[x:x+k]) in words:marks.update(range(x,x+k))
  num+=len(marks)
 return {'covered':num,'denominator':den,'rate':num/den if den else None}
def inv(x):
 a=[0]*len(x)
 for i,v in enumerate(x):a[v]=i
 return a
def physical(c):
 k=c['key'];n=len(k['deck']);A=len(k['read']);assert sorted(k['deck'])==list(range(n));spare=min(set(range(n))-set(k['read']));assert len(set(k['read']))==A
 inverses=[inv(x) for x in k['actions']]
 for a,t in enumerate(k['tapes']):
  p=list(range(n))
  for i,j in t:p[i],p[j]=p[j],p[i]
  assert k['actions'][a]==[k['S'][j] for j in p]
 traces=[]
 for pt,ct,expected in zip(c['pt'],c['S'],c['guards']):
  outs=[]
  for decode,seq in ((False,pt),(True,ct)):
   pos=inv(k['deck']);hist=[];last=None;out=[];guards=0;trace=[]
   for v in seq:
    sites=k['read'] if c['family']=='K0' else [k['read'][(sum(hist)-a)%A] for a in range(A)]
    eff=pos[:]
    if last is not None and eff[last] in sites:
     idx=eff.index(spare);eff[idx],eff[last]=eff[last],eff[idx];guards+=1
    a=sites.index(eff[v]) if decode else v; face=v if decode else eff.index(sites[a]);assert face!=last
    out.append(a if decode else face);last=face;pos=[inverses[a][p] for p in pos];hist=(hist+[a])[-3:] if c['family']!='K0' else []
    trace.append([a,face,guards,hashlib.sha256(bytes(pos)).hexdigest()])
   assert out==(pt if decode else ct) and guards==expected;outs.append(trace)
  assert outs[0]==outs[1];traces.append(outs[0])
 assert [prefix(a,b) for a,b in itertools.combinations(c['pt'],2)]==[prefix(a,b) for a,b in itertools.combinations(c['S'],2)]==[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
 return traces
def audit(b):
 nat,ind=b['nat'],b['indep'];cs=b['carriers'];assert len(cs)==14
 for i,(a,z,order) in enumerate(zip(nat,ind,b['orders'])):
  assert a[:25]==z[:25] and len(a)==len(z) and sorted(order)==list(range(25,len(a)))
  for q,dose in enumerate((0,40,60,70,80,90,100)):
   p=cs[2*q]['pt'][i];selected=set(order[:dose*len(order)//100]);assert p==[a[j] if j in selected else z[j] for j in range(len(a))];assert p[:25]==a[:25]
 for q in range(7):
  assert cs[2*q]['pt']==cs[2*q+1]['pt']
  for fam in range(2):assert cs[2*q+fam]['key']==cs[fam]['key']
 assert cs[0]['pt']==ind and cs[12]['pt']==nat
 return [physical(c) for c in cs]
def row(b,c):return {'trial':b['trial'],'book':b['book'],'language':b['language'],'dose':c['dose'],'family':c['family'],**lag(c['S']),**graph(c['S'],c['H']),'coverage':{str(k):coverage(c['pt'],k) for k in (16,24,32)},'selected_count':sum(len(x)*c['dose']//100 for x in b['orders']), 'tail_count':sum(len(x) for x in b['orders']), 'literal_nat':sum(x==y for a,b0 in zip(c['pt'],b['nat']) for x,y in zip(a[25:],b0[25:]))/sum(len(a)-25 for a in b['nat']),'literal_indep':sum(x==y for a,b0 in zip(c['pt'],b['indep']) for x,y in zip(a[25:],b0[25:]))/sum(len(a)-25 for a in b['nat'])}
DOSES=(40,60,70,80,90,100)
FIVE=tuple(n for n in N if n!='max_offsets')
def joint(h,names):
 v=[h[k] for k in names]
 return False if False in v else None if None in v else True
def mcnemar(pairs):
 plus=sum(a is False and b is True for a,b in pairs);minus=sum(a is True and b is False for a,b in pairs);n=plus+minus
 return {'plus':plus,'minus':minus,'unknown':sum(a is None or b is None for a,b in pairs),'p':sum(math.comb(n,k) for k in range(plus,n+1))/2**n}
def jobs(start,n):
 out=[];nexts=[start+((r-start)%9) for r in range(9)]
 for i in range(n):
  r=(i//2)%3 if i%2==0 else 3+(i//2)%6;t=nexts[r];nexts[r]+=9;out.append(t)
 return out
def generate(tag,ids):
 d=G/tag;d.mkdir();save(d/'jobs.json',ids);env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')],env=env,check=True);return lines(d/'packets.jsonl')
def measured(tag,ids):
 packets=generate(tag,ids);rs=[];traces=[]
 for b in packets:
  traces.append(audit(b));
  for c in b['carriers']:
   if c['dose'] in DOSES:independent(b,c)
  rs.extend(row(b,c) for c in b['carriers'] if c['dose'] in DOSES)
 save(G/tag/'rows.json',rs);save(G/tag/'traces.json',traces);return packets,rs,traces
def tables(rows):
 ids=sorted(set(r['trial'] for r in rows));lookup={(r['trial'],r['family'],r['dose']):r for r in rows};groups={'all':ids,'en':[t for t in ids if next(r for r in rows if r['trial']==t)['language']=='en'],'fi':[t for t in ids if next(r for r in rows if r['trial']==t)['language']=='fi']}
 rng=random.Random(615100001);en=groups['en'];fi=groups['fi'];draws=[[rng.choice(en) for _ in en]+[rng.choice(fi) for _ in fi] for _ in range(2000)] if en and fi else []
 def summarise(z):
  metrics={}
  for name,fn in [('S2',lambda r:r['S2']),('E8',lambda r:r['E8']),('selected_count',lambda r:r['selected_count']),('tail_count',lambda r:r['tail_count']),('literal_nat',lambda r:r['literal_nat']),('literal_indep',lambda r:r['literal_indep'])]+[(f'coverage{k}',lambda r,k=k:r['coverage'][str(k)]['rate']) for k in (16,24,32)]:
   v=[fn(r) for r in z];a=[x for x in v if x is not None];metrics[name]={'mean':statistics.mean(a) if a else None,'undefined':len(v)-len(a)}
  floors={n:{str(v):sum(r['hits'][n] is v for r in z) for v in (True,False,None)} for n in N}
  joints={str(v):sum(joint(r['hits'],FIVE) is v for r in z) for v in (True,False,None)}
  six={str(v):sum(joint(r['hits'],N) is v for r in z) for v in (True,False,None)}
  bind={n:sum(r['hits']['triangle_agreements'] is True and r['hits'][n] is False for r in z) for n in FIVE if n!='triangle_agreements'}
  bins=[]
  for i in range(5):
   a=sum(r['bins'][i]['count'] for r in z);b=sum(r['bins'][i]['opportunities'] for r in z);bins.append({'count':a,'opportunities':b,'rate':a/b if b else None,'undefined_groups':sum(r['bins'][i]['rate'] is None for r in z)})
  return {'n':len(z),'metrics':metrics,'floors':floors,'five_joint':joints,'six_joint':six,'other_failed_when_triangle_passes':bind,'bins':bins,'triangle_conflict':sum(r['graph']['triangle_failures']>0 for r in z),'triangle_support_mean':statistics.mean(r['graph']['triangle_agreements'] for r in z) if z else None}
 out={'groups':{},'contrasts':{},'reversals':{}}
 for group,ts in groups.items():
  out['groups'][group]={}
  for f in ('K0','LF4-TC6'):
   out['groups'][group][f]={str(q):summarise([lookup[t,f,q] for t in ts if (t,f,q) in lookup]) for q in DOSES}
 for f in ('K0','LF4-TC6'):
  contrasts={}
  for lo,hi in [(40,100)]+list(zip(DOSES,DOSES[1:])):
   diff={t:int(joint(lookup[t,f,hi]['hits'],FIVE))-int(joint(lookup[t,f,lo]['hits'],FIVE)) for t in ids if (t,f,lo) in lookup and (t,f,hi) in lookup and joint(lookup[t,f,lo]['hits'],FIVE) is not None and joint(lookup[t,f,hi]['hits'],FIVE) is not None}
   bs=sorted(statistics.mean(diff[t] for t in d if t in diff) for d in draws if any(t in diff for t in d))
   pairs=[(joint(lookup[t,f,lo]['hits'],FIVE),joint(lookup[t,f,hi]['hits'],FIVE)) for t in ids if (t,f,lo) in lookup and (t,f,hi) in lookup]
   contrasts[f'{hi}-{lo}']={'n':len(diff),'mean':statistics.mean(diff.values()) if diff else None,'ci95':[bs[int(.025*(len(bs)-1))],bs[int(.975*(len(bs)-1))]] if bs else None,**mcnemar(pairs)}
  out['contrasts'][f]=contrasts
  out['reversals'][f]=[{'trial':t,'from':lo,'to':hi} for t in ids for lo,hi in zip(DOSES,DOSES[1:]) if (t,f,lo) in lookup and (t,f,hi) in lookup and joint(lookup[t,f,lo]['hits'],FIVE) is True and joint(lookup[t,f,hi]['hits'],FIVE) is False]
 return out
def write_reports(rows,tag):
 t=tables(rows);save(P/(tag+'_TABLES.json'),t)
 text=['# '+tag+' dose table','','| Family | '+ ' | '.join(map(str,DOSES))+' |','|---|'+ '|'.join(['---:']*6)+'|']
 for f in ('K0','LF4-TC6'):text.append('| '+f+' | '+' | '.join(str(t['groups']['all'][f][str(q)]['five_joint']['True']) for q in DOSES)+' |')
 (P/(tag+'_TABLES.md')).write_text('\n'.join(text)+'\n');return t
def independent(b,c):
 # Direct per-coordinate validation and alternate opportunity/span scans.
 for i,(a,z,order) in enumerate(zip(b['nat'],b['indep'],b['orders'])):
  take=c['dose']*len(order)//100
  for j,value in enumerate(c['pt'][i]):
   expected=a[j] if j>=25 and order.index(j)<take else z[j]
   assert value==expected
 h=[0]*64;o=[0]*64
 for i in range(9):
  for j in range(i+1,9):
   a,b0=c['S'][i],c['S'][j];d=next((k for k,(x,y) in enumerate(zip(a,b0)) if x!=y),min(len(a),len(b0)))
   if d==0 or d==min(len(a),len(b0)):continue
   for pos in range(d+1,min(len(a),len(b0),d+65)):
    o[pos-d-1]+=1;h[pos-d-1]+=a[pos]==b0[pos]
 z=lag(c['S']);assert z['lag_counts']==h and z['opportunities']==o
 for k in (16,24,32):
  covered=den=0
  for i in range(9):
   for j in range(9):
    if i==j:continue
    a,b0=c['pt'][i],c['pt'][j];d=next((x for x,(u,v) in enumerate(zip(a,b0)) if u!=v),min(len(a),len(b0)));aa=a[d:];bb=b0[d:];marks=[False]*len(aa);den+=len(aa)
    for x in range(len(aa)-k+1):
     if bytes(aa[x:x+k]) in bytes(bb):
      marks[x:x+k]=[True]*k
    covered+=sum(marks)
  assert (covered,den)==(coverage(c['pt'],k)['covered'],coverage(c['pt'],k)['denominator'])
def controls():
 ck('before_controls');old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main/raw.jsonl');raw=lines(old);t=raw[0]['trial'];b=generate('endpoint_control',[t])[0];expected={x['arm']:x for x in raw if x['trial']==t};assert b['nat']==expected['NAT']['pt'] and b['indep']==expected['INDEP']['pt'];assert b['carriers'][12]['S']==expected['NAT']['S'] and b['carriers'][0]['S']==expected['INDEP']['S'];assert b['carriers'][0]['key']==expected['INDEP']['key'];audit(b)
 for c in b['carriers']:independent(b,c)
 assert lag([[1,1],[1,1]])['S2']==0 and lag([[1,2],[3,4]])['S2']==0
 for k in (2,9,32,64):
  a=[0]+[1]*66;z=[0]+[2]*66;z[k+1]=1;assert lag([a,z])['lag_counts'][k-1]==1
 assert coverage([list('xabcde'),list('yabcdz')],3)=={'covered':8,'denominator':12,'rate':2/3}
 assert joint(dict.fromkeys(N,True),FIVE) is True
 h=dict.fromkeys(N,True);h['closures']=None;assert joint(h,FIVE) is None;h['passages']=False;assert joint(h,FIVE) is False
 # Tail length 35 exercises two complete blocks and a truncated final block;
 # an equal donor coordinate tests that agreement is not selection.
 order=list(range(41,57))+list(range(57,60))+list(range(25,41));a=list(range(60));z=a[:25]+[x+100 for x in a[25:]];z[42]=a[42];prior=set()
 for q,expected in ((40,14),(60,21),(70,24),(80,28),(90,31),(100,35)):
  chosen=set(order[:q*35//100]);assert len(chosen)==expected and prior<=chosen;prior=chosen
  mixed=[a[i] if i in chosen else z[i] for i in range(60)];assert mixed[:25]==a[:25]
  assert sum(mixed[i]==a[i] for i in range(25,60))>=expected
 assert mcnemar([(True,True)]*32)['p']==1 and mcnemar([(False,True)]*5)['p']==.03125
 # Mutants must fail exact coordinate check, including coincident symbols.
 import copy
 mutant=copy.deepcopy(b['carriers'][2]);i=next(i for i,(a,z) in enumerate(zip(b['nat'],b['indep'])) if any(x!=y for x,y in zip(a[25:],z[25:])))
 j=next(j for j in range(25,len(b['nat'][i])) if b['nat'][i][j]!=b['indep'][i][j]);mutant['pt'][i][j]=b['nat'][i][j] if mutant['pt'][i][j]!=b['nat'][i][j] else b['indep'][i][j]
 caught=False
 try:independent(b,mutant)
 except AssertionError:caught=True
 assert caught
 swapped=copy.deepcopy(b);swapped['nat'],swapped['indep']=swapped['indep'],swapped['nat'];caught=False
 try:audit(swapped)
 except AssertionError:caught=True
 assert caught
 # Use full physical rows in the real JSON/Markdown reducer, plus empty branch.
 rows=[row(b,c) for c in b['carriers'] if c['dose'] in DOSES];write_reports(rows,'FIXTURE');write_reports([],'EMPTY')
 assert list(tables(rows)['groups']['all']['K0'])==list(map(str,DOSES));assert tables([])['contrasts']['K0']['100-40']['p']==1
 save(P/'CONTROLS.json',{'status':'PASS','historical_trial':t,'q0_q100_plaintext_ciphertext_key_match_569':True,'14_physical_roundtrips':True,'all_donor_coordinates_checked':True,'lag_span_independent':True,'mutants_detected':['coordinate','endpoint swap'],'writer_full_physical_and_empty':True,'toys':'zero S2, lag 2/9/32/64, overlapping span union, conflict/unknown, zero discordances; fixed prefixes and endpoint equality checked on 9 full bodies'})
 ck('controls_complete')
def power():
 ck('before_power');n=32
 exact=sum(math.comb(n,k)*(.25**k)*(.75**(n-k)) for k in range(n+1) if mcnemar([(False,True)]*k)['p']<=.05)
 rng=random.Random(615000001);wins=0;nullwins=0;nullp=.2
 for _ in range(12000):
  # Serialization round trip exercises the same paired test used by tables.
  pairs=json.loads(json.dumps([[False,True] if rng.random()<.25 else [False,False] for i in range(n)]));wins+=mcnemar(pairs)['p']<=.05
  pairs=[]
  for i in range(n):
   u=rng.random();pairs.append([False,True] if u<nullp else [True,False] if u<2*nullp else [False,False])
  nullwins+=mcnemar(json.loads(json.dumps(pairs)))['p']<=.05
 # Exact null probability from the multinomial law.
 null=sum(math.factorial(n)/(math.factorial(a)*math.factorial(b)*math.factorial(n-a-b))*.2**(a+b)*.6**(n-a-b) for a in range(n+1) for b in range(n-a+1) if mcnemar([(False,True)]*a+[(True,False)]*b)['p']<=.05)
 result={'exact_power':exact,'simulation_power':wins/12000,'simulation_n':12000,'null_law':'+only=.2,-only=.2','exact_null_size':null,'simulation_null_size':nullwins/12000,'pass':exact>=.8 and abs(wins/12000-exact)<.02 and null<=.05}
 save(P/'POWER.json',result);ck('power_complete',**result);assert result['pass']
def pilot():
 ck('before_pilot');start=time.monotonic();p,r,t=measured('pilot',jobs(615000000,8));write_reports(r,'PILOT');elapsed=time.monotonic()-start
 used=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat("2026-10-30T09:03:26+00:00")).total_seconds();forecast=elapsed*40/8;required=2*forecast+1200;remaining=min(5400-used,10800-used);z={'pilot_blocks':8,'seconds':elapsed,'forecast_main_and_eight_rebuild':forecast,'required_seconds_including_reserve':required,'remaining_seconds':remaining,'runtime_pass':required<=remaining,'physical_carriers':112};save(P/'PILOT.json',z);ck('pilot_complete',**z);assert z['runtime_pass']
def main():
 ck('before_main');p,r,t=measured('main',jobs(615100000,32));save(P/'ROWS.json',r);write_reports(r,'MAIN');ck('main_complete',blocks=len(p),originals=len(r))
def rebuild():
 ck('before_rebuild');a=lines(G/'main'/'packets.jsonl');ids=[a[i]['trial'] for i in (0,1,2,3,4,5,7,9)];p,r,t=measured('rebuild',ids);orig={x['trial']:x for x in a};rr=json.loads((P/'ROWS.json').read_text());rt=json.loads((G/'main'/'traces.json').read_text());assert all(b==orig[b['trial']] for b in p);assert r==[x for b in p for x in rr if x['trial']==b['trial']];assert t==[rt[next(i for i,x in enumerate(a) if x['trial']==b['trial'])] for b in p]
 for b in p:
  for c in b['carriers']:
   if c['dose'] in DOSES:independent(b,c)
 assert tables(rr)==json.loads((P/'MAIN_TABLES.json').read_text());save(P/'REBUILD.json',{'status':'PASS','trials':ids,'packet_mask_physical_counts_tables':'exact','independent_lag_span_donor':'PASS','main_originals_physically_replayed':len(rr)});ck('rebuild_complete')
START=time.monotonic()
if __name__=='__main__':
 mode=sys.argv[1]
 {'controls':controls,'power':power,'pilot':pilot,'main':main,'rebuild':rebuild}[mode]()
