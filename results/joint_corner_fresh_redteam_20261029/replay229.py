"""Independent supplied-key replay of exactly the first EN/FI 229 groups."""
import hashlib, itertools, json
from core import provenance
PATH='/Users/vycdev/code/NoitaEyePuzzle/results/joint_corner_encoder_20261029/generated/pilot_packets.jsonl'
MASK=0xffffffff
class RNG:
 def __init__(self, trial,h,a):
  self.s=int.from_bytes(hashlib.sha256(json.dumps([214000000,'action','DP2',trial,h,a],separators=(',',':')).encode()).digest()[:4],'little')
 def below(self,n):
  self.s=(self.s+0x6d2b79f5)&MASK
  t=((self.s^(self.s>>15))*(self.s|1))&MASK
  t=((t + (((t^(t>>7))*(t|61))&MASK))&MASK)^t
  return (((t^(t>>14))&MASK)*n)//4294967296
 def shuffle(self,x):
  x=x[:]
  for i in range(len(x)-1,0,-1):
   j=self.below(i+1);x[i],x[j]=x[j],x[i]
  return x

def action(k,h,a):
 r=RNG(k['trial'],list(h),a); f,g=k['F'],k['N']; read=k['read']
 while True:
  u=list(range(k['n'])); fp=r.shuffle(f);gp=r.shuffle(g)
  for x,y in zip(f,fp):u[x]=y
  for x,y in zip(g,gp):u[x]=y
  xf=r.shuffle(f);xg=r.shuffle(g)
  for x,y in zip(xf,xg):
   if r.below(1000000000)<15673386:u[x],u[y]=u[y],u[x]
  if all(u[x]!=read[a] for x in read):return u

def replay(p):
 k=p['key']; A=len(k['read']); cache={}
 for plain,expected in zip(p['pt'],p['S']):
  deck=k['deck'][:]; h=(A,A); out=[]
  for logical in plain:
   physical=k.get('pi',list(range(A)))[logical];out.append(deck[k['read'][physical]])
   if p['mechanism']=='TB3': u=k['actions'][physical]
   elif p['mechanism']=='GX' and h[0]*(A+1)+h[1] not in k['gate_dp']:u=k['tc_actions'][physical]
   else:
    tag=(h,physical)
    if tag not in cache:cache[tag]=action(k,h,physical)
    u=cache[tag]
   deck=[deck[x] for x in u];h=(h[1],physical)
  assert out==expected, (p['trial'],p['id'],p['control'])
 before,after=provenance([len(x) for x in p['pt']],p['baseline_events'],p['edits'])
 assert before==p['copy']['source_union_tokens'] and after==p['copy']['copied_tokens']
 return len(cache)

def main():
 with open(PATH) as f: rows=[json.loads(line) for line in itertools.islice(f,24)]
 assert [(rows[0]['trial'],rows[0]['language']),(rows[12]['trial'],rows[12]['language'])]==[(229000005,'en'),(229000000,'fi')]
 assert all(x['trial']==rows[(i//12)*12]['trial'] for i,x in enumerate(rows))
 tables=sum(replay(x) for x in rows)
 print(json.dumps({'verdict':'PASS','groups':2,'packets':24,'characters':24648,'dense_tables':tables,'checks':['ciphertext replay','surviving copy-destination recount'],'scope':'fixed first EN and FI only'},indent=2))
if __name__=='__main__':main()
