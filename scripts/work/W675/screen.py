"""Known-key per-letter Eye trials. Run with python3 -B from repo root."""
import hashlib
import itertools
import json
import sys
import time
from collections import Counter
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts'))
import noita_native_rng as nolla
import class_xgak

OUT = ROOT / 'results/work/W675'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LENS = [99,103,118,102,137,124,119,120,114]
P, G, B, H = 2147483647, 16807, 234899046, 278659395
I = bytes(range(83))
DEAL = bytes(map(int, """70 16 0 74 30 13 49 12 78 60 56 45 11 67 2 62 51
79 40 72 65 47 8 44 35 43 32 14 73 15 19 26 46 28 1 17 38 21 25 53
29 81 23 57 18 24 69 75 55 48 42 59 82 64 66 22 6 9 71 61 31 58 7
52 37 39 3 68 5 54 4 20 10 41 50 80 36 76 63 34 27 77 33""".split()))
FRAMES = ('skip','include','swap','cut')
SCHEDULES = ['continue'] + [f'{b}.{mode}.{offset}' for b in 'BH'
                            for mode in ('add','advance','x','y') for offset in range(2)]
LETTERS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
BOOKS = [s for letters in (LETTERS,LETTERS+'ÅÄÖ') for s in (letters+' ',' '+letters)]
CAP = 100000

def sha(data):
    return hashlib.sha256(data).hexdigest()

def save(name, value):
    path = OUT/(name+'.json')
    raw = json.dumps(value, indent=1, ensure_ascii=False).encode()+b'\n'
    assert len(raw) < 1048576
    path.write_bytes(raw)

