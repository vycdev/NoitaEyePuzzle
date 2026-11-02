"""Word-aligned public-book windows, with explicit provenance at every seam."""
from finnish_v4_929_legacy_common import *
BOOKCACHE={}
class Book:
 def __init__(self,bid,A):
  self.bid=bid;self.A=A;self.text=(O/f'text{bid}.txt').read_text();self.seq=np.load(O/f'seq{bid}.npy')
  self.starts=np.asarray([m.start() for m in re.finditer(r'(?<!\S)\S',self.text)],np.int64);self.cache={}
 def windows(self,n,trailing):
  k=(n,trailing)
  if k not in self.cache:
   st=self.starts;ends=st+n;ok=ends<len(self.text);st=st[ok];ends=ends[ok]
   # Trailing windows include their terminal separator; terminal body windows
   # finish on a full word, excluding the following separator.
   sp=np.frombuffer(self.text.encode('utf-32-le'),dtype='<u4')==32
   ok=sp[ends-1] if trailing else (~sp[ends-1]&sp[ends])
   self.cache[k]=st[ok]
  return self.cache[k]
 def choose(self,n,trailing,rng,exclude=()):
  ss=self.windows(n,trailing)
  if exclude:ss=ss[~np.isin(self.seq[ss],list(exclude))]
  if not len(ss):raise RuntimeError(('NO_WORD_WINDOW',self.bid,n,trailing,list(exclude)))
  s=int(ss[rng.randrange(len(ss))]);return self.text[s:s+n],dict(book=self.bid,offset=s,length=n,trailing_space=trailing)
def book(bid,A):
 if bid not in BOOKCACHE:BOOKCACHE[bid]=Book(bid,A)
 return BOOKCACHE[bid]
# Internal nodes identify the exact opening tree. A seam is always after a
# complete word and separator. Children have distinct first letters.
TOPO=([0,1,2,3,4,5,6,7,8],2,[([0,1,2],24,[0,1,2]),([3,4,5,6,7,8],5,[3,5,([4,6,7,8],9,[4,([6,7,8],20,[6,7,8])])])])
def natural(A,bid,seed,record=True):
 bk=book(bid,A);rng=random.Random(seed)
 for attempt in range(100):
  texts=['']*9;wins=[]
  def grow(node,start,exclude=()):
   if isinstance(node,int):ids=[node];end=L[node];children=[];trailing=False
   else:ids,end,children=node;trailing=True
   s,p=bk.choose(end-start,trailing,rng,exclude)
   for b in ids:texts[b]+=s;wins.append(dict(body=b,target_start=start,**p))
   first=alphabet(A).index(s[0]);used=[]
   for child in children:used.append(grow(child,end,used))
   return first
  grow(TOPO,0)
  pt=[sequence(s,A).tolist() for s in texts]
  if all(pt[i][f]!=pt[j][f] for i,j,f in TREE) and not any(pt[i][t:t+24]==pt[j][t:t+24] for i,j,f in TREE for t in range(f+1,min(L[i],L[j])-23)):
   validate(A,pt,wins);return dict(A=A,book=bid,seed=seed,attempts=attempt+1,plaintext=pt,windows=wins,framing='OPENINGS_ONLY_WORD_WINDOWS')
 raise RuntimeError('100 failed no24 repairs')
def validate(A,pt,wins):
 assert [len(b) for b in pt]==L
 for i,j,f in TREE:assert pt[i][:f]==pt[j][:f] and pt[i][f]!=pt[j][f]
 abc=alphabet(A);covered=set();large=set()
 for w in wins:
  bk=book(w['book'],A);s=w['offset'];n=w['length'];b=w['body'];t=w['target_start'];txt=''.join(abc[x] for x in pt[b][t:t+n])
  assert txt==bk.text[s:s+n] and (s==0 or bk.text[s-1]==' ') and txt[0]!=' '
  assert (txt[-1]==' ') if w['trailing_space'] else (txt[-1]!=' ' and bk.text[s+n]==' ')
  if t:assert pt[b][t-1]==A-1
  covered.update(OFF[b]+t+j for j in range(n))
  if n>=20:large.update(OFF[b]+t+j for j in range(n))
 assert len(covered)==1027
 p=read(G/'OPENINGS.json');flat=sum(pt,[])
 assert all(len({flat[q] for q in group})==1 for group in p['groups'])
 return dict(verbatim_characters=len(covered),long_window_characters=len(large),seams=len(wins)-9)

