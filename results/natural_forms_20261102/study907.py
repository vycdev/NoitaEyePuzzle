"""Natural source construction, saved-row summaries and fixed final-label rule."""
from runtime907 import *
import random,copy
import numpy as np
from scipy.stats import binom,norm
from source901 import normalize,ALPH
from observe901 import source,observe,cm
from keys901 import key,bases,encode
GENRES={'annals':['1 Kings','2 Kings','1 Chronicles','2 Chronicles'],
'epistles':['Romans','1 Corinthians','2 Corinthians','Galatians','Ephesians','Philippians','Colossians','1 Thessalonians','2 Thessalonians','1 Timothy','2 Timothy','Titus','Philemon','Hebrews','James','1 Peter','2 Peter','1 John','2 John','3 John','Jude'],
'hymns':['Lamentations','Psalms'],'maxims':['Ecclesiastes','Proverbs'],'statutes':['Leviticus','Deuteronomy']}
EVENTS=['MAPW','LATE5','joint','CMm5','JOINT51','FF_MR']

def documents():
 out={}
 for lang,file in [('en','KJV'),('fi','FinBiblia')]:
  pin=json.loads((P/'BOOKS.json').read_text())['sources'][lang];p=G/(file+'.json');assert sha(p)==pin['sha256']
  raw=json.loads(p.read_text());out[lang]={}
  for b in raw['books']:
   # Public file uses Roman book ordinals; menu uses ordinary Arabic ordinals.
   name=b['name']
   for roman,arabic in [('III ','3 '),('II ','2 '),('I ','1 ')]:
    if name.startswith(roman):name=arabic+name[len(roman):];break
   records=[dict(chapter=c['chapter'],verse=v['verse'],text=normalize(v['text'],lang))for c in b['chapters']for v in c['verses']]
   text=' '.join(r['text']for r in records);starts=[0]+[i+1 for i,c in enumerate(text)if c==' ']
   out[lang][name]=dict(name=name,records=records,text=text,starts=starts,lang=lang)
 return out

def pool(docs,genre,lang,half):
 out=[]
 for b in GENRES[genre][half::2]:
  d=docs[lang][b];rs=d['records']
  for s in range(len(rs)-8):
   good=True
   for j,n in enumerate(L):
    count=0
    for rec in rs[s+j:]:
     count+=len(rec['text'])+1
     if count>n:break
    if count<=n:good=False;break
   if good:out.append((b,s))
 return out

def make_set(d,s,genre):
 rs=d['records'];rows=[];ends=[];padding=[]
 for j,n in enumerate(L):
  t='';end=s+j
  while len(t)<n:
   assert end<len(rs)
   t+=(' 'if t else'')+rs[end]['text'];end+=1
  rows.append(t[:n]);ends.append(end-1);padding.append(end-s-j-1)
 alph=ALPH[d['lang']]
 return dict(pt=[[alph.index(c)for c in r]for r in rows],text=rows,genre=genre,language=d['lang'],book=d['name'],start=s,record_ids=[(r['chapter'],r['verse'])for r in rs[s:s+9]],end_records=ends,padded_records=padding,A=len(alph),headers=['']*9)

def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
def lcps(rows):return [[lcp(a,b)for b in rows]for a in rows]
def kgrams(t,k=12):return {t[i:i+k]for i in range(len(t)-k+1)}
def protect(rows):
 p=[]
 for i,a in enumerate(rows):
  stop=min(len(a),max(lcp(a,b)for j,b in enumerate(rows)if i!=j)+1)
  while stop<len(a)and a[stop-1]!=' ':stop+=1
  p.append(stop)
 return p

