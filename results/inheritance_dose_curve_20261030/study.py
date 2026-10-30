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
 nat,ind=b['nat'],b['indep'];cs=b['carriers'];assert len(cs)==10
 for i,(a,z,order) in enumerate(zip(nat,ind,b['orders'])):
  assert a[:25]==z[:25] and len(a)==len(z) and sorted(order)==list(range(25,len(a)))
  for q in range(5):
   p=cs[2*q]['pt'][i];selected=set(order[:q*len(order)//4]);assert p==[a[j] if j in selected else z[j] for j in range(len(a))];assert p[:25]==a[:25]
 for q in range(5):
  assert cs[2*q]['pt']==cs[2*q+1]['pt']
  for fam in range(2):assert cs[2*q+fam]['key']==cs[fam]['key']
 assert cs[0]['pt']==ind and cs[8]['pt']==nat
 return [physical(c) for c in cs]
def row(b,c):return {'trial':b['trial'],'book':b['book'],'language':b['language'],'dose':c['dose'],'family':c['family'],**lag(c['S']),**graph(c['S'],c['H']),'coverage':{str(k):coverage(c['pt'],k) for k in (16,24,32)},'literal_nat':sum(x==y for a,b0 in zip(c['pt'],b['nat']) for x,y in zip(a[25:],b0[25:]))/sum(len(a)-25 for a in b['nat']),'literal_indep':sum(x==y for a,b0 in zip(c['pt'],b['indep']) for x,y in zip(a[25:],b0[25:]))/sum(len(a)-25 for a in b['nat'])}
def signed(x):
 x=[v for v in x if v!=0]
 if not x:return 1.0
 ranks={};a=sorted(abs(v) for v in x)
 for v in set(a):ranks[v]=a.index(v)+1+a.index(v)+a.count(v)
 observed=sum(ranks[abs(v)] for v in x if v>0);dist={0:1}
 for v in x:
  r=ranks[abs(v)];d=dist.copy()
  for k,n in dist.items():d[k+r]=d.get(k+r,0)+n
  dist=d
 return sum(n for k,n in dist.items() if k>=observed)/2**len(x)
def jobs(start,n):
 out=[];nexts=[start+((r-start)%9) for r in range(9)]
 for i in range(n):
  r=(i//2)%3 if i%2==0 else 3+(i//2)%6;t=nexts[r];nexts[r]+=9;out.append(t)
 return out
def generate(tag,ids):
 d=G/tag;d.mkdir();save(d/'jobs.json',ids);env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(G/'factory'),EDIT_NAMESPACE='271000000',TMPDIR=str(G),XDG_CACHE_HOME=str(G));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'generate.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl')],env=env,check=True);return lines(d/'packets.jsonl')
def finalizer(rows):
 out={'n_blocks':len({r['trial'] for r in rows}),'families':{}}
 rng=random.Random(592100001);trials=sorted({r['trial'] for r in rows});draws=[[rng.choice(trials) for _ in trials] for _ in range(2000)] if trials else []
 def value(r,m):
  if m.startswith('bin'):return r['bins'][int(m[3:])]['rate']
  if m.startswith('coverage'):return r['coverage'][m[8:]]['rate']
  return r[m]
 metrics=['S2','E8','bin0','bin1','bin2','bin3','bin4','late_minus_early','coverage16','coverage24','coverage32','literal_nat','literal_indep']
 def summ(v):
  v=sorted(x for x in v if x is not None)
  return {'n':len(v),'mean':statistics.mean(v) if v else None,'median':statistics.median(v) if v else None,'min':v[0] if v else None,'max':v[-1] if v else None,'values':v}
 for fam in ('K0','LF4-TC6'):
  d={};lookup={(r['trial'],r['dose']):r for r in rows if r['family']==fam}
  for q in range(5):
   z=[lookup[t,q] for t in trials if (t,q) in lookup];qout={'n':len(z),'metrics':{m:summ([value(r,m) for r in z]) for m in metrics},'floors':{name:{str(x):sum(r['hits'][name] is x for r in z) for x in (True,False,None)} for name in N},'joint':{str(x):sum(r['joint'] is x for r in z) for x in (True,False,None)},'binding':{name:sum(r['hits'][name] is False and all(r['hits'][k] is True for k in N if k!=name) for r in z) for name in N},'pooled':{}}
   for i in range(5):
    a=sum(r['bins'][i]['count'] for r in z);b=sum(r['bins'][i]['opportunities'] for r in z);qout['pooled']['bin'+str(i)]={'numerator':a,'denominator':b,'rate':a/b if b else None}
   for k in ('16','24','32'):
    a=sum(r['coverage'][k]['covered'] for r in z);b=sum(r['coverage'][k]['denominator'] for r in z);qout['pooled']['coverage'+k]={'numerator':a,'denominator':b,'rate':a/b if b else None}
   d[str(q)]=qout
  contrasts={}
  for lo,hi in ((0,4),(0,1),(1,2),(2,3),(3,4)):
   v={}
   for m in metrics:
    diff={t:value(lookup[t,hi],m)-value(lookup[t,lo],m) for t in trials if (t,hi) in lookup and (t,lo) in lookup and value(lookup[t,hi],m) is not None and value(lookup[t,lo],m) is not None}
    bs=sorted(statistics.mean([diff[t] for t in draw if t in diff]) for draw in draws if any(t in diff for t in draw));v[m]={'n':len(diff),'mean':statistics.mean(diff.values()) if diff else None,'ci95':[bs[int(.025*(len(bs)-1))],bs[int(.975*(len(bs)-1))]] if bs else None}
   contrasts[f'{hi}-{lo}']=v
  endpoint=[lookup[t,4]['S2']-lookup[t,0]['S2'] for t in trials if (t,0) in lookup and (t,4) in lookup];p=signed(endpoint) if endpoint else None
  out['families'][fam]={'dose':d,'contrasts':contrasts,'endpoint_p':p,'verdict':'DOSE_EFFECT_DETECTED' if p is not None and p<=.025 else 'ENDPOINT_UNRESOLVED' if p is not None else 'UNDEFINED'}
 return out
