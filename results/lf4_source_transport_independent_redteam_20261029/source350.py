#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent synthetic book sampling; no Eye input. Exact data reads only."""
import hashlib,json,re,sys
from pathlib import Path
from collections import Counter
ROOT=Path(__file__).resolve().parents[2]
OUT=Path(__file__).resolve().parent
BOOKS=[('en',1400,'results/near_class_replication_20261025/generated/sources/pg1400.txt','9a637118af8e953e9764ec603d9b0a032883384d465acac2e27966a80cf1c6f8'),('en',1342,'results/near_class_recovery_gate_20261025/generated/sources/pg1342.txt','3f6bb9d6f78e0293b56acd4714dd68cb7d6d1d293402031ce9d5a216bcaf9d75'),('en',5186,'data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),('fi',11940,'results/near_class_replication_20261025/generated/sources/pg11940.txt','b87d2858e94d87c346b99efc3a8346c8344d2a0a99ed0ca2eb04cba82e313db7'),('fi',13691,'results/near_class_recovery_gate_20261025/generated/sources/pg13691.txt','0183ad86ab8b1c45547c3faff7b73892886b57d5f19613ff530803bb068c6bdf'),('fi',13920,'results/near_class_recovery_gate_20261025/generated/sources/pg13920.txt','8c9bf20b2c61f6928b98273422e93bd3e3f7363ad7e0d76e867feb61195c8888'),('fi',36190,'results/near_class_recovery_gate_20261025/generated/sources/pg36190.txt','868485857fa444782287c0f5aa1de826f8f35cc4e007d6c3e3ff8eca51aaa3a9'),('fi',7000,'data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),('fi',45046,'data/raw/gutenberg_45046_finnish.txt','b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2')]
L=[98,102,117,101,136,123,118,119,113]
P=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]
class RNG:
 def __init__(self,seed):self.s=seed
 def below(self,n):
  self.s=(self.s+0x6d2b79f5)&0xffffffff
  z=self.s;z=((z^(z>>15))*(z|1))&0xffffffff
  z=(z ^ ((z+(((z^(z>>7))*(z|61))&0xffffffff))&0xffffffff))&0xffffffff
  return ((z^(z>>14))*n)//4294967296

def stream(family,trial,salt=350000000):
 raw=json.dumps([salt,'source',family,trial],separators=(',',':')).encode()
 return RNG(int.from_bytes(hashlib.sha256(raw).digest()[:4],'little'))

def book(index):
 # Only these nine exact paths are authorized. The checksum is checked before decoding.
 if not 0<=index<len(BOOKS):raise ValueError('book outside allowlist')
 lang,num,rel,pin=BOOKS[index]
 candidates=(ROOT/rel,Path('/Users/vycdev/code/NoitaEyePuzzle')/rel)
 p=next((p for p in candidates if p.is_file()),None)
 if p is None:raise FileNotFoundError(rel)
 raw=p.read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('book hash mismatch')
 text=raw.decode('utf-8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',text,re.I)
 if m:text=text[m.end():]
 m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',text,re.I)
 if m:text=text[:m.start()]
 alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')+' '
 text=re.sub('[^A-Z'+('ÄÖÅ' if lang=='fi' else '')+']+',' ',text.upper()).strip()
 vals=[alpha.index(x) for x in text];u=[0]*len(alpha);matrix=[[0]*len(alpha) for _ in alpha]
 for i,x in enumerate(vals):u[x]+=1;matrix[x][vals[(i+1)%len(vals)]]+=1
 return {'book':num,'language':lang,'alphabet':alpha,'text':vals,'unigram':u,'transitions':matrix}

def weighted(counts,rng):
 v=rng.below(sum(counts))
 for i,n in enumerate(counts):
  v-=n
  if v<0:return i
 raise AssertionError('empty distribution')

def make(family,trial,b,salt=350000000):
 if family not in ('contiguous','unigram','markov'):raise ValueError('family')
 A=len(b['alphabet']);r=stream(family,trial,salt);v=b['text'];u=b['unigram'];mat=b['transitions']
 def draw(n):
  if family=='contiguous':
   pos=r.below(len(v)-n+1);return v[pos:pos+n]
  if not n:return []
  out=[weighted(u,r)]
  while len(out)<n:
   row=u if family=='unigram' else mat[out[-1]]
   out.append(weighted(row if sum(row) else u,r))
  return out
 def shuffled(values):
  a=values[:]
  for i in range(len(a)-1,0,-1):
   j=r.below(i+1);a[i],a[j]=a[j],a[i]
  return a
 pairs=[[0]*9 for _ in range(9)];k=0
 for i in range(9):
  for j in range(i+1,9):pairs[i][j]=pairs[j][i]=P[k];k+=1
 base=draw(max(L));pt=[base[:n] for n in L]
 for pos in range(25):
  seen=set()
  for i in range(9):
   if i in seen:continue
   parent=[j for j in range(9) if j==i or pairs[i][j]>=pos];seen.update(parent)
   children=[];used=set()
   for j in parent:
    if j in used:continue
    child=[h for h in parent if h==j or pairs[j][h]>pos];used.update(child);children.append(child)
   if len(children)>1:
    letters=shuffled(list(range(A)))[:len(children)]
    for group,letter in zip(children,letters):
     tail=draw(max(L[j] for j in group)-pos-1)
     for j in group:pt[j][pos:]=[letter]+tail[:L[j]-pos-1]
 def lcp(a,b):
  for i,(x,y) in enumerate(zip(a,b)):
   if x!=y:return i
  return min(len(a),len(b))
 assert [lcp(pt[i],pt[j]) for i in range(9) for j in range(i+1,9)]==P
 assert list(map(len,pt))==L
 return pt

if __name__=='__main__':
 if sys.argv[1]=='manifest':
  for i in range(9):
   b=book(i);print(json.dumps({'book':b['book'],'length':len(b['text']),'unigram':b['unigram'],'transition_sha256':hashlib.sha256(json.dumps(b['transitions'],separators=(',',':')).encode()).hexdigest()}))
 else:
  family,trial,index=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]);print(json.dumps(make(family,trial,book(index))))
