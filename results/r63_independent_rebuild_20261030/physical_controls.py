#!/Users/vycdev/eyeloop/venv/bin/python
import itertools,json,pathlib
from physical import transform
# Literal values worked from an identity five-card deck, S(i)=i+1 mod5,
# one rail-preserving swap (0,2), no queue; emit before pull.
k={'deck':list(range(5)),'read':[0,2],'S':[1,2,3,4,0], 'actions':[[3,2,1,4,0],[1,2,3,4,0]],'kind':'RAIL','d':0,'guard':False,'spare':4}
assert transform(k,[0,1,0])[0]==[0,1,2]
words=0
for d in [0,1,2,3]:
    k['d']=d
    for length in range(9):
        for w in itertools.product(range(2),repeat=length):
            a=transform(k,w); b=transform(k,w,inverse=True)
            assert a==b and transform(k,a[0],True)[0]==list(w) and transform(k,a[0],True,True)[0]==list(w)
            words+=1
path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/authenticated_fixture/packets.jsonl')
records=[]
for line in path.open():
    p=json.loads(line)
    if p['control'] or p['key']['kind'] not in ('K0','RAIL'): continue
    for pt,ct in zip(p['pt'],p['S']):
        for inv in (False,True):
            assert transform(p['key'],pt,inverse=inv)[0]==ct
            assert transform(p['key'],ct,decode=True,inverse=inv)[0]==pt
    records.append({'id':p['id'],'trial':p['trial'],'bodies':len(p['pt']),'characters':sum(map(len,p['pt']))})
print(json.dumps({'status':'PASS','tiny_words':words,'supplied_fixture_originals':records,'scope':'K0 and rail supplied-key physical only; no R_6_3 fixture in this closure; no new cohort'},indent=2))
