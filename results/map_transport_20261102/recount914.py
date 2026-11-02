"""Independent partition-signature/BFS recount; no production map functions imported."""
import sys
sys.dont_write_bytecode = True
from common901 import *
from scipy.stats import beta,binom,fisher_exact
import itertools,random
EVENTS=['P_MAPW','C_MAPW','LATE5','P_joint','C_joint'];MACHINES=['I_ARC','K_N1'];MF=559/4096*.5*168/512

def sig(a):
 d={};return tuple(d.setdefault(x,len(d))for x in a)
def prefix(a,b):
 k=0
 while k<min(len(a),len(b))and a[k]==b[k]:k+=1
 return k

def cipher_windows(ct):
 cut=[max((prefix(ct[i],ct[j])for i in range(j)),default=0)for j in range(9)];ix=[]
 for j,b in enumerate(ct):
  d=collections.defaultdict(list)
  for t in range(cut[j],len(b)-23):d[sig(b[t:t+24])].append(t)
  ix.append(d)
 hits=set()
 for i,j in itertools.combinations(range(9),2):
  a,b=ct[i],ct[j]
  for part,starts in ix[i].items():
   for s in starts:
    for t in ix[j].get(part,[]):
     d=t-s;begin=max(cut[i],cut[j]-d);end=min(len(a),len(b)-d);f={};g={};q=s;lit=0
     while q<end:
      x,y=a[q],b[q+d]
      if(x in f and f[x]!=y)or(y in g and g[y]!=x):break
      f[x]=y;g[y]=x;lit+=x==y;q+=1
     n=q-s
     if n<24 or n-len(f)<3 or 4*lit>n:continue
     if s>begin:
      x,y=a[s-1],b[t-1]
      if(x not in f or f[x]==y)and(y not in g or g[y]==x):continue
     hits.add((i,j,s,q,d))
 return sorted(hits)

def plain_windows(pt,tree,kind):
 # Independent24-word lookup. Unlike cipher signatures these are literal tuples.
 gram=collections.defaultdict(list)
 for b,row in enumerate(pt):
  for s in range(len(row)-23):gram[tuple(row[s:s+24])].append((b,s))
 fork={(a,b):f for a,b,f in tree};out=set()
 for occ in gram.values():
  for(a,s),(b,t)in itertools.combinations(occ,2):
   if a==b:continue
   if a>b:a,b,s,t=b,a,t,s
   d=t-s
   if kind=='all_nonzero':
    if d==0:continue
    if s and t and pt[a][s-1]==pt[b][t-1]:continue
   else:
    f=fork[a,b]
    if s<f or t<f:continue
    if s>f and t>f and pt[a][s-1]==pt[b][t-1]:continue
   end=s+24
   while end<len(pt[a])and end+d<len(pt[b])and pt[a][end]==pt[b][end+d]:end+=1
   out.add((a,b,s,end,d))
 return sorted(out)

def metrics(ws,front):
 # Merge via independently grouped endpoints; graph via BFS, no union-find.
 intervals=collections.defaultdict(list);adj=collections.defaultdict(set)
 for a,b,s,e,d in ws:
  intervals[a,b,d].append((s,e))
  for k in range(s,e):x=(a,k);y=(b,k+d);adj[x].add(y);adj[y].add(x)
 M=0
 for spans in intervals.values():
  last=None
  for s,e in sorted(spans):
   if last is None or s>=last:M+=1;last=e
   else:last=max(last,e)
 seen=set();classes=[]
 for x in adj:
  if x in seen:continue
  seen.add(x);stack=[x];component=[]
  while stack:
   y=stack.pop();component.append(y)
   for z in adj[y]:
    if z not in seen:seen.add(z);stack.append(z)
  classes.append(component)
 R=sum(map(len,classes));J=len(classes);largest=max(map(len,classes),default=0);used={a for c in classes for a,k in c};unused=9-len(used);conf=all(any({a for a,k in c}<=set(g)for g in front)for c in classes)
 tests=dict(M=M>=12,largest=largest<=5,unused=unused>=2,confinement=conf,R=327<=R<=399,J=100<=J<=122)
 return dict(MAPW=all(tests.values()),M=M,R=R,J=J,largest=largest,unused=unused,confined=conf,failures=[k for k,v in tests.items()if not v])