def null_errors(s,q,receipt):
 errors=[];a=s['text'];b=q;fixed=receipt['fixed']
 if lcps(a)!=lcps(b):errors.append('OPENING_EQUALITY_CHANGED')
 if not any(x!=y for x,y in zip(a,b)):errors.append('NULL_UNCHANGED')
 for i in range(9):
  if a[i][:fixed[i]]!=b[i][:fixed[i]]:errors.append('HEADER_OR_OPENING_CHANGED')
  for j in range(i):
   # A common 12mer is permitted only if both occurrences lie wholly in fixed prefixes.
   ai={b[i][k:k+12]for k in range(max(0,fixed[i]-11),len(b[i])-11)}
   aj={b[j][k:k+12]for k in range(max(0,fixed[j]-11),len(b[j])-11)}
   if ai&kgrams(b[j])or aj&kgrams(b[i]):errors.append('NULL_LONG_REPEAT')
 return sorted(set(errors))

def greedy_null(s,d,tag):
 rng=random.Random(seed(tag));rows=s['text'];fixed=protect(rows);out=[x[:p]for x,p in zip(rows,fixed)];coords=[];tries=0
 assert any(p<len(x)for x,p in zip(rows,fixed)),'all suffixes immutable'
 for i,(a,p)in enumerate(zip(rows,fixed)):
  need=len(a)-p
  if not need:coords.append(None);continue
  for attempt in range(min(128,max(0,1000-tries))):
   tries+=1;start=rng.choice(d['starts']);tail=d['text'][start:start+need]
   if len(tail)!=need:continue
   candidate=a[:p]+tail
   # Compare against all other fixed prefixes and already filled bodies.
   bad=False;changedgrams={candidate[k:k+12]for k in range(max(0,p-11),len(candidate)-11)}
   for j,b in enumerate(out):
    if j==i:continue
    if changedgrams&kgrams(b):bad=True;break
    if j<i:
     otherchanged={b[k:k+12]for k in range(max(0,fixed[j]-11),len(b)-11)}
     if otherchanged&kgrams(candidate):bad=True;break
   if bad:continue
   out[i]=candidate;coords.append(start);break
  else:raise RuntimeError(('null capacity',s['genre'],s['language'],s['book'],s['start'],i,tries))
 rec=dict(fixed=fixed,coordinates=coords,attempts=tries,word_aligned=True,same_document=True)
 errors=null_errors(s,out,rec);assert not errors,errors
 alph=ALPH[s['language']];return [[alph.index(c)for c in row]for row in out],rec

def make_null(s,d,tag):
 try:return greedy_null(s,d,tag)
 except RuntimeError as original:
  # Construction repair: backtrack placements instead of treating a fragmented
  # greedy packing as evidence of infeasibility. No observer/card is queried.
  rng=random.Random(seed(tag+'|backtracking'));rows=s['text'];fixed=protect(rows)
  prefixes=[a[:p]for a,p in zip(rows,fixed)];fixedgrams=set().union(*(kgrams(x)for x in prefixes))
  options={};tries=0;out=prefixes[:];coords=[None]*9
  for i,(a,p)in enumerate(zip(rows,fixed)):
   need=len(a)-p
   if not need:continue
   starts=d['starts'][:];rng.shuffle(starts);choices=[]
   for start in starts:
    tail=d['text'][start:start+need]
    if len(tail)!=need:continue
    v=a[:p]+tail;changed={v[k:k+12]for k in range(max(0,p-11),len(v)-11)}
    if changed&fixedgrams:continue
    choices.append((start,v,kgrams(v),changed))
   options[i]=choices
  def dfs(todo):
   nonlocal tries
   if not todo:return True
   compatible={}
   for i in todo:
    allowed=[]
    for item in options[i]:
     start,v,grams,changed=item;good=True
     for j,b in enumerate(out):
      if j==i or j in todo:continue
      if changed&kgrams(b)or grams&{b[k:k+12]for k in range(max(0,fixed[j]-11),len(b)-11)}:good=False;break
     if good:allowed.append(item)
    if not allowed:return False
    compatible[i]=allowed
   i=min(todo,key=lambda i:(len(compatible[i]),-len(rows[i])+fixed[i],i))
   for start,v,grams,changed in compatible[i]:
    tries+=1
    if tries>9000:return False
    out[i]=v;coords[i]=start
    if dfs(todo-{i}):return True
    out[i]=prefixes[i];coords[i]=None
   return False
  if not dfs(set(options)):raise RuntimeError(('bounded global null construction',s['book'],s['start'],str(original),tries))
  rec=dict(fixed=fixed,coordinates=coords,attempts=1000+tries,word_aligned=True,same_document=True,algorithm='bounded-backtracking-repair',greedy_failure=str(original),backtracking_nodes=tries)
  errors=null_errors(s,out,rec);assert not errors,errors
  alph=ALPH[s['language']];return [[alph.index(c)for c in row]for row in out],rec

