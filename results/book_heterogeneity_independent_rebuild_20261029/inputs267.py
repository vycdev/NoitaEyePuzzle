"""Independent saved-packet joins, exact counters and physical supplied-key replay."""
import json, hashlib, itertools, collections
from pathlib import Path
from fractions import Fraction as F
ROOT=Path(__file__).resolve().parent
OLD=ROOT.parent/'onset_book_heterogeneity_20261029'
L1=Path('/Users/vycdev/code/NoitaEyePuzzle')
OPEN=(24,24,24,5,9,5,20,20,20)
def load(p): return json.loads(Path(p).read_text())
def dump(p,x): Path(p).parent.mkdir(parents=True,exist_ok=True);Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def compact(x): return json.dumps(x,separators=(',',':'),sort_keys=True).encode()
def digest(x): return hashlib.sha256(compact(x)).hexdigest()
def pin(p):
 p=Path(p);b=p.read_bytes();return dict(path=str(p),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def jl(p):
 with Path(p).open() as f:
  for l in f: yield json.loads(l)
def cohort(p,source):
 ctrl=('shuffle' if p['control'] else 'original') if 'control' in p else 'none'
 return '|'.join((source,p['stage'],p['id'],ctrl))
def semantic(k): return {s:k[s] for s in ('id','deck','read','actions','fast') if s in k}
def recount(S):
 # Pure integer dot-product identity; no historical scorer import.
 hs=[collections.Counter(a[o:]) for a,o in zip(S,OPEN)];ns=[sum(h.values()) for h in hs];N=sum(ns)
 tot=sum(hs,collections.Counter());b=F(83*sum(v*v for v in tot.values()),N)-N
 C=F(sum(2*(83*sum(hs[i][a]*hs[j][a] for a in range(83))-ns[i]*ns[j]) for i,j in itertools.combinations(range(9),2)),N)
 counts=[0]*64;opp=[0]*64
 for a,bod in itertools.combinations(S,2):
  n=min(len(a),len(bod));d=next((i for i in range(n) if a[i]!=bod[i]),n)
  if d==0 or d==n:continue
  for k in range(1,min(64,n-1-d)+1):
   opp[k-1]+=1;counts[k-1]+=a[d+k]==bod[d+k]
 s=sum(counts[:32]);e=sum(counts[:8]);corner=b>=F(13863,125) and s<=66
 return dict(b_fraction=str(b),C6_fraction=str(C),lag_counts=counts,opportunities=opp,S2=s,early=e,corner=corner,onset=corner and C>=F(81272831,2500000) and s>0 and 1000*e<=227*s)
def second_counter(S):
 # Different formula: explicit centered Fraction histograms; lag-oriented position loops.
 hs=[[sum(v==a for v in body[o:]) for a in range(83)] for body,o in zip(S,OPEN)]
 ns=[sum(h) for h in hs];N=sum(ns);total=[sum(h[a] for h in hs) for a in range(83)]
 b=sum((F(v)-F(N,83))**2/F(N,83) for v in total)
 c=F(83,N)*sum(2*(F(hs[i][a])-F(ns[i],83))*(F(hs[j][a])-F(ns[j],83)) for i,j in itertools.combinations(range(9),2) for a in range(83))
 eligible=[]
 for i in range(9):
  for j in range(i):
   same=[x==y for x,y in zip(S[i],S[j])];d=next((t for t,v in enumerate(same) if not v),len(same))
   if 0<d<len(same):eligible.append((d,same))
 cnt=[sum(d+k<len(eq) and eq[d+k] for d,eq in eligible) for k in range(1,65)]
 op=[sum(d+k<len(eq) for d,eq in eligible) for k in range(1,65)]
 return str(b),str(c),cnt,op

def physical(k,input,decode=False):
 deck=k['deck'][:];hist=[];last=None;out=[]
 for v in input:
  bank=k['read'][:]
  if k.get('id')=='TS4':
   for a in hist:bank=[k['fast'][a][p] for p in bank]
  if k.get('id') in ('TS4','Q4') and last is not None:
   at=deck.index(last)
   if at in bank:
    dest=next(i for i in range(83) if i not in bank and deck[i]!=last)
    deck[at],deck[dest]=deck[dest],deck[at]
  a=next((a for a,p in enumerate(bank) if deck[p]==v),-1) if decode else v
  assert 0<=a<len(bank)
  face=deck[bank[a]];out.append(a if decode else face)
  deck=[deck[p] for p in k['actions'][a]];last=face;hist=(hist+[a])[-4:]
 return out

def reconstruct():
 closure=load(OLD/'INPUT_CLOSURE.json');auth=[]
 for old in closure['files']:
  got=pin(old['path']);assert got==old,old['path'];auth.append(got)
 inv=load(L1/'results/canonical_saved_card_census_20261029/generated/ROW_INVENTORY.json');imap={x['uid']:x for x in inv};assert len(imap)==3200
 historic={r['uid']:r for r in jl(L1/'results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl')}
 originals=[x['path'] for x in closure['files'] if x['path'].endswith('_packets.jsonl')]
 rows=[];packets={};producer_flags=[];counter_checks=[];all_ids=set()
 jobs=load('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/tb3_fresh_onset_baseline_20261029/generated/main_v2_jobs.json')
 jobs={j['trial']:j for j in jobs if j['id']=='TB3'};assert len(jobs)==256
 for path in originals:
  source=Path(path).parent.parent.name.rsplit('_20261029',1)[0]
  scorepath=path.replace('_packets.jsonl','_scores.jsonl')
  scores={}
  for sc in jl(scorepath):
   if source=='tb3_fresh_onset_baseline' and sc['id']!='TB3':continue
   scores[(sc['id'],sc['trial'],sc.get('control'))]=sc
  selected=[]
  for p in jl(path):
   if source=='tb3_fresh_onset_baseline' and p['id']!='TB3':continue
   co=cohort(p,source);uid=co+'|'+str(p['trial'])
   if source!='tb3_fresh_onset_baseline' and uid not in imap:continue
   assert uid not in all_ids;all_ids.add(uid)
   if source=='tb3_fresh_onset_baseline':
    job=jobs[p['trial']];assert all(p[k]==v for k,v in job.items())
   keyhash=digest(semantic(p['key']));plainhash=digest(p['pt'])
   r=dict(uid=uid,cohort=co,trial=p['trial'],stage=p['stage'],arm=p['id'],control=p.get('control'),book=p['book']['id'],language=p['language'],key_semantic_sha256=keyhash,plaintext_sha256=plainhash,baseline_source_hash=p.get('baseline_source_hash'),source_trial=p.get('source_trial'),key_trial=p.get('key_trial'),producer_key_hash=p['key_hash'],producer_source_hash=p['source_hash'],source=source,step={'marathon13':148,'tc_late_onset':121,'tc_be3_redteam':141,'tc_leak_m_screen':134,'tb3_fresh_shape_marginals':166,'tb3_fresh_onset_baseline':234}[source])
   assert p['language']==p['book']['language']
   if uid in imap:
    z=imap[uid];assert all(r[k]==z[k] for k in ('uid','cohort','trial','stage','book','language','key_semantic_sha256','plaintext_sha256','producer_key_hash','producer_source_hash','step'))
   values=recount(p['S']);r.update(values)
   sc=scores[(p['id'],p['trial'],p.get('control'))]
   assert abs(float(F(values['b_fraction']))-sc['b'])<1e-9
   assert abs(float(F(values['C6_fraction']))-sc['C6'])<1e-9
   assert r['S2']==sc['S2']
   for k in ('lag_counts','opportunities'):
    if k in sc:assert values[k]==sc[k]
   if uid in historic:
    for k in ('lag_counts','opportunities','S2','corner','onset'):assert r[k]==historic[uid][k],(uid,k)
   flags={k:sc[k] for k in ('corner','triple','onset','joint','hits') if k in sc}
   if uid in historic:flags['172']={k:historic[uid][k] for k in ('corner','onset','onset_134','onset_exact')}
   producer_flags.append(dict(uid=uid,flags=flags))
   rows.append(r);packets[uid]=p;selected.append(r)
  # Eight fixed rows per producer, balanced languages (first four each).
  auditrows=[]
  for lang in ('en','fi'):auditrows.extend(sorted((r for r in selected if r['language']==lang),key=lambda r:r['uid'])[:4])
  for r in auditrows:
   a=second_counter(packets[r['uid']]['S']);assert a==(r['b_fraction'],r['C6_fraction'],r['lag_counts'],r['opportunities']);counter_checks.append(r['uid'])
 rows.sort(key=lambda r:r['uid']);assert len(rows)==3456 and len(set(r['cohort'] for r in rows))==20
 for co in sorted(set(r['cohort'] for r in rows)):
  for lang in ('en','fi'):
   r=next(r for r in rows if r['cohort']==co and r['language']==lang);p=packets[r['uid']]
   for pt,ct in zip(p['pt'],p['S']):assert physical(p['key'],pt)==ct and physical(p['key'],ct,True)==pt,r['uid']
 reuse=[];units={};within=[]
 kinds={'key':'key_semantic_sha256','plaintext':'plaintext_sha256','baseline':'baseline_source_hash'}
 for kind,field in kinds.items():
  gr=collections.defaultdict(list)
  for r in rows:
   if r.get(field):gr[r[field]].append(r)
  for h,g in gr.items():
   if len(g)>1:reuse.append(dict(kind=kind,hash=h,n=len(g),ids=sorted(r['uid'] for r in g),cohorts=dict(collections.Counter(r['cohort'] for r in g))))
 # Explicit graph components also includes available producer source/key trial identity.
 for co in sorted(set(r['cohort'] for r in rows)):
  rr=[r for r in rows if r['cohort']==co];parent=list(range(len(rr)))
  def root(i):
   while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
   return i
  seen={}
  for i,r in enumerate(rr):
   for f in list(kinds.values())+['source_trial','key_trial']:
    if r.get(f) is None:continue
    k=(f,r[f]);j=seen.setdefault(k,i);parent[root(i)]=root(j)
  gs=collections.defaultdict(list)
  for i,r in enumerate(rr):gs[root(i)].append(r['uid'])
  within.extend(dict(cohort=co,ids=v,n=len(v)) for v in gs.values())
 assert all(g['n']==1 for g in within)
 oldreuse=load(L1/'results/canonical_saved_card_census_20261029/generated/REUSE_GROUPS.json')
 def normalized(g):return (g['kind'],g['hash'],tuple(sorted(g['ids'])))
 assert set(map(normalized,reuse))==set(map(normalized,oldreuse))
 design=[]
 for co in sorted(set(r['cohort'] for r in rows)):
  for lang in ('en','fi'):
   rr=[r for r in rows if r['cohort']==co and r['language']==lang]
   design.append(dict(cohort=co,language=lang,n=len(rr),books=dict(sorted(collections.Counter(r['book'] for r in rr).items()))))
 return rows,packets,dict(files=auth,design=design,reuse=reuse,units=within,counter_checks=counter_checks,producer_flags=producer_flags,physical_packets=40,physical_characters=40*1027)
