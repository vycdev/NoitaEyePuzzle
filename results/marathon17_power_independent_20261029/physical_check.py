"""Synthetic supplied-key replay via site-indexed decks, independently implemented."""
import hashlib,json,pathlib
MASK=(1<<32)-1
class Generator:
 def __init__(self,*args):
  b=json.dumps([214000000,*args],separators=(',',':')).encode();self.x=int.from_bytes(hashlib.sha256(b).digest()[:4],'little')
 def pick(self,n):
  self.x=(self.x+0x6d2b79f5)&MASK;x=self.x;y=((x^(x>>15))*(1|x))&MASK;y=((y+(((y^(y>>7))*(61|y))&MASK))&MASK)^y;return (((y^(y>>14))&MASK)*n)>>32
 def permute(self,values):
  a=list(values)
  for i in range(len(a)-1,0,-1):
   j=self.pick(i+1);a[i],a[j]=a[j],a[i]
  return a
class Codec:
 def __init__(self,key):self.k=key;self.cache={};self.A=len(key['read'])
 def action(self,h,a):
  k=self.k
  if 'actions' in k:return k['actions'][a]
  if k['id']=='GX' and h[0]*(self.A+1)+h[1] not in k['gate_dp']:return k['tc_actions'][a]
  z=(tuple(h),a)
  if z in self.cache:return self.cache[z]
  r=Generator('action','DP2',k['trial'],h,a);N=len(k['deck'])
  for attempt in range(100000):
   U=list(range(N))
   for pool in (k['F'],k['N']):
    for x,y in zip(pool,r.permute(pool)):U[x]=y
   for x,y in zip(r.permute(k['F']),r.permute(k['N'])):
    if r.pick(10**9)/1e9<k['c']:U[x],U[y]=U[y],U[x]
   if k['read'][a] not in {U[x] for x in k['read']}:
    assert len(set(U))==N;self.cache[z]=U;return U
  raise ValueError('no legal action')
 def transform(self,values,decode):
  k=self.k;deck=k['deck'][:];h=[self.A]*k.get('H',0);pi=k.get('pi',list(range(self.A)));out=[]
  for x in values:
   if decode:
    site=deck.index(x);a=next(i for i,p in enumerate(pi) if k['read'][p]==site)
   else:a=x
   physical=pi[a];out.append(a if decode else deck[k['read'][physical]])
   U=self.action(h,physical);deck=[deck[U[p]] for p in range(len(deck))]
   if h:h=h[1:]+[physical]
  return out

def run():
 root=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results'); checks=[]
 for study,ids in [('joint_corner_encoder',['TB3-S0','DP2-S0','GX-S0']),('marathon16',['TB3','DP2'])]:
  path=root/(study+'_20261029')/'generated/pilot_packets.jsonl'; packets={}
  for line in path.open():
   q=json.loads(line)
   if q['id'] in ids and not q['control']:packets[q['id'],q['trial']]=q
  trials=sorted(t for id,t in packets if id==ids[0]); selected=[]
  for lang in ('en','fi'):selected+= [t for t in trials if packets[ids[0],t]['language']==lang][:2]
  for t in selected:
   for id in ids:
    q=packets[id,t]; c=Codec(q['key']);chars=0
    for plain,cipher in zip(q['pt'],q['S']):
     assert c.transform(plain,False)==cipher and c.transform(cipher,True)==plain;chars+=len(cipher)
    checks.append({'study':study,'trial':t,'id':id,'language':q['language'],'characters':chars})
 out={'status':'PASS','packets':len(checks),'characters':sum(x['characters'] for x in checks),'checks':checks}
 (pathlib.Path(__file__).parent/'PHYSICAL.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps({'status':'PASS','packets':len(checks),'characters':out['characters']}))
if __name__=='__main__':run()
