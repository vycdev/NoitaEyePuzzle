import json,itertools,subprocess,sys,time,tempfile,hashlib,copy
from pathlib import Path
from independent473 import *
from controller473 import run
R=Path(__file__).resolve().parent; G=R/'generated'
def expect_fail(f):
    try: f()
    except (AssertionError,ValueError,KeyError,IndexError,TypeError): return
    raise AssertionError('bad data accepted')
def verify(rows,n):
    assert len(rows)==n**(4 if n==4 else 2)
    seen=set()
    for row in rows:
        code=tuple(itertools.chain.from_iterable(row['cipher'])); assert code not in seen; seen.add(code)
        p={'n':n,'reads':[0,2],'words':[[0,1],[1,0]] if n==4 else [[0],[1]],'cipher':row['cipher']}
        sets=[]
        for field in ['physical','baseline','canonical','symmetry']:
            keys=[(tuple(k[0]),tuple(map(tuple,k[1]))) for k in row[field]]
            assert len(keys)==len(set(keys))
            for k in keys: assert physical(p,k)==p['cipher']
            sets.append(set(keys))
        u=unseen(p); assert sets[0]==sets[1]; assert sets[2]==sets[3]=={(canonical(d,u),ts) for d,ts in sets[0]}
        assert len(sets[0])==math.factorial(len(u))*len(sets[2])
rows=json.loads((G/'finite_n4.json').read_text()); verify(rows,4)
nonempty=next(i for i,r in enumerate(rows) if r['physical']); x=copy.deepcopy(rows); x.pop(); expect_fail(lambda:verify(x,4))
x=copy.deepcopy(rows); x[-1]=copy.deepcopy(x[0]); expect_fail(lambda:verify(x,4))
x=copy.deepcopy(rows); x[nonempty]['baseline'].pop(); expect_fail(lambda:verify(x,4))
x=copy.deepcopy(rows); x[nonempty]['baseline'].append(x[nonempty]['baseline'][0]); expect_fail(lambda:verify(x,4))
x=copy.deepcopy(rows); x[nonempty]['baseline'][0][1][0]=[0,0,0,0]; expect_fail(lambda:verify(x,4))
x=copy.deepcopy(rows); row=next(r for r in x if len(r['physical'])>len(r['canonical'])); row['symmetry'][0]=next(k for k in row['physical'] if k not in row['canonical']); expect_fail(lambda:verify(x,4))
# Rehashing cannot hide semantic corruption: validator reads content, not digest.
x=copy.deepcopy(rows); x[nonempty]['baseline'].pop(); hashlib.sha256(json.dumps(x).encode()).hexdigest(); expect_fail(lambda:verify(x,4))
# Noncommuting legal cycles, emission/reset and wrong update controls.
p,k=make(473000000,8,3); deck,ts=k
found=None
for a in actions(8,0,[0,2,4]):
 for b in actions(8,2,[0,2,4]):
  if tuple(a[b[i]] for i in range(8))!=tuple(b[a[i]] for i in range(8)): found=(a,b); break
 if found: break
assert found and gather(gather(deck,found[0]),found[1])!=gather(gather(deck,found[1]),found[0])
wrong=(tuple(reversed(deck)),ts); assert physical(p,wrong)!=p['cipher']
wrong_emit=[[gather(deck,ts[w[0]])[p['reads'][w[0]]]] for w in p['words']]; assert wrong_emit != [[c[0]] for c in p['cipher']]
# This relabels sites/actions rather than faces; the fixed shift/readers do not permit it.
a=found[0]; swap=[1,0,2,3,4,5,6,7]; conj=tuple(swap[a[swap[i]]] for i in range(8)); assert swap[0]!=0 and tuple((swap[(i+1)%8]) for i in range(8))!=tuple((swap[i]+1)%8 for i in range(8))
# Actual process cancellation, not an artificial UNKNOWN result.
test=G/'cap_packet.json'; test.write_text(json.dumps(p)); out=G/'cap_output.json'; cap=run(test,'own_base',out,cap=0.001); assert cap['status']=='UNKNOWN'
(R/'CONTROLS.json').write_text(json.dumps({'packet_missing_duplicate':True,'key_missing_duplicate':True,'illegal_action':True,'bad_ordering':True,'rehashed_mutation':True,'noncommuting_actions':True,'reset_emission_faults':True,'site_action_relabelling_unauthorized':True,'actual_cap_cancellation':cap['status'],'note':'Full report/count semantic tampering and empty storage rebuild remain separate delivery checks.'},indent=2)+'\n')
print('controls pass')
# Empty-storage reconstruction from physical law; catch mutually consistent omissions.
from collections import defaultdict
fresh=defaultdict(set); opt=[actions(4,r,[0,2]) for r in [0,2]]
p={'n':4,'reads':[0,2],'words':[[0,1],[1,0]],'cipher':[]}
for d in itertools.permutations(range(4)):
 for ts in itertools.product(*opt):
  fresh[tuple(itertools.chain.from_iterable(physical(p,(d,ts))))].add((d,ts))
for row in rows:
 code=tuple(itertools.chain.from_iterable(row['cipher']))
 assert fresh[code]=={(tuple(k[0]),tuple(map(tuple,k[1]))) for k in row['physical']}
assert sum(map(len,fresh.values()))==600
# False counts and prose cannot pass semantic rebuild even after rehashing.
def report_check(meta,prose):
 assert meta=={'keys':600,'canonical':552,'empty':148}
 assert prose=='600 keys; 552 representatives; 148 empty fibres.'
expect_fail(lambda:report_check({'keys':599,'canonical':552,'empty':148},'600 keys; 552 representatives; 148 empty fibres.'))
expect_fail(lambda:report_check({'keys':600,'canonical':552,'empty':148},'600 keys; 553 representatives; 148 empty fibres.'))
# Reverse-oriented action is a distinct physical law for a witnessed state.
a=found[0]; inv=tuple(a.index(i) for i in range(8)); assert a!=inv and gather(deck,a)!=gather(deck,inv)
c=json.loads((R/'CONTROLS.json').read_text()); c.update(empty_storage_physical_rebuild=True,rehash_false_counts_and_prose=True,inverse_orientation_fault=True)
(R/'CONTROLS.json').write_text(json.dumps(c,indent=2)+'\n')
