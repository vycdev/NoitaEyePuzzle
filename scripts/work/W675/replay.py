"""Reconstruct raw actions by jump-ahead + reverse swaps, decode physical decks."""
import csv
import hashlib
import itertools
import json
from pathlib import Path
import sys
import time

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts'))
from noita_native_rng import seed_state

OUT = ROOT/'results/work/W675'
M = (1<<31)-1
S = 234899046
J = lambda k: pow(16807,k,M)
T = S*J(82)%M
assert T==278659395
X = list(range(83))

def shuffled(s,source=X):
    # Reverse the swap sequence on the inverse list, starting with i=1.
    inv = list(range(len(source)))
    for i in range(1,len(inv)):
        u = s*J(len(inv)-i)%M
        k,remainder = divmod(i*u,M)
        k += 2*remainder>M
        inv[k],inv[i] = inv[i],inv[k]
    return [v for _,v in sorted(zip(inv,source))]

D = shuffled(S)

def inputs():
    path = ROOT/'data/derived/trigrams.csv'
    obj = {}
    with path.open(newline='') as f:
        for row in csv.DictReader(f):
            v = obj.setdefault(row['message'],[])
            assert int(row['index'])==len(v)
            val = int(row['digits_base5'],5)
            assert val==int(row['value'])
            v.append(val)
    names = [name+str(i) for i in range(1,6) for name in ['east','west']][:9]
    data = [obj[name] for name in names]
    assert [r[0] for r in data]==D[-9:]
    js = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    assert all(js[name]['values']==obj[name] for name in names)
    return data,hashlib.sha256(path.read_bytes()).hexdigest()

def schedules():
    yield 'continue',lambda i,draws:T*J(draws)%M
    for b in (S,T):
        for kind in ['add','advance','x','y']:
            for shift in range(2):
                def state(i,draws):
                    k = i+shift
                    if kind=='x':
                        return seed_state(b,k,0)
                    if kind=='y':
                        return seed_state(b,0,k)
                    return (b+k)%M if kind=='add' else b*J(k)%M
                yield ('B' if b==S else 'H')+'.'+kind+'.'+str(shift),state

def fix(q,r):
    return [r if v==q[0] else q[0] if v==r else v for v in q]

def banks():
    for tag,state in schedules():
        full = [shuffled(state(i,i*82)) for i in range(32)]
        readers = shuffled(state(0,0),X[1:])
        used = [fix(shuffled(state(i+1,81+82*i)),readers[i]) for i in range(30)]
        held = [fix(full[i],i+1) for i in range(30)]
        tails = [[i+1]+shuffled(state(i,81*i),[v for v in X if v!=i+1]) for i in range(30)]
        for letters in ['ABCDEFGHIJKLMNOPQRSTUVWXYZ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ']:
            for book in [letters+' ',' '+letters]:
                a = len(book)
                def put(name,actions,read=None):
                    slots = read if read is not None else [q[0] for q in actions]
                    return [tag,book,name],slots[:a],actions[:a]
                yield put('raw',full)
                yield put('rank0',full,X)
                yield put('rank1',full,X[1:])
                yield put('rankD',full,D)
                yield put('rankNext',full,full[a])
                yield put('held',held)
                yield put('distinct',used)
                yield put('tail',tails)
                yield put('mod3',full[:3]*(a//3),full[3])
                yield put('thirds',[row for row in full[:3] for _ in range(a//3)],full[3])
                for name,group2 in [('Q_green','ABDEFHJLNOPQ'),('Q_blue','ABDEFHJLNOP')]:
                    yield put(name,[full[0 if c in 'MGICRTK' else 1 if c in group2 else 2]
                                    for c in book],full[3])
                for partial in (False,True):
                    actions = []
                    for row in full[2:2+a]:
                        x,y = row[:2]
                        tr = {} if partial and row[2]>=41 else {x:y,y:x}
                        actions.append([full[0][tr.get(i,i)] for i in X])
                    yield put('nearHalf' if partial else 'nearAll',actions,full[1])

def reset(deck,f,ct):
    d = list(deck)
    if f=='include':
        return d,ct
    index = d.index(ct[0])
    if f=='swap':
        d[index] = d[0]
        d[0] = ct[0]
    elif f=='cut':
        d = [deck[(index+j)%83] for j in X]
    return d,ct[1:]

def decode(read,actions,deck,ct):
    # Breadth first, direct comparison at every physical site.
    states = [(deck,b'')]
    nodes = forks = extra = 0
    for i,c in enumerate(ct):
        next_states = []
        for d,u in states:
            nodes += 1
            possible = [a for a,r in enumerate(read) if d[r]==c]
            if len(possible)>1:
                extra += len(possible)-1
                forks += 1
            for a in possible:
                next_states.append(([d[k] for k in actions[a]],u+bytes([a])))
        if not next_states:
            return (i,nodes,forks,extra,[],False)
        states = next_states
    return (len(ct),nodes,forks,extra,sorted(u for _,u in states),False)

def replay(factory,stage):
    t = time.perf_counter()
    for b,x,y,val in [(1,0,0,275022572),(1,100,100,234958562),(12345,42,-7,1174086813),
                      (987654321,1000,-1000,1918711439),(1,159,4,2028909396),
                      (1,7680,14336,225594700),(123456789,0,0,487650050),
                      (123456789,7680,14336,526979861)]:
        assert seed_state(b,x,y)==val
    data,digest = inputs()
    against = json.loads((OUT/(stage+'.json')).read_text())
    bank_hash = hashlib.sha256()
    trial_hash = hashlib.sha256()
    total = checks = 0
    witness = {}
    for key,r,qs in factory():
        bank_hash.update(json.dumps(key,separators=(',',':')).encode()+b'\n')
        bank_hash.update(bytes(r))
        for q in qs:
            bank_hash.update(bytes(q))
        if key[0]=='continue' and key[-1]=='raw':
            witness[len(r)] = dict(read=r,D_emits=[D[x] for x in r],slot66=D.index(66))
        if key[0]=='continue':
            # Exercise all later transitions on a synthetic single path.
            path = bytes(range(len(r)))*4
            output = []
            for j,a in enumerate(path):
                slot = r[a]
                for b in reversed(path[:j]):
                    slot = qs[b][slot]
                output.append(D[slot])
            assert path in decode(r,qs,D,output)[4]
            checks+=1
        for deck,f,msg in itertools.product((D,X),['skip','include','swap','cut'],data):
            d,ct = reset(deck,f,msg)
            res = decode(r,qs,d,ct)
            trial_hash.update(repr(res).encode()+b'\n')
            total+=1
    assert against['keys_sha']==bank_hash.hexdigest()
    assert against['trials_sha']==trial_hash.hexdigest()
    result = dict(csv_sha=digest,keys_sha=bank_hash.hexdigest(),trials_sha=trial_hash.hexdigest(),
                  local_seed_vectors=8,synthetic_backtraces=checks,replayed=total,
                  prediction=witness,seconds=time.perf_counter()-t)
    (OUT/(stage+'_replay.json')).write_text(json.dumps(result,indent=1)+'\n')
    print(result)

if __name__=='__main__':
    replay(banks,'primary')
