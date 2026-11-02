"""Word-aligned public-book windows, with explicit provenance at every seam."""
from common904 import *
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

def full_attempt(A,bid):
 p=read(G/f'REAL{A}.json');bk=book(bid,A);ids=p['ids'];assigned={};receipt=[]
 # Round one: exact whole-body windows, respecting all existing and internal
 # equality classes, then first-fork inequalities. Finite scan, no sampled claim.
 for b,(o,n) in enumerate(zip(OFF,L)):
  ss=bk.windows(n,False);initial=len(ss);seen={}
  for t,g in enumerate(ids[o:o+n]):
   if g in assigned:ss=ss[bk.seq[ss+t]==assigned[g]]
   if g in seen:ss=ss[bk.seq[ss+t]==bk.seq[ss+seen[g]]]
   seen[g]=t
   if not len(ss):break
  receipt.append(dict(body=b,starting_windows=initial,equality_survivors=len(ss)))
  if not len(ss):break
  s=int(ss[0]);assigned.update({g:int(bk.seq[s+t]) for t,g in enumerate(ids[o:o+n])})
 round1=dict(round=1,method='whole-body verbatim windows with exact equality scan',filled_bodies=sum(x['equality_survivors']>0 for x in receipt),rows=receipt,success=len(receipt)==9 and all(x['equality_survivors'] for x in receipt))
 # Repair two: split all equality graph branches at separator vertices. A
 # branching class can be an entire-word separator. Adjacent separators cannot
 # belong to a normalized verbatim book window. This construction then fails.
 prev=collections.defaultdict(set);nxt=collections.defaultdict(set)
 for o,n in zip(OFF,L):
  for i in range(n-1):nxt[ids[o+i]].add(ids[o+i+1]);prev[ids[o+i+1]].add(ids[o+i])
 forced={i for i in range(len(p['groups'])) if len(prev[i])>1 or len(nxt[i])>1}
 adjacent=[i for o,n in zip(OFF,L) for i in range(o,o+n-1) if ids[i] in forced and ids[i+1] in forced]
 round2=dict(round=2,method='repair by separator seams at every branching equality class',forced_separator_classes=len(forced),adjacent_separator_conflicts=len(adjacent),witness_positions=adjacent[:8],success=False,scope='failure of this finite construction, not impossibility of any full-plan natural filler')
 return dict(A=A,book=bid,rounds=[round1,round2],fallback='authorized openings only after two failed constructions')

def run():
 checkpoint('stage1_before');t=time.monotonic();repairs=[full_attempt(A,SETS[A]['C'][0]) for A in [27,30]];rows=[]
 with (G/'filler_validation.jsonl').open('w') as f:
  for A in [27,30]:
   for i in range(64):
    bid=SETS[A]['C'][i%3];p=natural(A,bid,904020000+A*1000+i);v=validate(A,p['plaintext'],p['windows']);rows.append(dict(A=A,index=i,book=bid,seed=p['seed'],plaintext_hash=digest(p['plaintext']),attempts=p['attempts'],**v));f.write(canon(p)+'\n')
 out=dict(framing='OPENINGS_ONLY_WORD_WINDOWS',full_plan_repairs=repairs,validation_n_per_alphabet=64,all_equalities_and_forks_pass=True,no_seam_splits_a_word=True,verbatim_character_fraction=1.0,long_window_20plus_fraction=sum(r['long_window_characters'] for r in rows)/(128*1027),warning='Packets concatenate word-aligned windows from one book; local headers can be short lexical fragments. This is segmented book prose, not one contiguous passage or a guarantee of packet semantics.',rows=rows,seconds=time.monotonic()-t)
 write(R/'FILLER.json',out);charge('stage1_filler_build_and_validation',time.monotonic()-t);checkpoint('stage1_complete',framing=out['framing'],coverage=1.0,validated=128)
if __name__=='__main__':run()
