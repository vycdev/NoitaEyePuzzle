"""Extend 1040 natural forks with the exact eighteen geometry-only copies."""
from mt1053_common import *
import urllib.request,unicodedata
definitions(ROOT/'scripts/rt1052_sources.py',{'normalize','fetch'},globals())
def natural_builder():
 ns=dict(globals());definitions(ROOT/'scripts/gp1040_plants.py',{'pool','groups','branches','triple_options','choose_text'},ns);return ns
def prepare(role):
 clock('sources_'+role+'_before');res=read(R/'RESERVATIONS1053.json');inv=read(G/'freshness_inventory.json');hashes=set(inv['hashes']);books=[];reject=[]
 for b in res['books']:
  if b['role']!=role:continue
  try:
   z=fetch(b['book'],27);assert not({z['raw_sha256'],z['normalized_sha256'],z['collapsed_sha256']}&hashes),'reused source hash'
  except(OSError,UnicodeError,AssertionError)as e:reject.append(dict(book=b['book'],error=str(e)));continue
  books.append(z);print('source',role,b['book'],z['title'],flush=True)
 write(R/('SOURCES_'+role.upper()+'1053.json'),dict(books=books,rejects=reject,role=role,before_any_plant=True))
 assert len(books)>=2,('fresh source construction',role,reject)
 clock('sources_'+role+'_checkpoint',books=[b['book']for b in books]);return books
def geometry_graph():
 total=sum(L);parent=list(range(total))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def union(a,b):parent[root(b)]=root(a)
 maps=read(R/'GEOMETRY1053.json')['passages']
 for h in maps:
  for k in range(h['length']):union(OFF[h['i']]+h['start']+k,OFF[h['j']]+h['other_start']+k)
 occ=collections.defaultdict(list)
 for b,n in enumerate(L):
  for t in range(n):occ[root(OFF[b]+t)].append((b,t))
 classes={r:v for r,v in occ.items()if len(v)>1};assert len(classes)==111 and sum(map(len,classes.values()))==363
 return maps,root,classes
def choose(books,seed):
 base,source=natural_builder()['choose_text'](books,27,seed);assert base is not None,('1040 natural fork pool',source)
 maps,root,classes=geometry_graph();rng=random.Random(seed+10000);values={};windows=[]
 corpora=[(b['book'],(G/f'books/A27_{b["book"]}.txt').read_text())for b in books]
 # Walk classes in body-major order. A single contiguous window supplies every
 # still-unassigned class until its occurrence geometry changes; each copy is
 # then exactly equal, including overlapping/transitively implied copies.
 for b,n in enumerate(L):
  t=0
  while t<n:
   r=root(OFF[b]+t)
   if r not in classes or r in values:t+=1;continue
   seq=[r];loc=classes[r]
   while t+len(seq)<n:
    delta=len(seq);nr=root(OFF[b]+t+delta)
    if nr not in classes or nr in values or nr in seq:break
    if classes[nr]!=[(bb,p+delta)for bb,p in loc]:break
    seq.append(nr)
   bid,corpus=rng.choice(corpora);length=len(seq)
   # Prefer both word boundaries; then a word start; a finite fallback is
   # disclosed rather than changing the exact map positions or lengths.
   starts=[m.end()for m in re.finditer(' ',corpus)if m.end()+length<len(corpus)and corpus[m.end()+length]==' ']
   mode='both_word_boundaries'
   if not starts:starts=[m.end()for m in re.finditer(' ',corpus)if m.end()+length<len(corpus)];mode='word_start_only'
   if not starts:starts=list(range(len(corpus)-length));mode='forced_character_boundary'
   at=rng.choice(starts);chars=corpus[at:at+length];values.update(zip(seq,[ABC[27].index(c)for c in chars]))
   windows.append(dict(book=bid,offset=at,length=length,locations=loc,boundary_mode=mode,source_start_word_boundary=at==0 or corpus[at-1]==' ',source_end_word_boundary=corpus[at+length]==' '))
   t+=length
 text=[row[:]for row in base]
 for r,loc in classes.items():
  for b,t in loc:text[b][t]=values[r]
 framing(text)
 for h in maps:assert text[h['i']][h['start']:h['end']]==text[h['j']][h['other_start']:h['other_end']]
 joins=[]
 for w in windows:
  for b,t in w['locations']:
   joins.append(dict(body=b,start=t,end=t+w['length'],book=w['book'],source_offset=w['offset'],start_word_boundary=w['source_start_word_boundary'],end_word_boundary=w['source_end_word_boundary'],kind='copied_window_overlay'))
 endpoints=[]
 for h in maps:
  for b,s,e in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:
   endpoints.append(dict(body=b,start=s,end=e,start_word_boundary=s==0 or text[b][s-1]==26 or text[b][s]==26,end_word_boundary=e==L[b]or text[b][e]==26 or text[b][e-1]==26))
 return text,dict(base1040=source,copy_windows=windows,overlay_joins=joins,passage_boundaries=endpoints,copied_passages=18,constrained_positions=363,classes=111,source_seed=seed,law='1040 natural sentence/clause forks; exact map equality overlays from verbatim fresh-book windows; all base and overlay joins disclosed. Geometry occurrence changes force extra joins; not uninterrupted natural documents.')
def build_dev():
 clock('stage1_before');books=prepare('development');cases=[]
 for i in range(2):
  text,source=choose(books,1053100000+i);rng=random.Random(1053200000+i);w=[rng.randrange(27),rng.randrange(27),0,0];q=list(range(83));rng.shuffle(q);ct=encrypt(w,q,text,27);framing(ct)
  ip=G/f'inputs/dev{i}.json';ap=G/f'answers/dev{i}.json';write(ip,dict(n=83,a=27,ct=ct,cr=[r[:n]for r,n in zip(text,SHAPE)]));write(ap,dict(w=w,q=q,text=text,source=source));assert decode_legal(w,q,ct,[[]for _ in ct],27)==text
  cases.append(dict(case=i,input=pin(ip),answer=pin(ap),source=source));clock('stage1_development_built',case=i)
 write(R/'DEV_SEAL1053.json',dict(cases=cases,before_tie_detection=True));return cases
if __name__=='__main__':build_dev()