def fy(s, source=I):
    a = bytearray(source)
    for i in range(len(a)-1, 0, -1):
        s = s*G % P
        j = (i*s+P//2)//P
        a[i],a[j] = a[j],a[i]
    return bytes(a),s

D, end = fy(B)
assert (D,end) == (DEAL,H)

def seed(schedule, t, state):
    if schedule == 'continue':
        return state
    letter,mode,offset = schedule.split('.')
    b = B if letter == 'B' else H
    k = t+int(offset)
    if mode == 'advance':
        return b*pow(G,k,P)%P
    if mode == 'add':
        return b+k
    return nolla.seed_state(b,k,0) if mode=='x' else nolla.seed_state(b,0,k)

def rows(schedule, sources):
    s = H
    for t,source in enumerate(sources):
        s = seed(schedule,t,s)
        assert 0 < s < P
        q,s = fy(s,source)
        yield q

def swap(q,x,y):
    r = bytearray(q)
    r[x],r[y] = q[y],q[x]
    return bytes(r)

def inverse(q):
    r = bytearray(len(q))
    for j,k in enumerate(q):
        r[k] = j
    return bytes(r)

def frame(d,f,c):
    if f=='swap':
        return swap(d,0,d.index(c))
    if f=='cut':
        i = d.index(c)
        return d[i:]+d[:i]
    return d

def primary():
    for schedule in SCHEDULES:
        qs = list(rows(schedule,[I]*32))
        distinct = list(rows(schedule,[I[1:]]+[I]*30))
        tails = list(rows(schedule,[I[:a]+I[a+1:] for a in range(1,31)]))
        for book in BOOKS:
            n = len(book)
            def bank(kind,actions,read=None):
                key = (schedule, book, kind)
                if read is None:
                    read = [q[0] for q in actions]
                return key,bytes(read[:n]),tuple(actions[:n])
            yield bank('raw',qs)
            for name,r in zip(('rank0','rank1','rankD','rankNext'),(I,I[1:],D,qs[n])):
                yield bank(name,qs,r)
            for name,sites,source in [('held',I[1:],qs),('distinct',distinct[0],distinct[1:])]:
                yield bank(name,[swap(q,0,q.index(r)) for q,r in zip(source,sites)])
            yield bank('tail',[bytes([r])+q for r,q in enumerate(tails,1)])
            groups = {'mod3':[a%3 for a in range(n)],'thirds':[3*a//n for a in range(n)]}
            for tag,g in class_xgak.PARTITIONS.items():
                groups[tag] = class_xgak.class_map(book,g[:2]+[g[2]+' ÅÄÖ'])
            for tag,group in groups.items():
                yield bank(tag,[qs[c] for c in group],qs[3])
            for half in (False,True):
                actions = [swap(qs[0],x,y) if z<41 or not half else qs[0]
                           for x,y,z,*_ in qs[2:]]
                yield bank('nearHalf' if half else 'nearAll',actions,qs[1])

def compile_bank(read, actions):
    at = [[] for _ in I]
    for a,(r,q) in enumerate(zip(read,actions)):
        at[r].append((a,inverse(q)+bytes(256-len(q))))
    return at

class Trial(NamedTuple):
    depth: int
    nodes: int
    forks: int
    extra: int
    paths: list
    capped: bool

def walk(at, start, ct, cap=CAP):
    # pos[label] -> slot. Gather q moves old slot r to q^-1[r].
    todo = [(0,inverse(start),b'')]
    best = nodes = forks = extra = 0
    paths = []
    while todo:
        depth,pos,path = todo.pop()
        best = max(best,depth)
        if depth==len(ct):
            paths.append(path)
            continue
        if nodes>=cap:
            return Trial(best,nodes,forks,extra,paths,True)
        nodes += 1
        choices = at[pos[ct[depth]]]
        if len(choices)>1:
            forks += 1
            extra += len(choices)-1
        for a,tr in choices:
            todo.append((depth+1,pos.translate(tr),path+bytes([a])))
    return Trial(best,nodes,forks,extra,sorted(paths),False)

def emit(read,actions,d,pt):
    out = bytearray()
    for a in pt:
        out.append(d[read[a]])
        d = bytes(d[j] for j in actions[a])
    return bytes(out)

def tiny():
    # Exhaustive short strings, deliberately noninjective emissions.
    total = collided = pruned = 0
    for read in ([1,1,2],[0,0,0],[1,3,2]):
        qs = [bytes(q) for q in ([1,2,3,0],[3,1,0,2],[2,1,3,0])]
        at = compile_bank(read,qs)
        d = bytes([3,1,2,0])
        legal = {}
        for pt in itertools.product(range(3),repeat=5):
            legal.setdefault(emit(read,qs,d,pt),[]).append(bytes(pt))
        for ct in itertools.product(range(4),repeat=5):
            trial = walk(at,d,ct)
            assert not trial.capped and trial.paths==legal.get(bytes(ct),[])
            total += 1
            collided += len(trial.paths)>1
            pruned += bool(trial.forks and len(trial.paths)==1)
        assert walk(at,d,next(iter(legal)),1).capped
    assert collided and pruned
    return dict(cases=total, multiple=collided, local_fork_unique=pruned, cap_checks=3)

def controls(factory):
    checks = Counter()
    for key,read,actions in factory():
        schedule,book,kind = key
        n = len(book)
        assert len(read)==len(actions)==n
        assert all(bytes(sorted(q))==I for q in actions)
        at = compile_bank(read,actions)
        for f,d in itertools.product(FRAMES,(D,I)):
            c = D[74+checks['planted']%9]
            start = frame(d,f,c)
            if f in ('swap','cut'):
                assert start[0]==c
            pt = bytes((7*i+i//n)%n for i in range(99-(f!='include')))
            ct = emit(read,actions,start,pt)
            got = walk(at,start,ct)
            assert pt in got.paths and not got.capped
            assert all(emit(read,actions,start,v)==ct for v in got.paths)
            checks['planted']+=1
            checks['replayed_paths']+=len(got.paths)
            checks['ambiguous']+=len(got.paths)>1
            if len(set(read))==n:
                assert len(got.paths)==1
                obj = dict(deck=list(start),read=list(read),classes=list(range(n)),shuffles=actions)
                assert class_xgak.decode(obj,ct)==list(pt)
                checks['class_oracle']+=1
            bad = next(r for r in I if r not in read)
            no = walk(at,start,bytes([start[bad]])+ct[1:])
            assert not no.capped and not no.paths and no.depth==0
            checks['bad_first']+=1
    return checks

def messages():
    raw = (ROOT/'data/derived/messages.json').read_bytes()
    obj = json.loads(raw)['messages']
    data = [bytes(obj[n]['values']) for n in NAMES]
    assert list(map(len,data))==LENS and bytes(x[0] for x in data)==D[74:]
    assert all(x[1:3]==bytes([66,5]) and max(x)<83 for x in data)
    return data,sha(raw)

def record(h,key,r,qs):
    h.update(json.dumps(key,separators=(',',':')).encode()+b'\n'+r+b''.join(qs))

def tally(h,trial):
    h.update(repr(tuple(trial)).encode()+b'\n')

def run(factory,stage):
    t = time.perf_counter()
    tests = dict(tiny=tiny(), planted=controls(factory))
    print(tests,flush=True)
    tested = time.perf_counter()
    data,data_sha = messages()
    bh,th = hashlib.sha256(),hashlib.sha256()
    stats = {}
    distinct = set()
    named = set()
    exemplar = {}
    complete = []
    for key,r,qs in factory():
        sched,book,kind = key
        record(bh,key,r,qs)
        un = [bytes([x])+q for x,q in zip(r,qs)]
        distinct.add(sha(b''.join(sorted(un))))
        named.add(sha(b''.join(v for c,v in sorted(zip(book,un)))))
        at = compile_bank(r,qs)
        for dk,d in (('D',D),('I',I)):
            for f in FRAMES:
                desc = [*key,dk,f]
                group = ['all','kind/'+kind,'frame/'+f,'deck/'+dk,'rows/'+sched,
                         'size/'+str(len(book))]
                if sched=='continue' and kind=='raw' and dk=='D' and f=='skip':
                    group += ['prediction/'+str(len(book))]
                depths = []
                for i,msg in enumerate(data):
                    ct = msg[f!='include':]
                    start = frame(d,f,msg[0])
                    trial = walk(at,start,ct)
                    tally(th,trial)
                    dep,nodes,forks,extra,paths,capped = trial
                    depths.append(dep)
                    for a in group:
                        v = stats.setdefault(a,Counter())
                        v['trials']+=1
                        v['nodes']+=nodes
                        v['forks']+=forks
                        v['extra']+=extra
                        v['ambiguous_trial']+=bool(forks)
                        v['full']+=bool(paths)
                        v['multiple']+=len(paths)>1
                        v['capped']+=capped
                        v['depth_'+str(dep)]+=1
                        if dep>v['max'] or a not in exemplar:
                            v['max']=dep
                            exemplar[a]=desc+[NAMES[i]]
                    for pt in paths:
                        assert emit(r,qs,start,pt)==ct
                        assert f=='include' or msg[0]==D[74+i]
                        full = [desc,NAMES[i],''.join(book[a] for a in pt)]
                        print(full,flush=True)
                        complete.append(full)
                for a in group:
                    stats[a]['settings']+=1
                    stats[a]['joint_max']=max(stats[a]['joint_max'],min(depths))
    out = dict(data_sha=data_sha,keys_sha=bh.hexdigest(),trials_sha=th.hexdigest(),
               distinct_unlabelled_banks=len(distinct),distinct_named_banks=len(named),
               checks=tests,stats=stats,first_max=exemplar,complete=complete,
               seconds_controls=tested-t,seconds_screen=time.perf_counter()-tested)
    save(stage,out)
    print(out['stats']['all'],out['first_max']['all'],out['seconds_screen'])

if __name__=='__main__':
    run(primary,'primary')
