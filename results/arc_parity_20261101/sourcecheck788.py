"""Direct constraints and independent Python reconstruction of781 record suffixes."""
import re,hashlib,json
from pathlib import Path
MASK=(1<<32)-1
_books={}
def load_book(root,bookid):
 if bookid in _books:return _books[bookid]
 protocol=json.loads((root/'results/marathon37_20261030/generated/closure/vendor/results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())
 b=next(b for b in protocol['source']['books']if b['book']==bookid);p=root/b['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256'];text=raw.decode('utf-8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
 if m:text=text[m.end():]
 m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
 if m:text=text[:m.start()]
 alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ 'if b['language']=='en'else'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
 text=re.sub('[^A-Z]+'if b['language']=='en'else'[^A-ZÄÖÅ]+',' ',text.upper()).strip();_books[bookid]=dict(text=text,alphabet=alphabet,language=b['language'],sha256=b['sha256']);return _books[bookid]
class RNG:
 def __init__(self,law,trial):self.x=int.from_bytes(hashlib.sha256(json.dumps([781000000,'source',law,trial],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  self.x=(self.x+0x6d2b79f5)&MASK;s=self.x;t=((s^(s>>15))*(s|1))&MASK;t=(t^(t+(((t^(t>>7))*(t|61))&MASK)))&MASK
  return((t^(t>>14))&MASK)*n//(1<<32)
def record(q,book,OPEN,L):
 W=re.findall(r'[^ ]+ *',book['text']);r=RNG(q['law'],q['trial']);streams=[[]for _ in range(9)];plan=[]
 def shuffle(v):
  v=list(v)
  for i in range(len(v)-1,0,-1):j=r.below(i+1);v[i],v[j]=v[j],v[i]
  return v
 def passage(n):
  at=r.below(len(W)-n);return W[at:at+n]
 def words(n):return[W[r.below(len(W))]for _ in range(n)]
 def add(i,kind,ww,donor=None):
  start=OPEN[i]+1+sum(map(len,streams[i]));streams[i].extend(ww);text=''.join(ww);plan.append(dict(body=i,kind=kind,donor=donor,start=start,end=start+len(text),text=text))
 bodies=shuffle(range(9));labels=[passage(7)for _ in range(3)];lists=[[]for _ in range(9)]
 for k,w in enumerate(labels):
  order=shuffle(bodies);degree=3+r.below(3)
  for i in order[:degree]:lists[i].append(k)
 for i in range(9):
  for k in lists[i]:add(i,'real-word-field',words(1+r.below(2)));add(i,'unique-form-label',labels[k],k)
 pt=[]
 for i in range(9):
  text=''.join(streams[i])
  while len(text)<L[i]-OPEN[i]-1:text+=''.join(passage(12))
  pt.append(q['pt'][i][:OPEN[i]+1]+[book['alphabet'].index(c)for c in text[:L[i]-OPEN[i]-1]])
 assert pt==q['pt']and plan==q['plan'],'independent record suffix replay'
 return True