def late(ct):
 lag=[0]*64;gap=[0]*11;doubles=0
 for a,b in itertools.combinations(ct,2):
  f=prefix(a,b)
  if f==0 or f==min(len(a),len(b)):continue
  for l in range(1,65):
   if f+l<min(len(a),len(b)):lag[l-1]+=a[f+l]==b[f+l]
 for row in ct:
  doubles+=sum(x==y for x,y in zip(row,row[1:]))
  for g in range(2,13):gap[g-2]+=sum(row[k]==row[k-g]for k in range(g,len(row)))
 bins=[sum(lag[a-1:b])for a,b in BINS];s2=sum(lag[:32]);checks=[(s2>=45,'S2<45'),(s2<=95,'S2>95'),(bins[0]<=6,'bin0>6'),(bins[1]>=8,'bin1<8'),(bins[2]<=24,'bin2>24'),(bins[3]>=28,'bin3<28'),(bins[4]<=24,'bin4>24')];why=next((m for ok,m in checks if not ok),'PASS');ok=why=='PASS'
 return dict(S2=s2,bins=bins,lag=lag,gap_counts=gap,doubles=doubles,LATE5=ok,first_fail=why,JOINT51=ok and 2<=gap[0]<=8 and 3<=gap[1]<=15 and 18<=gap[2]<=34)

def ci(k,n):return [float(beta.ppf(.025,k,n-k+1))if k else 0.,float(beta.ppf(.975,k+1,n-k))if k<n else 1.]
def ev(k,n):return dict(k=k,n=n,rate=k/n,exact95=ci(k,n))
def tab(rows):return dict(n=len(rows),events={e:ev(sum(bool(r[e])for r in rows),len(rows))for e in EVENTS},books=dict(collections.Counter(str(r['book'])for r in rows)),C_failures=dict(collections.Counter(x for r in rows for x in r['cipher_map']['failures'])),P_failures=dict(collections.Counter(x for r in rows for x in r['plain_map']['failures'])))
def tables(rows):
 out={}
 for m in MACHINES:
  out[m]={}
  for lang in['all','en','fi']:
   rs=[r for r in rows if r['machine']==m and(lang=='all'or r['language']==lang)];a=[r for r in rs if not r['is_null']];b=[r for r in rs if r['is_null']]
   if not a:continue
   ps={}
   for e in EVENTS:
    w=sum(x[e]and not y[e]for x,y in zip(a,b));l=sum(y[e]and not x[e]for x,y in zip(a,b));ps[e]=dict(wins=w,losses=l,p=float(binom.sf(w-1,w+l,.5))if w+l else 1.)
   A,B=tab(a),tab(b);n=len(a);limit=n/1024;rate=A['events']['C_joint']['rate'];upper=A['events']['C_joint']['exact95'][1];p=ps['C_joint']['p'];nk=B['events']['C_joint']['k']
   def verdict(fl):return'HOLDS'if rate>=fl and p<.01 and nk<=limit else'FAILS'if upper<fl or p>=.01 or nk>limit else'UNRESOLVED'
   out[m][lang]=dict(parent=A,null=B,paired=ps,null_joint_limit=limit,verdict_at_2pct=verdict(.02),verdict_at_Morris_floor=verdict(MF),Morris_floor=MF,source_dynamic_floor=max(.02,.5*A['events']['P_MAPW']['k']/n*({'I_ARC':168,'K_N1':135}[m]/512)),cipher_dynamic_floor=max(.02,.5*A['events']['C_MAPW']['k']/n*({'I_ARC':168,'K_N1':135}[m]/512)),CIPHER_FALLS=upper<.02,CIPHER_HOLDS=rate>=MF and p<.01 and nk<=limit)
 return out

def final_labels(cells):
 a=cells['a']['I_ARC']['all'];b=cells['b']['I_ARC']['en'];out=['CIPHER_FALLS'if a['CIPHER_FALLS']and b['CIPHER_FALLS']else'CIPHER_HOLDS'if a['CIPHER_HOLDS']else'CIPHER_SPLIT']
 if all(cells[c]['I_ARC']['all']['parent']['events']['C_MAPW']['exact95'][1]<.25*cells[c]['I_ARC']['all']['parent']['events']['P_MAPW']['rate']for c in['c_C1','c_G3L']):out.append('SHARE_COLLAPSES')
 if any(cells[c]['I_ARC'][l]['null']['events']['C_joint']['k']>cells[c]['I_ARC'][l]['null_joint_limit']for c,l in[('a','all'),('b','en')]):out.append('FAILED_CONTROL')
 return out

