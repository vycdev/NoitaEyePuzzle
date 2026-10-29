import os,json,hashlib,itertools,time,datetime,csv,gzip,sys,collections
os.environ.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
import numpy as np
from pathlib import Path
R=Path('results/tc_support_path_redteam_20261029'); G=R/'generated'
base=Path('/Users/vycdev/code')
inputs=base/'NoitaEyePuzzle-lane7/results/tc_reader_reachability_census_20261029/INPUTS.json'
dirs={121:base/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029',141:base/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029'}
def pin(p):
 b=p.read_bytes();return len(b),hashlib.sha256(b).hexdigest()
def digest(o): return hashlib.sha256(json.dumps(o,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def inv(p):
 q=[0]*len(p)
 for i,j in enumerate(p):q[j]=i
 return q
def compose(p,q):return [p[i] for i in q]
def shape(p):
 seen=set(); c=[]
 for i in range(len(p)):
  if i not in seen:
   j=i;n=0
   while j not in seen:seen.add(j);n+=1;j=p[j]
   if n>1:c.append(n)
 return sum(c),tuple(sorted(c))
def delta(l,r):return compose(inv(l),r)
def upd(d,a,b):return compose(inv(a),compose(d,b))
def stamp(stage,**kw):
 with (R/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),monotonic=time.monotonic(),**kw))+'\n')
def load():
 specs=json.loads(inputs.read_text()); result=[]
 for cohort,root in dirs.items():
  man=root/'GENERATED_MANIFEST.json'; sm=[x for x in specs if x['cohort']==cohort]
  assert pin(man)[1]==sm[0]['manifest_sha256']; manifest=json.loads(man.read_text())['files']
  for s in sm:
   p=root/'generated'/s['file']; assert pin(p)==(s['bytes'],s['sha256']); m=next(x for x in manifest if Path(x['path']).name==s['file']);assert (m['bytes'],m['sha256'])==pin(p)
  packets=[x for x in map(json.loads,(root/'generated/confirm_packets.jsonl').open()) if x['id']=='TB3' and x['stage']=='confirm']
  scores={(x['id'],x['trial']):x for x in map(json.loads,(root/'generated/confirm_scores.jsonl').open()) if x['id']=='TB3'}
  assert len(packets)==256 and len(scores)==256 and len({x['trial'] for x in packets})==256
  assert collections.Counter(x['language'] for x in packets)=={'en':128,'fi':128}
  for x in packets:
   assert digest(x['key'])==x['key_hash'] and digest(x['pt'])==x['source_hash']
   s=scores[x['id'],x['trial']];assert x['book']==s['book'] and x['language']==s['language'];result.append((cohort,x,s))
 return result
def keycheck(k):
 n=len(k['deck']); r=k['read']; acts=[]
 assert sorted(k['deck'])==list(range(n)) and sorted(k['S'])==list(range(n)) and len(set(r))==len(r)
 for a,pairs in enumerate(k['pairs']):
  assert len(pairs)==16; u=k['S'][:]
  for x,y in pairs:assert x!=y;u[x],u[y]=u[y],u[x]
  assert sorted(u)==list(range(n)) and u==k['actions'][a] and all(u[x]!=r[a] for x in r);acts.append(u)
 return acts
def physical(k,pt,ct,actions):
 D=k['deck'][:]; pos=inv(D); readers=k['read']; snapshots=[]
 for a,y in zip(pt,ct):
  snapshots.append(D[:]);assert D[readers[a]]==y
  # separate label-to-site inverse-scatter decoding
  site=pos[y];assert readers.index(site)==a
  u=actions[a];D=[D[i] for i in u];ui=inv(u);pos=[ui[i] for i in pos]
 snapshots.append(D);return snapshots
def comps(acts):
 unseen=set(range(len(acts[0])));out=[]
 while unseen:
  todo=[unseen.pop()];c=set(todo)
  while todo:
   i=todo.pop()
   for u in acts:
    j=u[i]
    if j not in c:c.add(j);unseen.remove(j);todo.append(j)
  assert all(u[i] in c for i in c for u in acts);out.append(sorted(c))
 return out