def source_fields(pt):
 r=source(pt)
 tests=[(r['text_M']>=12,'M'),(r['text_largest']<=5,'largest'),(r['unused']>=2,'unused'),(r['confined'],'confinement'),(327<=r['text_R']<=399,'R'),(100<=r['text_J']<=122,'J')]
 r['map_failures']=[s for ok,s in tests if not ok];r['map_first_fail']=next(iter(r['map_failures']),'PASS');r['frontier_only']=bool(r['map_failures'])and set(r['map_failures'])<= {'unused','confinement'}
 r['FF_MR']=r['text_M']>=12 and 327<=r['text_R']<=399
 return r

# source() intentionally omits unused/confinement fields; expose unchanged C outputs.
import ctypes as C
from observe901 import pack,OBS,I
_frozen_source=source
def source(pt):
 r=_frozen_source(pt);a,n=pack(pt);o=(I*6)();OBS.literal_map(a,n,o);r.update(unused=int(o[4]),confined=bool(o[5]));return r

def row907(pt,k,meta,src):
 ct,guards=encode(pt,k);r=observe(ct);r.update(src);r.update(meta)
 r.update(CMm5=cm(ct,r),joint=bool(r['MAPW']and r['LATE5']),guards=guards)
 return r,ct

def integrity(packet):
 r=packet['row'];errors=[]
 if r['packet_id']!=r['map_packet_id']or r['packet_id']!=r['late_packet_id']:errors.append('CROSS_PACKET_JOINT')
 if r['bins']!=[sum(r['lag'][a-1:b])for a,b in BINS]:errors.append('LAG_BIN')
 if r['joint']!=bool(r['MAPW']and r['LATE5']):errors.append('JOINT_FLAG')
 if r['doubles']:errors.append('ADJACENT_DOUBLE')
 if packet.get('expected_record_ids')!=packet.get('record_ids'):errors.append('WRONG_BODY_ORDER')
 if 'natural' in packet:
  alph=ALPH[packet['natural']['language']];q=[''.join(alph[x]for x in b)for b in packet['null_pt']]
  errors+=null_errors(packet['natural'],q,packet['null_receipt'])
 return sorted(set(errors))

def design_effect(rows,event):
 groups=collections.defaultdict(list)
 for r in rows:groups[r['set_id']].append(float(r[event]))
 q=np.array([np.mean(v)for v in groups.values()]);p=float(q.mean())
 if p<=0 or p>=1 or len(q)<2:return 4.
 return float(min(4,max(1,4*np.var(q,ddof=1)/(p*(1-p)))))

def cluster_sign(rs,ns):
 g=collections.defaultdict(int)
 for r,n in zip(rs,ns):
  assert r['set_id']==n['set_id'];g[r['set_id']]+=int(r['joint'])-int(n['joint'])
 vals=[abs(x)for x in g.values()if x];observed=sum(g.values())
 if not vals or observed<=0:return dict(p=1.,nonzero_clusters=len(vals),difference=observed)
 # Distribution of subset sums of absolute cluster differences, exact integer arithmetic.
 counts=[1]
 for v in vals:
  counts += [0]*v
  for j in range(len(counts)-1,v-1,-1):counts[j]+=counts[j-v]
 cutoff=math.ceil((sum(vals)+observed)/2)
 p=sum(counts[cutoff:])/2**len(vals)
 return dict(p=p,nonzero_clusters=len(vals),difference=observed)

