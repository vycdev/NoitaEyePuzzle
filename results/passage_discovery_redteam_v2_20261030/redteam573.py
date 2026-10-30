import json,random,time,datetime,collections,math,sys,itertools,hashlib,os
from pathlib import Path
P=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main')
T={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def clock(stage):
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'monotonic':time.monotonic()})+'\n')
def dump(name,x): (P/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def norm(x):return json.dumps(json.loads(json.dumps(x,allow_nan=False)),sort_keys=True,separators=(',',':'))
def lcp(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def detect(S,minimum=24,cut='independent',quality_first=False,den=4,rep=3):
 cuts=[max((lcp(s,t) for t in S[:i]),default=0) for i,s in enumerate(S)]; hits=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; ci,cj=(cuts[i],cuts[j]) if cut=='independent' else (lcp(a,b),)*2
   for d in range(1-len(a),len(b)):
    lo=max(ci,cj-d,0,-d);hi=min(len(a),len(b)-d)
    if hi-lo<minimum:continue
    # Incremental right endpoint and reversible multisets for each diagonal.
    end=lo; prev=lo-1; f={};r={};freq={};same=0; candidates=[]
    for start in range(lo,hi):
     while end<hi:
      x,y=a[end],b[end+d]
      if (x in f and f[x]!=y) or (y in r and r[y]!=x):break
      f[x]=y;r[y]=x;freq[x]=freq.get(x,0)+1;same+=x==y;end+=1
     n=end-start
     if not quality_first:
      if end>prev and n>=minimum and den*same<=n and n-len(f)>=rep:
       hits.append(dict(i=i,j=j,start=start,end=end,other_start=start+d,other_end=end+d,offset=d,length=n,strength=n-len(f),distinct=len(f),literal_equalities=same,arrows=[list(t) for t in sorted(f.items())]))
      prev=end
     else:
      # Longest quality-passing prefix for this start, even if maximal fails quality.
      if n>=minimum:
       eq=0; seen=set();best=None
       for z in range(start,end):
        eq+=a[z]==b[z+d];seen.add(a[z]);length=z-start+1
        if length>=minimum and eq*den<=length and length-len(seen)>=rep:best=z+1
       if best is not None:candidates.append((start,best))
     if start<end:
      x,y=a[start],b[start+d];freq[x]-=1;same-=x==y
      if not freq[x]:del freq[x];del f[x];del r[y]
     else:end=start+1
    if quality_first:
     furthest=-1
     for start,end in candidates:
      if end<=furthest:continue
      furthest=end; pairs=sorted(set(zip(a[start:end],b[start+d:end+d]))); n=end-start;eq=sum(x==y for x,y in zip(a[start:end],b[start+d:end+d]))
      hits.append(dict(i=i,j=j,start=start,end=end,other_start=start+d,other_end=end+d,offset=d,length=n,strength=n-len(pairs),distinct=len(pairs),literal_equalities=eq,arrows=[list(t) for t in pairs]))
 return sorted(hits,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']))
def canon(H):return sorted(H,key=lambda h:(h['i'],h['j'],h['start'],h['other_start'],h['length']))
def eye():
 m=json.loads(Path('data/derived/messages.json').read_text())['messages'];return [m[f'{side}{n}']['values'][1:] for n in range(1,6) for side in (('east','west') if n<5 else ('east',))]
def fixture(k,n=24):
 rng=random.Random(565+k*100+n);S=[]
 for z in range(k):
  a=[z]+rng.sample([x for x in range(40) if x!=z],n-4);a+=a[:3]; b=[x+40 for x in a];S.extend([a,b])
 return S

# Independent graph recount from step 559; discovery above is newly written.
def decide(g,threshold=T):
 out={}
 for name,minimum in threshold.items():
  if name=='closures' and (g['closure_status']=='UNKNOWN' or (g['closure_status']=='AT_LEAST' and g[name]<minimum)):out[name]=None
  else:out[name]=g[name]>=minimum and (name!='triangle_agreements' or g['triangle_failures']==0)
 joint=False if False in out.values() else None if None in out.values() else True
 return {'hits':out,'joint':joint}
def truth():
 rows=[]; base=dict(T,closure_status='EXACT',triangle_failures=0)
 for name,t in T.items():
  for d in (-1,0,1):
   g=dict(base);g[name]=t+d; expected={n:(False if n==name and d==-1 else True) for n in T}
   rows.append({'case':f'{name} {d:+}', 'input':g,'expected':{'hits':expected,'joint':d>=0}})
 for name,updates,expect in [('unknown',{'closure_status':'UNKNOWN'},None),('lower_bound',{'closure_status':'AT_LEAST','closures':68},None),('conflict',{'triangle_failures':1},False)]:
  g=dict(base,**updates); e={n:True for n in T};e['closures' if name!='conflict' else 'triangle_agreements']=expect
  rows.append({'case':name,'input':g,'expected':{'hits':e,'joint':expect}})
 for row in rows:
  row['actual']=decide(row['input']);assert eq(row['actual'],row['expected']),row
 mutations=[]
 for a,b in itertools.combinations(T,2):
  mutated=dict(T);mutated[a],mutated[b]=T[b],T[a]
  detected=any(not eq(decide(r['input'],mutated),r['expected']) for r in rows)
  mutations.append({'swap':[a,b],'expected':True,'actual':detected});assert eq(detected,True)
 return {'rows':rows,'mutations':mutations,'expected_rows':21,'expected_mutations_detected':15}
def count(S,H):
 maps=[dict(h['arrows']) for h in H]; offsets=collections.defaultdict(set); adj=collections.defaultdict(list); directed=[]
 extra=[(h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS for h in H]
 for i,(h,m) in enumerate(zip(H,maps)):
  offsets[h['i'],h['j']].add(h['offset'])
  f=(h['i'],h['j'],h['start'],h['end'],h['offset'],m,2*i)
  b=(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in m.items()},2*i+1)
  for edge in (f,b):adj[edge[0]].append(edge);directed.append(edge)
 nc=0
 for i,f in enumerate(maps):
  for j in range(i):
   g=maps[j]
   if not (extra[i] or extra[j]):continue
   for x in f.keys() & g.keys():
    if g[x] in f and f[x] in g: nc+=f[g[x]]!=g[f[x]]
 best=bad=0
 for e in directed:
  a,b,lo,hi,d,f,_=e
  for v in adj[b]:
   if v[1]==a:continue
   for w in adj[v[1]]:
    if w[1]!=a or d+v[4]+w[4]!=0:continue
    l=max(lo,v[2]-d,w[2]-d-v[4]);h=min(hi,v[3]-d,w[3]-d-v[4])
    if l>=h:continue
    values=[w[5][v[5][f[x]]]==x for x in set(S[a][l:h])]
    bad+=sum(not x for x in values)
    if all(values):best=max(best,len(values))
 # Enumerate simple cycles once, with root as smallest vertex and directed-edge reversal deduplication.
 found=0; nodes=0; unknown=False
 def visit(root,vertex,seen,shift,low,high,first,previous,depth):
  nonlocal found,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for e in adj[vertex]:
   if e[6]==(previous^1):continue
   l=max(low,e[2]-shift); h=min(high,e[3]-shift)
   if l>=h:continue
   if e[1]==root:
    if depth+1<=8 and shift+e[4]==0 and first<(e[6]^1):found+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    visit(root,e[1],seen|{e[1]},shift+e[4],l,h,first,e[6],depth+1)
   if unknown or found>=70:return
 for root in range(len(S)):
  for e in adj[root]:
   if e[1]>root:visit(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or found>=70:break
  if unknown or found>=70:break
 return {'passages':len(H),'extras':sum(extra),'max_offsets':max(map(len,offsets.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','noncommuting':nc,'triangle_agreements':best,'triangle_failures':bad}
def compact(H):
 return sorted([[h['i'],h['j'],h['start'],h['other_start'],h['length'],h['arrows']] for h in H])
def oracle(S,minimum=24,cut='independent',after=False,den=4,rep=3):
 out=[];cuts=[max((lcp(s,t) for t in S[:i]),default=0) for i,s in enumerate(S)]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   A,B=S[i],S[j];ci,cj=(cuts[i],cuts[j]) if cut=='independent' else (lcp(A,B),)*2
   for d in range(1-len(A),len(B)):
    lo=max(ci,cj-d,0,-d);hi=min(len(A),len(B)-d); windows=[]
    for x in range(lo,hi):
     f={};r={};eq=0
     for end in range(x,hi):
      a,b=A[end],B[end+d]
      if (a in f and f[a]!=b) or (b in r and r[b]!=a):break
      f[a]=b;r[b]=a;eq+=a==b;n=end+1-x
      if n>=minimum and den*eq<=n and n-len(f)>=rep:windows.append((x,end+1,sorted(f.items())))
    for x,y,ar in windows:
     if after:
      if any(u<=x and v>=y and (u<x or v>y) for u,v,_ in windows):continue
     else:
      def valid(u,v):
       ab=list(zip(A[u:v],B[u+d:v+d]));return len(set(a for a,b in ab))==len(set(ab))==len(set(b for a,b in ab))
      if x>lo and valid(x-1,y):continue
      if y<hi and valid(x,y+1):continue
     out.append([i,j,x,x+d,y-x,[list(z) for z in ar]])
 return sorted(out)
def controls():
 expectation_log=P/'generated'/'control_expectations.jsonl';expectation_log.parent.mkdir(exist_ok=True);expectation_log.write_text('')
 def record(kind,expected):
  with expectation_log.open('a') as f:f.write(json.dumps({'kind':kind,'expected':expected},sort_keys=True)+'\n')
 expected={'ternary_pairs':132496,'binary_triples':4096,'carrier_cases':16,'extra_cases':3,'plant_counts':[0,3,10,0,0]};dump('CONTROL_EXPECTED.json',expected)
 seq=[z for n in range(6) for z in itertools.product(range(3),repeat=n)];n=0
 for a in seq:
  for b in seq:
   for rep in (0,1):
    for den in (1,4):
     for cut in ('independent','pair'):
      for after in (False,True):
       assert compact(detect([a,b],2,cut,after,den,rep))==oracle([a,b],2,cut,after,den,rep),(a,b,den,rep,cut,after)
   n+=1
 clock('ternary_complete')
 for S in itertools.product(list(itertools.product(range(2),repeat=4)),repeat=3):
  for cut in ('independent','pair'):
   for after in (False,True):assert compact(detect(S,2,cut,after,4,1))==oracle(S,2,cut,after,4,1)
 clock('binary_complete')
 rng=random.Random(377000000);lens=[98,102,117,101,136,123,118,119,113]
 def base():return [[rng.randrange(83) for _ in range(n)] for n in lens]
 S=base();v=[k%12 for k in range(30)];S[0][:30]=v;S[1][:30]=v;S[2][:30]=[x+30 for x in v]
 a=list(range(21))+[0,1,2]+list(range(21,45));b=[v+50 for v in a[:24]]+a[24:]
 for k in range(12,18):b[k]=a[k]
 S[3][10:58]=a;S[4][12:60]=b;S[3][9]=a[0];S[4][11]=b[0]+1
 rows=[]
 for t in range(16):
  bodies=S if t==0 else [([0,1]*70)[:n] for n in lens]
  if 1<=t<=5:
   bodies=base();length=(23,24,25,24,24)[t-1];aa=list(range(length));aa[-3:]=aa[:3];bb=[x+40 for x in aa]
   if t in (4,5):
    for q in range(9,9+(6 if t==4 else 7)):bb[q]=aa[q]
   x=lens[0]-length;y=lens[1]-length;bodies[0][x:]=aa;bodies[1][y:]=bb;bodies[0][x-1]=aa[0];bodies[1][y-1]=bb[0]+1
  rows.append(bodies)
 rng=random.Random(377000099)
 for typ in ('forward','reverse','overlap'):
  S=[[rng.randrange(83) for _ in range(n)] for n in lens]
  if typ=='overlap':
   a=list(range(27))+[0,1,2];a[20:23]=[3,4,5];b=[x+40 for x in a];b[-3:]=[71,72,73];S[0][:30]=a;S[1][:30]=b
  else:
   a=list(range(21))+[0,1,2];b=[x+40 for x in a];S[0][:24]=a;S[1][:24]=b
   if typ=='forward':S[0][24]=a[0];S[1][24]=b[0]+1
   else:S[0][24]=30;S[1][24]=b[0]
  rows.append(S)
 carrier=[]
 for idx,S in enumerate(rows):
  results={}
  for cut in ('independent','pair'):
   for after in (False,True):
    e=oracle(S,24,cut,after);record('carrier_%d_%s_%s'%(idx,cut,after),e);a=compact(detect(S,24,cut,after));assert a==e,(idx,cut,after,e,a);results[cut+str(after)]=e
  carrier.append(results)
 clock('carriers_complete')
 # Unique pair alphabets and independent backgrounds avoid accidental cross-pair matches.
 def plant(k,length=24):
  rng=random.Random(57300+k*100+length); S=[[100000+z*1000+i for i in range(45)] for z in range(max(2,2*k))]
  for s in S:rng.shuffle(s)
  for z in range(k):
   # Distinct repeat patterns: the three repeated positions encode the pair ID.
   a=list(range(21))+[z//7,(z%7)+7,20];b=[x+100 for x in a]
   S[2*z][10:10+length]=[z*1000+x for x in a[:length]];S[2*z+1][10:10+length]=[z*1000+x for x in b[:length]]
  return S
 plants=[plant(0),plant(3),plant(10)];null=plant(10)
 for s in null:random.Random(573+s[0]).shuffle(s)
 plants += [null,plant(1,23)];actual=[];proof=[]
 for S,e in zip(plants,expected['plant_counts']):
  ref=oracle(S);proof.append(ref);assert len(ref)==e,(e,len(ref));record('plant_count_%d'%e,ref);h=compact(detect(S));assert h==ref;actual.append(len(h))
 dump('CONTROLS.json',{'expected':expected,'actual':{'ternary_pairs':n,'binary_triples':4096,'carrier_cases':16,'extra_cases':3,'plant_counts':actual},'carrier_expected_passages':carrier,'plant_oracle_passages':proof,'pass':True})
 clock('stage1_pass')
def source_rows(n=384):
 with (SRC/'raw.jsonl').open() as f:
  return [json.loads(line) for _,line in zip(range(n),f)]
def run_recount(n=384):
 rows=source_rows(n);scores=[json.loads(x) for x in (SRC/'scores.jsonl').open()][:n];out=[];errors=[]
 for idx,(q,s) in enumerate(zip(rows,scores)):
  H=detect(q['S']); expected=compact(q['H']);actual=compact(H)
  if actual!=expected:errors.append({'index':idx,'trial':q['trial'],'canonical':expected,'independent':actual})
  g=count(q['S'],H);d=decide(g)
  out.append({'trial':q['trial'],'canonical_count':len(expected),'independent_count':len(actual),'passages_match':actual==expected,'graph':g,'hits':d['hits'],'joint':d['joint']})
  if idx%32==31:print('recount',idx+1,flush=True)
 totals={name:sum(x['hits'][name] is True for x in out) for name in T};joint=sum(x['joint'] is True for x in out)
 return {'groups':out,'disagreement_groups':len(errors),'disagreement_rate':len(errors)/len(out),'first_ten_disagreements':errors[:10],'pass_counts':totals,'joint':joint,'expected_559':{'pass_counts':dict(zip(T,[359,377,369,347,366,192])),'joint':179},'verdict':'PASSAGE_DISCREPANCY' if len(errors)/len(out)>.02 or abs(joint-179)>3 else 'DETECTOR_AGREES'}
def offsets(H):
 pairs=collections.defaultdict(set)
 for h in H:pairs[(h['i'],h['j'])].add(h['offset'])
 return {f'{i},{j}':sorted(v) for (i,j),v in sorted(pairs.items())}
def sensitivity():
 rows=source_rows(); E=eye(); result=[];threshold_hist=None;eye_offsets=None
 # Maximal-before-quality candidates do not depend on the minimum length: filter the 22 scan.
 cache={(cut,idx):detect(q['S'],22,cut) for cut in ('independent','pair') for idx,q in enumerate(rows)}
 ecache={cut:detect(E,22,cut) for cut in ('independent','pair')}
 for minimum in (22,23,24,25,26):
  for cut in ('independent','pair'):
   eh=[h for h in ecache[cut] if h['length']>=minimum];eg=count(E,eh);ed=decide(eg);groups=[];hist=collections.Counter()
   for idx,q in enumerate(rows):
    h=[h for h in cache[cut,idx] if h['length']>=minimum];g=count(q['S'],h);d=decide(g);groups.append(d);hist[g['max_offsets']]+=1
   passes={name:sum(z['hits'][name] is True for z in groups) for name in T};joint=sum(z['joint'] is True for z in groups)
   result.append({'minimum':minimum,'cut':cut,'eye_graph':eg,'eye_margins':{k:eg[k]-v for k,v in T.items()},'eye_hits':ed['hits'],'k0_pass_counts':passes,'k0_joint':joint,'k0_n':len(rows)})
   if minimum==24 and cut=='independent':threshold_hist=hist;eye_offsets=offsets(eh)
   print('sensitivity',minimum,cut,joint,flush=True)
 baseline=next(x for x in result if x['minimum']==24 and x['cut']=='independent');fragile=False;reasons=[]
 for cut in ('independent','pair'):
  base=next(x for x in result if x['minimum']==24 and x['cut']==cut)
  for m in (23,25):
   r=next(x for x in result if x['minimum']==m and x['cut']==cut)
   lost=[k for k in T if base['eye_hits'][k] is True and r['eye_hits'][k] is not True]
   change=abs(r['k0_joint']-base['k0_joint'])/base['k0_joint'] if base['k0_joint'] else None
   if lost or (change is not None and change>.25):fragile=True;reasons.append({'minimum':m,'cut':cut,'lost_eye_floors':lost,'relative_joint_change':change})
 dump('SENSITIVITY.json',{'rows':result,'verdict':'DEFINITION_FRAGILE' if fragile else 'DEFINITION_ROBUST','reasons':reasons,'joint_change_denominator':'same cut at length 24'})
 hist=dict(sorted(threshold_hist.items())); eye_max=max(map(len,eye_offsets.values()),default=0)
 dump('OFFSET_FLOOR.json',{'k0_max_distinct_signed_offsets_histogram':hist,'k0_n':len(rows),'k0_exactly_four':hist.get(4,0),'k0_fraction_exactly_four':hist.get(4,0)/len(rows),'k0_pass_counts':{str(t):sum(v for k,v in hist.items() if k>=t) for t in (3,4,5)},'eye_signed_offsets_by_pair':eye_offsets,'eye_max_distinct_signed_offsets':eye_max,'eye_pass':{str(t):eye_max>=t for t in (3,4,5)},'verdict':'OFFSET_FLOOR_NONDISCRIMINATING' if sum(v for k,v in hist.items() if k>=4)/len(rows)>=.95 and eye_max==4 else 'OFFSET_FLOOR_CRITERION_NOT_MET'})
def add_offset_details():
 path=P/'OFFSET_FLOOR.json';o=json.loads(path.read_text());groups=[];total=collections.Counter()
 for q in source_rows():
  pairs=offsets(q['H'])
  for values in pairs.values():total.update(values)
  groups.append({'trial':q['trial'],'pair_offsets':pairs})
 o['k0_signed_offset_occurrences_across_pair_sets']={str(k):v for k,v in sorted(total.items())}
 o['k0_pair_offsets_by_group']=groups;dump('OFFSET_FLOOR.json',o)
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='recount':
  clock('stage2_start');x=run_recount();dump('RECOUNT.json',x);clock('stage2_'+x['verdict']);print(x['verdict'],x['pass_counts'],x['joint'])
 elif mode=='sensitivity':clock('stage3_start');sensitivity();add_offset_details();clock('stage3_complete')
 elif mode=='rebuild':
  clock('stage4_start');a=run_recount(32);old=json.loads((P/'RECOUNT.json').read_text());ok=norm(a['groups'])==norm(old['groups'][:32]);dump('REBUILD.json',{'groups':32,'canonical_json_matches':ok,'controls_rebuilt':False});clock('stage4_groups_complete');assert ok