def law(d,acts,read):
 n=len(d);m=len(acts); M=np.zeros((n,n));
 for u in acts:
  for i,j in enumerate(u):M[i,j]+=1/m
 w=np.bincount(read,minlength=n)/len(read);v=np.array([int(i==j) for i,j in enumerate(d)],float); cs=comps(acts)
 plateau=sum(sum(w[i] for i in c)*sum(v[i] for i in c)/len(c) for c in cs)
 x=v.copy();z=w.copy();curve=[]
 for t in range(64):
  p=float(w@x);q=float(z@v);assert abs(p-q)<1e-10;curve.append(p);x=M@x;z=z@M
 return curve,plateau,[len(c) for c in cs]
def capability():
 cases=0;direction=0;unequal=0
 for n in (2,3):
  ps=list(itertools.permutations(range(n)))
  for d,a,b in itertools.product(ps,repeat=3):
   D=list(range(n)); E=list(d); D2=compose(D,a);E2=compose(E,b); got=delta(D2,E2);assert got==upd(d,a,b)
   if a==b:assert shape(got)==shape(d)
   direction+=got!=compose(a,compose(d,b));unequal+=shape(got)!=shape(d);cases+=1
 assert direction and unequal
 # biased closed component and periodic irreducible action
 a=[1,2,0,3];b=[0,1,2,3];d=[1,0,2,3];curve,p,c=law(d,[a,b],[0,0]);assert c==[3,1] and abs(p-1/3)<1e-12 and abs(p-(1-shape(d)[0]/4))>.1
 cycle,p2,c2=law([1,0,2],[[1,2,0]],[0]);assert c2==[3] and cycle[:6]==[0.,0.,1.,0.,0.,1.] and abs(p2-1/3)<1e-12
 # enumerate physical shared words through length eight, per next emission
 acts=[[1,2,0,3],[0,2,1,3]];read=[0,2]; d=[1,0,2,3];curve,p,c=law(d,acts,read)
 for t in range(1,9):
  total=0
  for word in itertools.product(range(2),repeat=t):
   left=list(range(4));right=d[:]
   for a in word[:-1]:left=compose(left,acts[a]);right=compose(right,acts[a])
   a=word[-1];total+=left[read[a]]==right[read[a]]
  assert abs(total/2**t-curve[t-1])<1e-12
 assert compose(acts[0],acts[1])!=compose(acts[1],acts[0])
 # mutation witnesses
 assert any(upd(d,a,b)!=compose(a,compose(d,b)) for d,a,b in itertools.product(itertools.permutations(range(3)),repeat=3))
 assert any(upd(d,a,b)!=upd(d,a,a) for d,a,b in itertools.product(itertools.permutations(range(3)),repeat=3))
 assert abs((1-34/83)-(1-34/41))>.1
 return dict(status='PASS',permutation_triples=cases,direction_witnesses=direction,unequal_changes=unequal,biased_plateau=p,periodic_component=c2,shared_word_lengths=8,mutations_caught=['inverse','unequal_action','41_denominator'])