def recount():
 clock('STAGE4_RECOUNT_BEFORE');t=time.monotonic();old=json.loads((P/'REGRADE.json').read_text());assert old['status']=='COMPLETE';rebuilt={};errors=[];receipts={}
 for cell in old['cells']:
  clock('RECOUNT_CELL_BEFORE',cell=cell);folder=G/('main_'+cell);rs=[json.loads(x)for x in(folder/'rows.jsonl').open()];new=tables(rs);rebuilt[cell]=new
  if new!=old['cells'][cell]:errors.append([cell,'TABLE_REBUILD'])
  selected=joint=discord=0;corners=collections.Counter();keys={};allpairs=0
  for line in(folder/'packets.jsonl').open():
   p=json.loads(line);r=p['row'];idx=r['index'];m=r['machine'];isnull=r['is_null'];corner=str(int(r['C_MAPW']))+str(int(r['LATE5']));corners[m+'|'+str(isnull)+'|'+corner]+=1
   if isnull:
    if keys[idx,m]!=canonical(p['key']):errors.append([cell,idx,m,'PAIRED_KEY'])
    allpairs+=1
   else:keys[idx,m]=canonical(p['key'])
   j=r['P_joint']or r['C_joint'];d=cell=='a'and(r['P_MAPW']!=r['C_MAPW']or r['P_joint']!=r['C_joint'])
   if not(idx<128 or j or d):continue
   selected+=1;joint+=bool(j);discord+=bool(d)
   if list(map(len,p['pt']))!=L or list(map(len,p['ct']))!=L:errors.append([cell,idx,m,'LENGTH'])
   tree=p['tree']or TREE
   if any(prefix(p['pt'][a],p['pt'][b])!=f or prefix(p['ct'][a],p['ct'][b])!=f for a,b,f in tree):errors.append([cell,idx,m,'OPENING_FRAME'])
   w=cipher_windows(p['ct']);got=metrics(w,p['frontiers'])
   if got!=r['cipher_map']:errors.append([cell,idx,m,isnull,'CIPHER_MAP',got,r['cipher_map']])
   if w!=sorted(map(tuple,p['windows'])):errors.append([cell,idx,m,isnull,'CIPHER_WINDOWS'])
   kind='all_nonzero'if cell in['a','b']else'pair_fork';pw=plain_windows(p['pt'],tree,kind);pg=metrics(pw,p['frontiers'])
   if pg!=r['plain_map']:errors.append([cell,idx,m,isnull,'PLAINTEXT_MAP',pg,r['plain_map']])
   ll=late(p['ct'])
   if ll!=r['late']:errors.append([cell,idx,m,isnull,'LATE_OBSERVER'])
   if r['C_joint']!=bool(got['MAPW']and ll['LATE5'])or r['P_joint']!=bool(pg['MAPW']and ll['LATE5']):errors.append([cell,idx,m,'JOINT'])
  receipts[cell]=dict(saved_rows=len(rs),independently_recounted_packets=selected,all_joint_pass_packets_recounted=joint,all_a_discordant_packets_recounted=discord,first128_source_indices_all_machines_and_nulls=True,matched_key_pairs_checked=allpairs,all_joint_corners=dict(corners));save('RECOUNT_PROGRESS.json',dict(errors=errors,receipts=receipts));clock('RECOUNT_CELL_CHECKPOINT',cell=cell,packets=selected,errors=len(errors))
 labels=final_labels(rebuilt)
 if labels!=old['labels']:errors.append('FINAL_LABEL_REBUILD')
 if errors:labels.append('FAILED_CONTROL')
 save('RECOUNT.json',dict(status='PASS'if not errors else'FAILED_CONTROL',errors=errors,receipts=receipts,tables_rebuilt_from_all_saved_rows=True,labels=labels,independent_method='24-character equality-partition lookup; independently grouped endpoint merge and BFS graph; separate literal-word index; independent LCP/lag/gap observer and summary/label consumer',seconds=charge('independent_recount',t)));clock('STAGE4_CHECKPOINT',errors=len(errors),labels=labels)
 if errors:raise RuntimeError(('FAILED_CONTROL',errors[:3]))
if __name__=='__main__':recount()
