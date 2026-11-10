"""1260 partial-name calibration, exact pin adapters only; no fresh plants."""
from nh1266_convert import *
import nh1266_soft as soft
from nh1266_soft import joint_relax,hard,bootstrap
from scipy.optimize import linear_sum_assignment
# Evaluate the frozen 1260 solver definitions with owned storage and pin support.
_original_anchors=soft.anchors

def pinned_anchors(p):
 mask,pins,conflicts=_original_anchors(p)
 for g,v in p.get('fixed_names',{}).items():
  g=int(g)
  if (g in pins and pins[g]!=v) or any(y!=g and x==v for y,x in pins.items()):conflicts.append([g,v])
  pins[g]=v
 mask[:]=1
 for g,v in pins.items():mask[g,:]=0;mask[:,v]=0;mask[g,v]=1
 return mask,pins,conflicts
soft.anchors=pinned_anchors
_Base=MatrixWords
class PinWords(_Base):
 def setup(self):
  if not super().setup():return False
  for g,v in self.p.get('fixed_names',{}).items():self.clause(self.q[int(g)][v])
  return True
# exact() globals live in the converter module.
import nh1266_convert as conv
conv.MatrixWords=PinWords
defs('scripts/nm1260_solver.py',{'name_alternatives','solve'},globals())
defs('scripts/rx1254_pilot.py',{'queried','accuracy'},globals())

def prepare():
 clock('stage1_prepare');cases=[];reach=[]
 for ci,c in enumerate(read(ROOT/'results/tcnames_1260_20261110/INPUTS_pilot26.json')['cases']):
  if c['type']!='plant':continue
  p=read(ROOT/c['input']['path']);ans=read(ROOT/c['answer']['path']);n=len(ans['q']);rs=model.banks(n,len(ans['T']));depth=[]
  for text,ct in zip(ans['plaintext'],p['ciphertext']):
   deck=list(range(n));touched=set()
   for d,(x,y) in enumerate(zip(text,ct)):
    while len(depth)<=d:depth.append(dict(depth=len(depth),observations=0,untouched=0))
    card=deck[rs[x]];depth[d]['observations']+=1;depth[d]['untouched']+=int(card not in touched)
    rot=deck[1:]+deck[:1]
    for site,v in enumerate(ans['T'][x]):
     if site!=v:touched.add(rot[v])
    deck=[rot[v] for v in ans['T'][x]]
  reach.append(dict(tag=c['tag'],depths=depth,definition='Physical reset-card identity never in any earlier moved support; cyclic advance alone does not mark touched.'))
  rng=random.Random(1266000000100+ci);random_order=list(range(n));rng.shuffle(random_order)
  earliest=sorted(range(n),key=lambda y:(min((t for rr in p['ciphertext'] for t,v in enumerate(rr) if v==y),default=10**9),y))
  for f in (25,50,75):
   for way,order in [('random',random_order),('early',earliest)]:
    take=round(n*f/100);tag=f'diag_{c["language"]}_{f}_{way}';pp=dict(p,fixed_names={str(y):ans['q'][y] for y in order[:take]},cap=600)
    write(G/'inputs'/(tag+'.json'),pp);cases.append(dict(tag=tag,reference=c,way=way,fraction=f,count=take))
 dump('REACH1266',dict(rows=reach));dump('DIAG_INPUTS1266',dict(cases=cases,selected_before_calls=True));return cases

def run():
 from concurrent.futures import ThreadPoolExecutor
 cases=prepare();rows=[]
 # Same fraction/method for the two languages together; at most two workers.
 cases.sort(key=lambda c:(c['fraction'],c['way'],c['tag']))
 with ThreadPoolExecutor(max_workers=2) as ex:
  for begin in range(0,len(cases),2):
   pair=cases[begin:begin+2];fs=[ex.submit(launch,c['tag'],read(G/'inputs'/(c['tag']+'.json')),'diag') for c in pair]
   for c,fut in zip(pair,fs):
    o,r=fut.result();ref=c['reference'];p=read(ROOT/ref['input']['path']);ans=read(ROOT/ref['answer']['path']);P=np.load(str(ROOT/r['output']['path'])+'.marginals.npy');Q=np.load(str(ROOT/r['output']['path'])+'.names.npy')
    for key in o['keys']:
     model.verify(p,key);assert all(key['q'][int(g)]==v for g,v in read(G/'inputs'/(c['tag']+'.json'))['fixed_names'].items())
    rows.append(dict(r,fraction=c['fraction'],way=c['way'],language=ref['language'],count=c['count'],certified=bool(o['keys']),names_top1=int((Q.argmax(axis=1)==np.asarray(ans['q'])).sum()),moves=accuracy(P,ans,queried(dict(p,crib=ans['plaintext']),ans))))
   dump('DIAG1266',dict(rows=rows,completed=len(rows),planned=len(cases)));clock('stage1_pair_'+str(begin))
 checkpoint('Stage1 partial-name curve and clean-card reach')
if __name__=='__main__':run()