def run(data,mode):
 counts=collections.Counter(); packetrows=[];laws=[]; agg={};selected=collections.Counter()
 paths={}
 if mode in ('full','pilot'):
  out=gzip.open(G/(mode+'_positions.csv.gz'),'wt',newline='');writer=csv.writer(out);writer.writerow(['cohort','language','trial','i','j','d','lag','k','cycles','fixed','source_equal','output_equal','dk','cycle_changed'])
  forks=(G/(mode+'_forks.jsonl')).open('w')
 else:out=None
 for cohort,x,s in data:
  lang=x['language'];group=(cohort,lang); selected[group]+=1
  if mode=='pilot' and selected[group]>2:continue
  k=x['key'];acts=keycheck(k);read=k['read'];pts=x['pt'];cts=x['S'];states=[physical(k,p,c,acts) for p,c in zip(pts,cts)]; actual=[0]*64;opp=[0]*64
  packet=collections.Counter(); chosen=selected[group]<=4
  for i,j in itertools.combinations(range(9),2):
   d=next(t for t,(a,b) in enumerate(zip(cts[i],cts[j])) if a!=b);assert pts[i][:d]==pts[j][:d]
   q=delta(states[i][d+1],states[j][d+1]);fk,fc=shape(q);fr=sum(q[z]==z for z in read)
   if out:forks.write(json.dumps(dict(cohort=cohort,language=lang,trial=x['trial'],i=i,j=j,d=d,k=fk,cycles=fc,fixed=fr,kF=sum(q[z]!=z for z in k['regionF'])))+'\n')
   if chosen:curve,plateau,components=law(q,acts,read);shared=q[:];path=[];returns=[]
   for lag in range(1,65):
    t=d+lag
    if t>=min(len(cts[i]),len(cts[j])):break
    direct=delta(states[i][t],states[j][t]);assert q==direct
    before,cyc=shape(direct); fixed=sum(direct[z]==z for z in read);a,b=pts[i][t],pts[j][t];equal=cts[i][t]==cts[j][t];assert equal==(direct[read[b]]==read[a]);nxt=delta(states[i][t+1],states[j][t+1]);assert nxt==upd(direct,acts[a],acts[b]);after,cyc2=shape(nxt)
    if a==b:assert (before,cyc)==(after,cyc2)
    dk=after-before; actual[lag-1]+=equal;opp[lag-1]+=1;counts['positions']+=1;counts['returns']+=equal;counts['equal_source']+=a==b;counts['unequal_increase']+=a!=b and dk>0;counts['unequal_decrease']+=a!=b and dk<0;counts['unequal_same']+=a!=b and dk==0
    packet['k']+=before;packet['returns']+=equal;packet['positions']+=1
    binid=next(z for z,e in enumerate((4,8,16,32,64)) if lag<=e); ag=agg.setdefault(f'{cohort}-{lang}-{binid}',collections.Counter());ag['positions']+=1;ag['returns']+=equal;ag['k_sum']+=before;ag['fixed_sum']+=fixed/len(read);ag['unequal']+=a!=b;ag['unequal_change']+=a!=b and dk!=0;ag['k:'+str(before)]+=1;ag['cycles:'+','.join(map(str,cyc))]+=1;ag['fixed:'+str(fixed)]+=1;ag['dk_equal:'+str(int(a==b))+':'+str(dk)]+=1
    if out:writer.writerow([cohort,lang,x['trial'],i,j,d,lag,before,'.'.join(map(str,cyc)),fixed,int(a==b),int(equal),dk,int(cyc!=cyc2)])
    if chosen:path.append(int(shared[read[a]]==read[a]));returns.append(int(equal));shared=upd(shared,acts[a],acts[a])
    q=nxt
   if chosen:laws.append(dict(cohort=cohort,language=lang,trial=x['trial'],i=i,j=j,d=d,k=fk,curve=curve,plateau=plateau,components=components,shared=path,actual=returns))
  assert actual==s['lag_counts'] and opp==s['opportunities'];packetrows.append(dict(cohort=cohort,language=lang,trial=x['trial'],**packet))
 if out:out.close();forks.close()
 for name,obj in [('counts',dict(counts)),('aggregates',{k:dict(v) for k,v in agg.items()}),('packet',packetrows),('laws',laws)]:
  (G/(mode+'_'+name+'.json')).write_text(json.dumps(obj,separators=(',',':')))
 return dict(counts=counts,packets=len(packetrows),laws=len(laws))
if __name__=='__main__':
 mode=sys.argv[1];stamp(mode+'_start');t=time.monotonic();data=load();cap=capability();(R/'CAPABILITY.json').write_text(json.dumps(cap,indent=2)+'\n');result=run(data,mode);stamp(mode+'_end',seconds=time.monotonic()-t,**result);print(json.dumps(dict(seconds=time.monotonic()-t,**result)))
