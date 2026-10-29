"""Independent S1 copy extension and BE3 opening-plan replay."""
import hashlib,json,copy
from replay229 import RNG, MASK
OPEN=[24,24,24,5,9,5,20,20,20]
LENGTHS=[98,102,117,101,136,123,118,119,113]
PREFIX=[24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20]

def jsrng(tags):
 raw=json.dumps(tags,separators=(',',':')).encode()
 r=RNG.__new__(RNG);r.s=int.from_bytes(hashlib.sha256(raw).digest()[:4],'little');return r

def tree(pt):
 return [next((t for t in range(min(len(a),len(b))) if a[t]!=b[t]),min(len(a),len(b))) for i,a in enumerate(pt) for b in pt[i+1:]]

def forks():
 pairs=[[0]*9 for _ in range(9)];k=0
 for i in range(9):
  for j in range(i+1,9):pairs[i][j]=pairs[j][i]=PREFIX[k];k+=1
 result=[]
 for t in range(25):
  done=set()
  for i in range(9):
   if i in done:continue
   parent=[j for j in range(9) if j==i or pairs[i][j]>=t];done.update(parent)
   seen=set();children=[]
   for j in parent:
    if j in seen:continue
    group=[h for h in parent if h==j or pairs[j][h]>t];seen.update(group);children.append(group)
   if len(children)>1:result.append({'fork':t,'parent':parent,'children':children})
 return result

def build(record,level,namespace=236000000):
 p=copy.deepcopy(record['base']);trial=record['trial'];pt=p['pt'];events=p['events'];second=0
 if level=='S1':
  r=jsrng([namespace,'second-copy-opportunity',trial]); first=events[0]
  for i in range(9):
   if r.below(1000000)<600000:
    second+=1;at=OPEN[i]+1+r.below(len(pt[i])-OPEN[i]-p['original_motif_length'])
    if i not in (1,2):
     event={'phrase':0,'body':i,'at':at,'source':first['source'],'tokens':first['tokens'],'copy_pass':2}
     events.append(event);pt[i][at:at+len(event['tokens'])]=event['tokens']
 assert tree(pt)==PREFIX
 baseline=copy.deepcopy(pt);r=jsrng([121000000,'source','TB3',trial]);book=record['book_text'];alphabet=p['alphabet'];f=forks();rejects=0
 for attempt in range(1,100001):
  pt=copy.deepcopy(baseline);edits=[]
  for x in f:
   members=x['children'][r.below(len(x['children']))];at=x['fork']+1;L=3
   start=r.below(len(book)-L+1);tokens=[alphabet.index(ch) for ch in book[start:start+L]]
   changed=sum(pt[i][at+k]!=a for i in members for k,a in enumerate(tokens))
   for i in members:pt[i][at:at+L]=tokens
   edits.append({**x,'members':members,'L':L,'at':at,'start':start,'tokens':tokens,'changed':changed,'masked':0})
  if tree(pt)==PREFIX:break
  rejects+=1
 else:raise RuntimeError('BE3 cap')
 return {'pt':pt,'baseline':baseline,'events':events,'edits':edits,'attempts':attempt,'rejections':rejects,'second_optional_count':second,'book':p['book'],'alphabet':alphabet}
