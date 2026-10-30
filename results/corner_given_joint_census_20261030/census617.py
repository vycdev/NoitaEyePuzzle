import os
for v in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[v]='1'
import json,sys,time,datetime,itertools,collections,math,pathlib,hashlib,random
from scipy.stats import beta
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')
def save(p,v): p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);start=datetime.datetime.fromisoformat('2026-10-30T09:15:01+00:00'); sec=(now-start).total_seconds();assert sec<10800
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=sec))+'\n')
 return sec
def read(p):
 with p.open() as f:return [json.loads(s) for s in f if s.strip()]
def windows(S):
 hits=[0]*64; opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j];n=min(len(a),len(b));d=0
   while d<n and a[d]==b[d]:d+=1
   if d==0 or d==n:continue
   for k in range(1,min(64,n-d-1)+1):opp[k-1]+=1;hits[k-1]+=a[d+k]==b[d+k]
 return hits,opp
def windows2(S):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  dif=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
  if not dif or dif[0]==0:continue
  d=dif[0]
  for k in range(64):
   t=d+k+1
   if t<len(a) and t<len(b):o[k]+=1;h[k]+=int(a[t]==b[t])
 return h,o
ANCH={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def structure(S,H):
 maps=[dict(h['arrows']) for h in H];extras=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCH for h in H];adj=collections.defaultdict(list);off=collections.defaultdict(set);edges=[]
 for i,h in enumerate(H):
  f=maps[i]; assert len(f)==len(h['arrows']) and len(set(f.values()))==len(f)
  assert all(f[x]==y for x,y in zip(S[h['i']][h['start']:h['end']],S[h['j']][h['other_start']:h['other_end']]))
  off[h['i'],h['j']].add(h['offset'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*i),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{y:x for x,y in f.items()},2*i+1)]:adj[e[0]].append(e);edges.append(e)
 nc=0
 for i,j in itertools.combinations(range(len(H)),2):
  if not (extras[i] or extras[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys()&g.keys():
   if g[x] in f and f[x] in g:nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for a,b,lo,hi,shift,f,_ in edges:
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or shift+v[4]+w[4]:continue
    l=max(lo,v[2]-shift,w[2]-shift-v[4]);h=min(hi,v[3]-shift,w[3]-shift-v[4])
    if l>=h:continue
    checks=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])];bad+=checks.count(False)
    if all(checks):best=max(best,len(checks))
 found=nodes=0;unknown=False
 def visit(root,node,seen,shift,lo,hi,first,last,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[node]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-shift);h=min(hi,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=69:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=69:break
  if unknown or found>=69:break
 return dict(passages=len(H),extras=sum(extras),max_offsets=max(map(len,off.values()),default=0),closures=found,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if found>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=bad)
def predicate(r):
 h,o=r['lag_counts'],r['opportunities'];s=sum(h[:32]);a=sum(o[:4]);d=sum(o[4:8]);B=45<=s<=95;A=(144*sum(h[:4])<=6*a) if a else None;D=(144*sum(h[4:8])>=8*d) if d else None
 J=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 R=B and A is True and D is True
 return dict(J=J,B=B,A=A,D=D,R=R,C=J and R,J6=J and r['max_offsets']>=4,C6=J and R and r['max_offsets']>=4,S2=s)
def cp(k,n):return None if not n else [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def table(rows,x,y):return [[sum(not r[x] and not r[y] for r in rows),sum(not r[x] and r[y] for r in rows)],[sum(r[x] and not r[y] for r in rows),sum(r[x] and r[y] for r in rows)]]
def summary(rows):
 n=len(rows);J=sum(r['J'] for r in rows);R=sum(r['R'] for r in rows);C=sum(r['C'] for r in rows); t={v:table(rows,'J',v) for v in ('R','B','A','D')};tab=t['R']; odds=tab[0][0]*tab[1][1]/(tab[0][1]*tab[1][0]) if tab[0][1]*tab[1][0] else None
 patterns={''.join(map(str,p)):sum(tuple(bool(r[v]) for v in ('B','A','D'))==p for r in rows) for p in itertools.product((False,True),repeat=3)}
 joint=[r for r in rows if r['J']];jp={''.join(map(str,p)):sum(tuple(bool(r[v]) for v in ('B','A','D'))==p for r in joint) for p in itertools.product((False,True),repeat=3)}
 gate_stats={}
 for gate,tab0 in t.items():
  a,b=tab0[0];c,d=tab0[1];g=b+d
  gate_stats[gate]=dict(covariance=d/n-(J/n)*(g/n) if n else None,conditional_rate_difference=(d/J-b/(n-J)) if J and n>J else None,odds_ratio=(a*d/(b*c)) if b*c else None)
 return dict(gate_stats=gate_stats,n=n,J=J,R=R,C=C,C_given_J=C/J if J else None,J_given_R=C/R if R else None,covariance=C/n-(J/n)*(R/n) if n else None,conditional_R_difference=(C/J-(R-C)/(n-J)) if J and n>J else None,odds_ratio=odds,independence_reference=J*R/n**2 if n else None,observed_C_rate=C/n if n else None,corner_interval_nominal=cp(C,n),patterns=patterns,patterns_given_J=jp,tables=t,J6=sum(r['J6'] for r in rows),C6=sum(r['C6'] for r in rows))
def writer(data):
 lines=['|Group|n|J|R|C|C/J|J/R|cov(J,R)|odds ratio|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
 def fmt(v):return 'undefined' if v is None else f'{v:.4f}' if isinstance(v,float) else str(v)
 for k,v in sorted(data.items()):lines.append('|'+k+'|'+'|'.join(fmt(v[x]) for x in ('n','J','R','C','C_given_J','J_given_R','covariance','odds_ratio'))+'|')
 return '\n'.join(lines)+'\n'
def render_status(data, failure=None):
 return "FAILED: "+failure+"\n" if failure else writer(data)
def physical(q):
 k=q['key'];n=len(k['deck']); inv=[]
 for a in k['actions']:
  z=[0]*n
  for i,x in enumerate(a):z[x]=i
  inv.append(z)
 def run(seq,decode):
  pos=[0]*n
  for site,x in enumerate(k['deck']):pos[x]=site
  history=[];last=None;out=[]
  for val in seq:
   shift=sum(history) if k['kind']=='LF4' else 0;A=len(k['read']);sites=[k['read'][(shift-a)%A] if k['kind']=='LF4' else k['read'][a] for a in range(A)]
   if last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
   a=sites.index(pos[val]) if decode else val;c=val if decode else pos.index(sites[a]);out.append(a if decode else c);pos=[inv[a][p] for p in pos]
   if k['kind']=='LF4':history=(history+[a])[-3:]
   last=c
  return out
 for p,s in zip(q['pt'],q['S']):assert run(p,False)==s and run(s,True)==p
 return sum(map(len,q['S']))
def verify(q,r,do_structure=True):
 h,o=windows(q['S']);h2,o2=windows2(q['S']);assert (h,o)==(h2,o2)==(r['lag_counts'],r['opportunities'])
 if do_structure:
  z=structure(q['S'],q['H'])
  for k in z:assert z[k]==r[k],(q['trial'],q['id'],k,z[k],r[k])
 else:z={k:r[k] for k in ('passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures')}
 z.update(lag_counts=h,opportunities=o);return predicate(z)
def fixtures():
 clock('fixtures_before');base=dict(passages=18,extras=13,max_offsets=4,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,lag_counts=[0]*64,opportunities=[36]*64)
 cases=[]
 def row(B,A,D):
  z=dict(base);h=[0]*64;h[0]=6 if A else 7;h[4]=8 if D else 7;h[8]=(45 if B else 44)-h[0]-h[4];z['lag_counts']=h;return z
 for B,A,late in itertools.product((False,True),repeat=3):
  z=row(B,A,late);v=predicate(z);assert (v['B'],v['A'],v['D'],v['R'])==(B,A,late,B and A and late);cases.append(dict(input=z,expected=dict(B=B,A=A,D=late,R=B and A and late)))
 for s in (44,45,95,96):
  z=row(True,True,True);z['lag_counts'][8]+=s-45;assert predicate(z)['B']==(45<=s<=95)
 for a,h,expected,gate in [(24,1,True,'A'),(24,2,False,'A'),(24,2,True,'D'),(24,1,False,'D'),(0,0,None,'A'),(0,0,None,'D')]:
  z=row(True,True,True);start=0 if gate=='A' else 4;z['opportunities'][start:start+4]=[a,0,0,0];z['lag_counts'][start:start+4]=[h,0,0,0];assert predicate(z)[gate] is expected
  if a==0:assert not predicate(z)['R']
 z=row(True,True,True);z['max_offsets']=3;assert predicate(z)['J'] and not predicate(z)['J6'];z['closure_status']='UNKNOWN';assert not predicate(z)['J'];z['closure_status']='AT_LEAST';z['triangle_failures']=1;assert not predicate(z)['J']
 def rr(j,r):return dict(J=j,R=r,C=j and r,B=r,A=r,D=r,J6=j,C6=j and r)
 independent=[rr(j,r) for j,r in [(False,False),(False,True),(True,False),(True,True)] for _ in range(4)]
 associated=[rr(j,r) for j,r in [(False,False),(True,True)] for _ in range(8)]
 x,y=summary(independent),summary(associated);assert x['tables']['R']==[[4,4],[4,4]] and y['tables']['R']==[[8,0],[0,8]];assert (x['covariance'],y['covariance'],x['C_given_J'],y['C_given_J'],(y['C']-x['C'])/16)==(0,.25,.5,1,.25)
 payload={'independent':x,'associated':y,'empty':summary([]),'zero':summary([rr(False,False)])};roundtrip=json.loads(json.dumps(payload,sort_keys=False));text=writer(roundtrip);assert 'undefined' in text and payload['zero']['corner_interval_nominal'][1]>0 and 'associated' in text and render_status(payload,'fixture disagreement')=='FAILED: fixture disagreement\n'
 save(D/'FIXTURE_RESULTS.json',dict(pattern_cases=cases,fixtures=payload,paired_C_difference=.25,status='PASS'));(D/'FIXTURE_TABLE.md').write_text(text);clock('fixtures_checkpoint')
def main():
 fixtures();clock('authentication_before');jobs=json.loads((SRC/'jobs.json').read_text());packets=read(SRC/'packets.jsonl');scores=read(SRC/'scores.jsonl');assert len(jobs)==len(packets)==len(scores)==512
 qs={(q['trial'],q['id']):q for q in packets};rs={(r['trial'],r['id']):r for r in scores};assert len(qs)==len(rs)==512 and set(qs)==set(rs)=={(j['trial'],j['id']) for j in jobs};trials=sorted({t for t,a in qs});assert len(trials)==256 and all((t,a) in qs for t in trials for a in ('K0','LF4_TC6'))
 assert collections.Counter(q['language'] for q in packets)=={'en':256,'fi':256} and all(not q['control'] and q['stage']=='main' for q in packets)
 for t in trials:
  a,b=qs[t,'K0'],qs[t,'LF4_TC6'];assert a['pt']==b['pt'] and a['book']==b['book'] and a['language']==b['language']
 clock('authentication_checkpoint');chosen=[next(t for t in trials if qs[t,'K0']['language']==lang and t not in used) for used,lang in []] # selected deterministically below
 chosen=[]
 for lang in ('en','fi'):
  chosen.extend([t for t in trials if qs[t,'K0']['language']==lang][:2])
 clock('pilot_before');start=time.monotonic();chars=0
 for t in chosen:
  for a in ('K0','LF4_TC6'):q=qs[t,a];verify(q,rs[t,a]);chars+=physical(q)
 pilot=time.monotonic()-start;forecast=2*pilot*64+pilot*2+1200;elapsed=clock('pilot_checkpoint');save(D/'PILOT.json',dict(trials=chosen,carriers=8,characters=chars,seconds=pilot,forecast_seconds=forecast,scope='two extrapolated censuses plus eight-block validation and 1200-second reserve',status='PASS' if forecast<5400 and forecast<10800-elapsed else 'UNPOWERED_RUNTIME'))
 if forecast>=5400 or forecast>=10800-elapsed:return
 clock('census_before');start=time.monotonic();rows=[]
 for q in packets:
  t,a=q['trial'],q['id'];p=verify(q,rs[t,a]);rows.append(dict(trial=t,id=a,language=q['language'],book=q['book'],**p))
  if len(rows)%128==0:clock('census_'+str(len(rows)))
 sec=time.monotonic()-start;elapsed=clock('census_checkpoint');forecast=2*sec+pilot*2+1200;save(D/'RUNTIME.json',dict(census_seconds=sec,forecast_seconds=forecast,status='PASS' if forecast<5400 and forecast<10800-elapsed else 'UNPOWERED_RUNTIME'))
 if forecast>=5400 or forecast>=10800-elapsed:return
 (G/'predicates.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows));data={}
 for lang in ('all','en','fi'):
  for a in ('K0','LF4_TC6'):data[lang+' / '+a]=summary([r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)])
 assert (data['all / K0']['J'],data['all / LF4_TC6']['J'],data['all / K0']['C'],data['all / LF4_TC6']['C'])==(128,59,14,20)
 by={(r['trial'],r['id']):r for r in rows};contrasts={}
 for v in ('J','R','C'):
  lf=[t for t in trials if by[t,'LF4_TC6'][v] and not by[t,'K0'][v]];k=[t for t in trials if by[t,'K0'][v] and not by[t,'LF4_TC6'][v]];contrasts[v]=dict(LF_only=lf,K0_only=k,difference=(len(lf)-len(k))/256)
 # whole paired blocks, resampled independently within the observed fixed language/book strata
 strata=collections.defaultdict(list)
 for t in trials:
  q=qs[t,'K0'];strata[(q['language'],str(q['book']['id']))].append(t)
 rng=random.Random(617);boots={v:[] for v in ('J','R','C')};cond=[]
 for _ in range(5000):
  ts=[rng.choice(vals) for vals in strata.values() for _ in vals]
  for v in boots:boots[v].append(sum(int(by[t,'LF4_TC6'][v])-int(by[t,'K0'][v]) for t in ts)/256)
  a=[by[t,'LF4_TC6'] for t in ts];b=[by[t,'K0'] for t in ts];sa=summary(a);sb=summary(b)
  if sa['C_given_J'] is not None and sb['C_given_J'] is not None:cond.append(sa['C_given_J']-sb['C_given_J'])
 def interval(x):
  x.sort();return [x[int(.025*(len(x)-1))],x[int(.975*(len(x)-1))]] if x else None
 for v in boots:contrasts[v]['bootstrap95']=interval(boots[v])
 contrasts['conditional_C_given_J_difference']=dict(observed=data['all / LF4_TC6']['C_given_J']-data['all / K0']['C_given_J'],bootstrap95=interval(cond),valid=len(cond),replicates=5000)
 save(D/'TABLES.json',data);save(D/'PAIRED.json',dict(contrasts=contrasts,strata={str(k):len(v) for k,v in strata.items()},seed=617,replicates=5000));(D/'TABLES.md').write_text(writer(data));clock('tables_checkpoint')
 # balanced re-export of saved blocks into empty owned storage and independently recount
 clock('validation_before'); selected=[]
 for lang in ('en','fi'):selected.extend([t for t in trials if qs[t,'K0']['language']==lang][:4])
 out=G/'reexport';out.mkdir(exist_ok=False);subset=[q for q in packets if q['trial'] in selected];(out/'packets.jsonl').write_text(''.join(json.dumps(q,sort_keys=True)+'\n' for q in subset));ch=0
 for q in read(out/'packets.jsonl'):
  t,a=q['trial'],q['id'];p=verify(q,rs[t,a]);assert p=={k:by[t,a][k] for k in p};ch+=physical(q)
 reconstructed=read(G/'predicates.jsonl');rebuilt={}
 for lang in ('all','en','fi'):
  for a in ('K0','LF4_TC6'):rebuilt[lang+' / '+a]=summary([r for r in reconstructed if r['id']==a and (lang=='all' or r['language']==lang)])
 assert json.loads(json.dumps(rebuilt,sort_keys=True))==json.loads((D/'TABLES.json').read_text());save(D/'VALIDATION.json',dict(status='PASS',independent_lag_carriers=512,balanced_reexport_trials=selected,physical_carriers=16,characters=ch,rebuild='canonical parsed JSON identical',historical_counts='59/128 J and 20/14 C reproduced',limitation='Re-export is from authenticated saved packets; not a regeneration from source/key draws.'))
 clock('validation_checkpoint')
if __name__=='__main__':main()
