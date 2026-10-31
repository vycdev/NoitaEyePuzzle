"""Second implementation, from the written source recipes, in Python.

No JavaScript builder is imported. The pinned TB3 prefix is separately replayed
by prefixcheck781.cjs; this module reconstructs every newly written suffix.
"""
from common781 import *
import re,struct
MASK=(1<<32)-1
class RNG:
 def __init__(self,law,trial):self.x=int.from_bytes(hashlib.sha256(json.dumps([781000000,'source',law,trial],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  assert n>0;self.x=(self.x+0x6d2b79f5)&MASK;s=self.x;t=((s^(s>>15))*(s|1))&MASK;t=(t^(t+(((t^(t>>7))*(t|61))&MASK)))&MASK
  return ((t^(t>>14))&MASK)*n//(1<<32)
def jsha(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
BOOKS=None
def books():
 global BOOKS
 if BOOKS is not None:return BOOKS
 protocol=read(ROOT/'results/marathon37_20261030/generated/closure/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json');BOOKS={}
 for b in protocol['source']['books']:
  p=LANE3/'results/sticky_class_dose_20261030/generated/public'/b['path'];assert sha(p)==b['sha256'];text=p.read_text();m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
  if m:text=text[m.end():]
  m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
  if m:text=text[:m.start()]
  alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ '+('' if b['language']=='en' else '')
  if b['language']=='fi':alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
  text=re.sub('[^A-Z]+' if b['language']=='en' else '[^A-ZÄÖÅ]+',' ',text.upper()).strip();BOOKS[b['book']]=dict(text=text,alphabet=alphabet,words=re.findall(r'[^ ]+ *',text),language=b['language'],raw_pin=b['sha256'])
 return BOOKS
def rebuild(q):
 law=q['law'];b=books()[q['book']];W=b['words'];r=RNG(law,q['trial']);A=len(b['alphabet'])
 if law=='BASELINE':return q['pt'],None
 def shuffle(v):
  v=list(v)
  for i in range(len(v)-1,0,-1):j=r.below(i+1);v[i],v[j]=v[j],v[i]
  return v
 def word():return W[r.below(len(W))]
 def words(n):return [word() for _ in range(n)]
 def passage(n):
  at=r.below(len(W)-n);return W[at:at+n]
 streams=[[] for _ in L];plan=[]
 def add(i,kind,ww,donor=None):
  start=OPEN[i]+1+sum(map(len,streams[i]));streams[i].extend(ww);text=''.join(ww);plan.append(dict(body=i,kind=kind,donor=donor,start=start,end=start+len(text),text=text))
 bodies=shuffle(range(9))
 if law=='CIRCULATION_URN':
  lists=[[] for _ in L];donors=[passage(6) for _ in range(4)]
  for k,w in enumerate(donors):
   order=shuffle(bodies);degree=2+r.below(4)
   for i in order[:degree]:lists[i].append(k)
  for i in range(9):
   add(i,'private-introduction',words(1+r.below(3)))
   for k in shuffle(lists[i]):add(i,'circulated-excerpt',donors[k],k);add(i,'private-comment',words(1+r.below(3)))
 elif law=='FOOTNOTE_MATCHING':
  for k in range(4):
   w=passage(7)
   for i in bodies[2*k:2*k+2]:add(i,'private-reply',words(4));add(i,'one-footnote',w,k)
 elif law=='EDITORIAL_SYNOPSIS':
  master=passage(24);lists=[[] for _ in L]
  for k in range(4):
   for j in range(3):lists[bodies[(3*k+j)%9]].append(k)
  for i in range(9):
   add(i,'private-heading',words(1))
   for k in shuffle(lists[i]):add(i,'section',master[6*k:6*k+6],k);add(i,'editor-comment',words(2))
 elif law=='RECORD_LEMMA_FIELDS':
  labels=[passage(7) for _ in range(3)];lists=[[] for _ in L]
  for k,w in enumerate(labels):
   order=shuffle(bodies);degree=3+r.below(3)
   for i in order[:degree]:lists[i].append(k)
  for i in range(9):
   for k in lists[i]:add(i,'real-word-field',words(1+r.below(2)));add(i,'unique-form-label',labels[k],k)
 elif law=='CANON_ELISIONS':
  for g in range(3):
   m=passage(40)
   for v in range(3):
    i=bodies[3*g+v];add(i,'entry',words(v+1))
    for j,w in enumerate(m[v:]):add(i,'voice-elision' if j%5==4 else 'canon-word',words(1) if j%5==4 else [w],None if j%5==4 else f'{g}:{j+v}')
 elif law=='CUMULATIVE_STANZA':
  stanza=[passage(6) for _ in range(5)]
  for k,i in enumerate(bodies):
   add(i,'private-salutation',words(1+k%3))
   for j in range(k//2+1):add(i,'cumulative-stanza',stanza[j],j);add(i,'performance-aside',words(1))
 elif law=='PROTECTED_QUOTE_REVISIONS':
  for g in range(3):
   m=passage(32)
   for v in range(3):
    i=bodies[3*g+v];add(i,'private-preface',words(v+1));j=0
    while j<len(m):
     if j in [5,17]:add(i,'inserted-comment',words(v+1));add(i,'protected-quotation',m[j:j+6],f'{g}:{j}');j+=6
     else:
      if (j+v)%9!=0:add(i,'revisable-word',[m[j]],f'{g}:{j}')
      j+=1
 elif law=='RECIPROCAL_WORD_DEBT':
  for g in range(3):
   m=passage(32)
   for v in range(3):
    i=bodies[3*g+v];insert=word();deletion=next((j for j,w in enumerate(m) if j>=8 and len(w)==len(insert)),-1);add(i,'private-lead',words(1))
    for j,w in enumerate(m):
     if j==2+v:add(i,'inserted-word',[insert])
     if j!=deletion:add(i,'common-word',[w],f'{g}:{j}')
 elif law=='READING_TOUR':
  clauses=[passage(6) for _ in range(5)];used=[0]*5
  for i in bodies:
   add(i,'tour-heading',words(1));k=r.below(5)
   for j in range(3):
    if used[k]<5:used[k]+=1;add(i,'ordered-stop',clauses[k],k);add(i,'reader-response',words(1+r.below(2)))
    k=(k+1)%5
 elif law=='TWO_PARENT_COLLATION':
  parents=[passage(48),passage(48)]
  for k,i in enumerate(bodies):
   p=k%2;add(i,'private-heading',words(1))
   for j,w in enumerate(parents[p]):
    if j%12==11:add(i,'inserted-comparison',words(1))
    add(i,'variant-word' if j%4==3 else 'parent-word',words(1) if j%4==3 else [w],None if j%4==3 else f'{p}:{j}')
 elif law=='SENTENCE_REVISION_BRANCHES':
  docs=[]
  for k,i in enumerate(bodies):
   m=[w[:] for w in docs[(k-1)//2]] if k else [passage(6) for _ in range(5)]
   if k:
    m.pop(r.below(len(m)));at=r.below(len(m)+1);m.insert(at,passage(6))
   docs.append(m);add(i,'private-revision-heading',words(1+k%3))
   for w in m:add(i,'revised-sentence',w,jsha(w))
 elif law=='INDEXED_ABSTRACTS':
  entries=[passage(6) for _ in range(9)];used=[0]*9
  for i in bodies:
   add(i,'private-title',words(1))
   for j in range(2):
    choices=[k for k in range(9) if used[k]<3];k=choices[r.below(len(choices))];used[k]+=1;add(i,'abstract-entry',entries[k],k);add(i,'independent-assessment',words(2))
 else:raise ValueError(law)
 pt=[]
 for i in range(9):
  text=''.join(streams[i])
  while len(text)<L[i]-OPEN[i]-1:text+=''.join(passage(12))
  pt.append(q['pt'][i][:OPEN[i]+1]+[b['alphabet'].index(c) for c in text[:L[i]-OPEN[i]-1]])
 return pt,plan
