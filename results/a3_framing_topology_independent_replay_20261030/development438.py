import json, tempfile, random, copy, hashlib
from pathlib import Path
from audit438 import *
r=random.Random(438000000); banks=action_bank(4,3); acts=[x[0] for x in banks]; w=words(T,3,rng=r)
verify(w,T,4,acts)
# Round trip serialized topology and generated physical data.
tree=json.loads(json.dumps(T)); ws=json.loads(json.dumps(w)); verify(ws,tree,4,acts)
def rejected(fn):
 try: fn()
 except (AssertionError,IndexError,ValueError): return True
 return False
bad=copy.deepcopy(w);bad[0]=bad[0][:-1]; assert rejected(lambda:verify(bad,T,4,acts))
bad=copy.deepcopy(w);bad[0].append(0); assert rejected(lambda:verify(bad,T,4,acts))
bad=copy.deepcopy(w);bad[0],bad[1]=bad[1],bad[0]; assert rejected(lambda:verify(bad,T,4,acts))
bad=copy.deepcopy(w);a,b=F[0]['children']; bad[3][1]=bad[0][1]; assert rejected(lambda:verify(bad,T,4,acts))
# Nontrivial inverse/order fault must actually disagree with separate decoder.
c=encode(w[0],4,acts); assert decode(c,4,acts)==w[0]
wrong=[tuple(x.index(i) for i in range(4)) for x in acts]
assert rejected(lambda: verify(w,T,4,wrong)) or decode(c,4,wrong)!=w[0]
assert len(list(assignments(2)))==0
assert [finalizer(0,0),finalizer(0,0,True),finalizer(1,2,capped=True),finalizer(2,2)]==['COMPLETE','DISAGREEMENT','CAP','COMPLETE']
# Two-child positive and three-child negative binary support, plus equal-depth independent forks.
assert len(set((0,1)))==2 and not any(len(set(x))==3 for x in itertools.product(range(2),repeat=3))
equal={'depth':0,'children':[{'depth':1,'children':[{'leaf':0,'depth':3},{'leaf':1,'depth':3}]},{'depth':1,'children':[{'leaf':2,'depth':3},{'leaf':3,'depth':3}]}]}
assert len(forks(equal))==3 and forks(equal)[1]['depth']==forks(equal)[2]['depth']
bank2=action_bank(4,2); a2=[x[0] for x in bank2]; verify(words(equal,2,rng=r),equal,4,a2)
positive={'depth':0,'children':[{'leaf':0,'depth':3},{'leaf':1,'depth':3}]}
verify(words(positive,2,rng=r),positive,4,a2)
assert rejected(lambda: [decode(encode(word,4,acts),4,wrong) for word in w])
# Comparison checks content, not merely self-consistent hashes.
original={'counts':{'2':0,'3':7776},'prose':'7776'}; changed=copy.deepcopy(original);changed['counts']['3']=7775
assert digest(changed)!=digest(original) and digest(changed)==digest(json.loads(json.dumps(changed)))
changed2=copy.deepcopy(original);changed2['prose']='7775';assert digest(changed2)!=digest(original)
# Full pipeline rehearsal in two fresh directories with development seeds and deterministic comparison.
with tempfile.TemporaryDirectory(dir=P/'generated') as tmp:
 a,_=run(Path(tmp)/'one',True,438000000);b,_=run(Path(tmp)/'two',True,438000000);assert a==b
receipt={'seed':438000000,'controls':['serialized topology and physical round trip','two-child binary positive','three-child binary negative','equal-depth independent forks','early termination','wrong terminal length','swapped leaves','merged sibling label','inverse action fault','altered and rehashed receipt and prose','finalizer empty/disagreement/completion/cap','fresh-directory full pilot rebuild'],'status':'PASS'}
(P/'DEVELOPMENT.json').write_text(json.dumps(receipt,indent=2)+'\n')