def controls():
 # Exact branch tests run through the production finalizer.
 def fake(t,q,f,s,e):return {'trial':t,'dose':q,'family':f,'S2':s,'E8':e,'bins':[{'rate':None,'count':0,'opportunities':0}]*5,'late_minus_early':None,'coverage':{str(k):{'covered':0,'denominator':0,'rate':None} for k in (16,24,32)},'hits':dict.fromkeys(N,False),'joint':False,'literal_nat':None,'literal_indep':None}
 fixtures={}
 for name,ds in [('pass',[1]*8),('stop',[0]*8),('undefined',[])]:
  rows=[fake(i,q,f,10+(ds[i] if q==4 else 0),None) for i in range(len(ds)) for q in range(5) for f in ('K0','LF4-TC6')];z=finalizer(rows);expect={'pass':'DOSE_EFFECT_DETECTED','stop':'ENDPOINT_UNRESOLVED','undefined':'UNDEFINED'}[name];assert z['families']['K0']['verdict']==expect;fixtures[name]=expect
 assert lag([[1,1],[1,1]])['S2']==0 and lag([[1,2],[3,4]])['S2']==0
 for k in (2,9):
  a=[0]+[1]*11;b=[0]+[2]*11;b[k+1]=1;z=lag([a,b]);assert z['lag_counts'][k-1]==1 and sum(z['lag_counts'])==1
 # After a one-symbol opening, runs 'abc' and 'bcd' overlap in first body: union four each direction.
 cv=coverage([list('xabcde'),list('yabcdz')],3);assert cv=={'covered':8,'denominator':12,'rate':2/3},cv
 assert signed([1]*8)==1/256 and signed([0]*8)==1
 comparisons=[]
 old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main');raw=lines(old/'raw.jsonl')[:4];saved=json.loads((old/'scores.json').read_text())[:4]
 for p,s in zip(raw,saved):
  z=lag(p['S'])|graph(p['S'],p['H']);keys=('S2','E8','lag_counts','opportunities','graph','hits','joint');assert all(z[k]==s[k] for k in keys);comparisons.append(['569',p['trial'],p['arm']])
 old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane9/results/lf4_k0_fresh_replication_20261030');saved=json.loads((old/'ROWS.json').read_text())
 for f,name in [('k0','K0'),('lf','LF4-TC6')]:
  raw=lines(old/'generated'/f'{f}_pilot.jsonl')[:4];lookup={x['trial']:x for x in saved[name]}
  for p in raw:
   z=lag(p['S'])|graph(p['S'],p['H']);s=lookup[p['trial']];assert all(z[k]==s[k] for k in ('S2','E8','graph','hits','joint'));comparisons.append(['570',name,p['trial']])
 # Generic deterministic mask construction validates equal and disjoint alphabets independent of generation.
 order=[25,26,27,28,29,30,31,32];a=list(range(33));b=a[:25]+[x+100 for x in a[25:]];prior=set()
 for q in range(5):
  chosen=set(order[:q*len(order)//4]);assert prior<=chosen and len(chosen)==q*2;prior=chosen
  mixed=[a[i] if i in chosen else b[i] for i in range(33)];assert {i for i in range(25,33) if mixed[i]==a[i]}==chosen
  assert [a[i] if i in chosen else a[i] for i in range(33)]==a
 save(P/'CONTROLS.json',{'status':'PASS','finalizer_fixtures':fixtures,'historical_comparisons':comparisons,'toys':{'identical_no_fork_S2':0,'lag2':1,'lag9':1,'run_union_covered':8,'run_union_denominator':12,'equal_and_disjoint_masks':'PASS'},'fixes':[]})
def measured(tag,ids):
 packets=generate(tag,ids);rs=[];traces=[]
 for b in packets:
  traces.append(audit(b));rs.extend(row(b,c) for c in b['carriers'])
 save(G/tag/'rows.json',rs);save(G/tag/'traces.json',traces);return packets,rs,traces
def pilot():
 ck('before_pilot');start=time.monotonic();packets,rows,traces=measured('pilot',jobs(592000000,8));elapsed=time.monotonic()-start
 p=[r for r in rows if r['family']=='K0'];dif=[next(r['S2'] for r in p if r['trial']==t and r['dose']==4)-next(r['S2'] for r in p if r['trial']==t and r['dose']==0) for t in jobs(592000000,8)];pv=signed(dif)
 power=None
 if pv>.05:
  rng=random.Random(592000001);center=statistics.mean(dif);success=0
  for _ in range(10000):success+=signed([rng.choice(dif)-center+12 for _ in range(32)])<=.025
  power=success/10000
 route='observed_endpoint' if pv<=.05 else 'planted_shift_sensitivity' if power>=.8 else 'UNPOWERED'
 used=(datetime.datetime.now(datetime.timezone.utc)-datetime.datetime.fromisoformat('2026-10-30T08:17:14+00:00')).total_seconds();forecast=elapsed*40/8;runtime_ok=(2*forecast+1200<=min(10800-used,5400-used));result={'differences':dif,'p':pv,'power':power,'route':route,'seconds':elapsed,'forecast_main_plus_eight_rebuild_seconds':forecast,'required_twice_forecast_plus_closeout':2*forecast+1200,'remaining_research_target_seconds':5400-used,'runtime_ok':runtime_ok,'verdict':'BUDGET_STOP' if not runtime_ok else route}
 save(P/'PILOT.json',result);ck('pilot_complete',**result);print(json.dumps(result),flush=True)
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='controls':ck('before_controls');controls();ck('controls_complete')
 elif mode=='control_physical':
  ck('before_postpilot_controls');old=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_source_order_equivalence_v2_20261030/generated/main/raw.jsonl');oldrows=lines(old); t=oldrows[0]['trial']; b=generate('control_physical',[t])[0]; traces=audit(b); expected={x['arm']:x for x in oldrows if x['trial']==t}; assert b['nat']==expected['NAT']['pt'] and b['indep']==expected['INDEP']['pt']; assert b['carriers'][8]['S']==expected['NAT']['S'] and b['carriers'][0]['S']==expected['INDEP']['S']; assert b['carriers'][0]['key']==expected['INDEP']['key'];save(P/'POSTPILOT_CONTROLS.json',{'status':'PASS','historical_trial':t,'endpoint_plaintext_ciphertext_key_equal_569':True,'all_ten_physical_replay':True,'chronology':'after pilot; sequencing departure'});ck('postpilot_controls_complete')
 elif mode=='pilot':pilot()
 elif mode=='refresh_rows':
  ck('before_literal_accounting');packets=lines(G/'main'/'packets.jsonl');r=[row(b,c) for b in packets for c in b['carriers']];save(P/'ROWS.json',r);save(P/'TABLES.json',finalizer(r));ck('literal_accounting_complete')
 elif mode=='main':
  ck('before_main');start=time.monotonic();p,r,t=measured('main',jobs(592100000,32));save(P/'ROWS.json',r);save(P/'TABLES.json',finalizer(r));ck('main_complete',seconds=time.monotonic()-start,blocks=len(p))
 elif mode=='rebuild':
  ck('before_rebuild');a=lines(G/'main'/'packets.jsonl');ids=[x['trial'] for x in a[:12]];ids=[ids[i] for i in (0,1,2,3,4,5,7,9)];p,r,t=measured('rebuild',ids);orig={x['trial']:x for x in a};rr=json.loads((P/'ROWS.json').read_text());rt=json.loads((G/'main'/'traces.json').read_text());imap={x['trial']:rt[i] for i,x in enumerate(a)}
  assert all(b==orig[b['trial']] for b in p);assert r==[x for b in p for x in rr if x['trial']==b['trial']];assert t==[imap[b['trial']] for b in p];assert finalizer(rr)==json.loads((P/'TABLES.json').read_text());save(P/'REBUILD.json',{'status':'PASS','trials':ids,'packets_masks_physical_traces_counters':'canonical JSON exact','all_main_table_rebuild':'exact','all_main_carriers_replayed':320});ck('rebuild_complete')
