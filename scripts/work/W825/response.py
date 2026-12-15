"""Common factor check including known differing reads."""
from collections import Counter
import ctypes as C
from functools import lru_cache
import resource, subprocess
from local825 import TMP,HERE
from complete825 import candidates,solve,make,shared
from screen import save
from data815 import CELLS,EDGES,stream
from packets import Case,SEED
from run import Timer


def build():
    subprocess.run(['clang++','-std=c++17','-O3','-Wall','-shared','-fPIC',
        HERE/'response.cpp','-o',TMP/'response.so'],check=True)
    lib = C.CDLL(str(TMP/'response.so'))
    f = lib.possible
    f.argtypes = [C.POINTER(C.c_int)]*2+[C.c_int]*3
    @lru_cache(None)
    def check(center,words,p,n):
        assert len(center)==11 and all(len(w)==11 for w in words)
        assert 6<=p<=9 and 1<=len(words)<=3
        return bool(f((C.c_int*11)(*center),(C.c_int*(11*len(words)))(*sum(words,())),len(words),p,n))
    return check


def controls(check):
    count=0
    for cell in CELLS:
        for i in range(25):
            case = Case(*cell,i,f'{SEED}/responses')
            g = stream(*case.args,'prefix')
            p = 6+i%4
            actions = [f(list(range(83))) for f in case.key['U']]
            roles = g.sample(actions,4)
            names = g.sample(range(83),p+4)
            rows = [tuple(u.index(x) for x in names[:p]+[names[k+p]]) for k,u in enumerate(roles)]
            tail = g.sample(sorted(set(range(83)).difference(*map(set,rows))),10-p)
            center = rows[0]+tuple(tail)
            for n in (25,83):
                words = tuple(tuple(x if x<n else -1 for x in (*q,*tail)) for q in rows[1:])
                assert check(center,words,p,n)
            count+=1
    return count


def run():
    t = Timer()
    check = build()
    chk = controls(check)
    rows,patterns,f = candidates()
    # Enumerate even cases rejected by local(), via identity of the
    # joint choice counts with the independent reverse-order enumeration.
    import complete825, json
    from local825 import OUT
    old = complete825.local
    complete825.local = lambda *a: ()
    _,all_tuples,centers,table,_ = solve(rows,patterns,f)
    complete825.local = old
    successes,tuples,_,_,allow = solve(rows,patterns,f)
    known = {p for p in successes if any(make(rows,p,q,centers,table,allow) for q in tuples(p))}
    assert len(known)==10
    earlier = json.loads((OUT/'factor.json').read_text())['counts']
    stats = []
    n = len(set(rows[0][11:]))
    for key,(total,before) in zip(patterns,earlier):
        marks = [5+(m&15).bit_length() for m in key[:3]]
        by = [[i+1 for i,a in enumerate(marks) if a==p] for p in sorted(set(marks))]
        for grp in by:
            for a in grp:
                for b in grp:
                    if a<b:
                        assert key[EDGES.index((a,b))] & (1<<(marks[a-1]-6))
        def valid(q):
            flags = []
            for grp in by:
                args = (centers[q[0]],tuple(table[r][0][q[r]] for r in grp),marks[grp[0]-1],n)
                flags.append(check(*args))
                assert (shared(*args) is not None)==flags[-1]
            return all(flags)
        counts = Counter(valid(q) for q in all_tuples(key))
        assert sum(counts.values())==total and counts[True]<=before
        assert key not in known or counts[True]
        stats.append([total,counts[True]])
    data=dict(controls=chk,retained=sum(y>0 for x,y in stats),counts=stats,verified=len(known),timing=t.end())
    if (OUT/'response.json').exists():
        assert json.loads((OUT/'response.json').read_text())['counts']==stats
    data['python_replay'] = sum(x for x,y in stats)
    save('response',data)
    print(data)


if __name__=='__main__':
    resource.setrlimit(resource.RLIMIT_CPU,(115,119))
    run()
