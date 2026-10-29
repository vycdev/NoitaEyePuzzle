import itertools,json,hashlib,time,datetime
from pathlib import Path
from atlas import Atlas
root=Path('/Users/vycdev/code/NoitaEyePuzzle')
hand=root/'results/marathon16_20261029/generated/hand_packets.jsonl'
raw=hand.read_bytes()
assert hashlib.sha256(raw).hexdigest()=='fe524073431efc130a7b886f535efd6a6c2a912d9d3a1fdab74f76b0bda927a4'
cases=[json.loads(x) for x in raw.splitlines()]
result={}
for q in cases:
    if q['id'] not in ('AC3','DC3'): continue
    e=Atlas(q['key'],214000000)
    output,states,_=e.gather(q['input'],trace=True)
    assert output==q['output'] and states==q['states']
    assert e.scatter(output,True)==q['input'] and e.scatter(q['input'])==output
    result[q['id']]={'states':len(states),'status':'PASS'}
# All 120 entering five-site decks; distinct histories, then common suffix.
tested=0
for model in ('AC3','DC3'):
    key={'id':model,'trial':225000010,'deck':[2,4,0,1,3],'read':[0,2]}
    m=Atlas(key)
    for d in itertools.permutations(range(5)):
        w=[0,1,1,0,1,0,0,1,1,1,0,0]
        a,_,_=m.gather(w,deck=d,h=[0,1,0])
        b,_,_=m.gather(w,deck=key['deck'],h=[1,0,1])
        f={};rev={}
        for x,y in zip(a[3:],b[3:]):
            assert f.setdefault(x,y)==y and rev.setdefault(y,x)==x
        assert all(x!=y for x,y in zip(a,a[1:]))
        tested+=1
    for seq in itertools.product(range(2),repeat=8):
        x,_,_=m.gather(seq)
        assert m.scatter(seq)==x and m.scatter(x,True)==list(seq)
result['tiny']={'entering_decks':tested,'roundtrips':512,'synchronization_after_three':True,'no_doubles':True}
for key in ({'id':'AC3','trial':1,'deck':[0,0,1],'read':[0]}, {'id':'AC3','trial':1,'deck':[0,1,2],'read':[0,0]}):
    try: Atlas(key)
    except ValueError: pass
    else: raise AssertionError('malformed key accepted')
result['malformed_key']='PASS'
Path(__file__).with_name('PRECHECK_CODEC.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