def cluster_interval(rs,event,deff,tag):
 g=collections.defaultdict(list)
 for r in rs:g[r['set_id']].append(float(r[event]))
 q=np.array([np.mean(v)for v in g.values()]);p=float(q.mean());n=len(rs);neff=max(1,n/deff);z=norm.ppf(.975);den=1+z*z/neff
 mid=(p+z*z/(2*neff))/den;rad=z*math.sqrt(p*(1-p)/neff+z*z/(4*neff**2))/den;wilson=[max(0.,mid-rad),min(1.,mid+rad)]
 rng=np.random.default_rng(seed('907|CI|'+tag)%(2**64));boot=[]
 # Bounded memory and one numerical thread.
 for _ in range(200):boot.extend(q[rng.integers(len(q),size=(100,len(q)))].mean(axis=1))
 bs=list(map(float,np.quantile(boot,[.025,.975])))
 return dict(design_effect=deff,effective_n=neff,clusters=len(q),wilson95=wilson,bootstrap95=bs,cluster95=[min(wilson[0],bs[0]),max(wilson[1],bs[1])])

def summary(rows,nullrows,machine,deff=None,tag='summary'):
 n=len(rows);counts={e:sum(bool(r[e])for r in rows)for e in EVENTS};nc={e:sum(bool(r[e])for r in nullrows)for e in EVENTS}
 if deff is None:deff=max(design_effect(rows,e)for e in ['MAPW','LATE5','joint'])
 ci=cluster_interval(rows,'joint',deff,tag);fl=floor(counts['MAPW'],n,machine)
 return dict(n=n,sets=len({r['set_id']for r in rows}),events=counts,rates={e:counts[e]/n for e in EVENTS},null_events=nc,floor=fl,joint_interval=ci,paired=cluster_sign(rows,nullrows),map_first_fail=dict(collections.Counter(r['map_first_fail']for r in rows)),map_all_failures=dict(collections.Counter(f for r in rows for f in r['map_failures'])),frontier_only_sets=len({r['set_id']for r in rows if r['frontier_only']}),late_first_fail=dict(collections.Counter(r['first_fail']for r in rows)),M_median=statistics.median(r['text_M']for r in rows),R_median=statistics.median(r['text_R']for r in rows),deep_means=[statistics.mean(r['deep4plus'][i]for r in rows)for i in range(5)],deep_medians=[statistics.median(r['deep4plus'][i]for r in rows)for i in range(5)],budget=[0,11,18,62,1]if machine=='I_ARC'else[0,11,16,46,0],design_effects={e:design_effect(rows,e)for e in ['MAPW','LATE5','joint']})

def carries(s):return s['rates']['joint']>=s['floor']and s['joint_interval']['cluster95'][0]>.5*s['floor']and s['paired']['p']<.01

def final_label(errors=(),build=True,pilot=None,power=None,confirmation=None,incomplete=False):
 if errors:return 'FAILED_CONTROL'
 if not build:return 'BUILD_BLOCKED'
 if incomplete:return 'INCOMPLETE'
 if confirmation and any(carries(x)for x in confirmation.values()):return 'NATURAL_CARRIES'
 if pilot and any(x['rates']['MAPW']>=.04 for k,x in pilot.items()if k.endswith('I_ARC')):return 'NATURAL_MAP_ONLY'
 powered=[k for k,v in (power or {}).items()if v['powered']]
 if pilot and powered and all(pilot[k+'|I_ARC']['rates']['MAPW']<.01 and set(pilot[k+'|I_ARC']['map_first_fail'])<={'M','R','J'} for k in powered):return 'NATURAL_NONE'
 if pilot and any(x['frontier_only_sets']==x['sets']for k,x in pilot.items()if k.endswith('I_ARC')):return 'NATURAL_CARD_UNREACHABLE'
 return 'UNPOWERED'
