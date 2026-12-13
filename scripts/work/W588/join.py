"""Cross-check by window-grouped comparison with tiny all-permutation controls."""
from crib import *
from orders import cuts
from itertools import permutations
import subprocess


def run(rows,ws,e):
    raw = [e]+[str(len(w))+' '+' '.join(w) for w in ws]
    raw += [''.join(chr(40+g) for g in x) for x in rows]
    return list(map(int,subprocess.check_output(['generated/work_W588/join'],
                       input=('\n'.join(raw)+'\n').encode()).split()))


def brute(rows,ws,e):
    result = []
    hits = []
    for w in ws:
        ok = []
        for perm in set(permutations(w)):
            q = ''.join(perm)
            h = len(''.join(perm[:perm.index(e)]))
            for i,y in enumerate(rows):
                for s in range(len(y)-len(q)+1):
                    x = y[s:s+len(q)]
                    if len(set(zip(x,q)))==len(set(x)):
                        ok.append((i,s,x,q,h))
        result.extend([len(ok),len(set((i,s) for i,s,*_ in ok))])
        hits.append(ok)
    for pairs in (PAIRS,JOINS):
        n = joint = shared = 0
        for (i,s,x,a,h),(j,t,y,b,k) in product(*hits):
            if (i,j) not in pairs or (pairs is JOINS and (s+len(a)!=len(rows[i]) or t)):
                continue
            n += 1
            if len(set(zip(x+y,a+b)))==len(set(x+y)):
                joint += 1
                shared += x[h:h+len(e)]==y[k:k+len(e)]
        result.extend([n,joint,shared])
    return result


def main():
    start = perf_counter()
    for r in range(24):
        rng = seed('cross',r)
        e = ['#','EY','EYES'][r%3]
        ws = [['AB','B',e],['B',e,'B']]
        rows = [code(tokens([''.join(ws[i%2])],False)) for i in range(9)]
        rows = [bytes(rng.choices(range(7),k=len(y)+2)) for y in rows]
        q = ''.join(ws[0]+ws[1])
        x = code(tokens([q],False))
        n = len(''.join(ws[0]))
        rows[:2] = [x[:n],x[n:]]
        got = run(rows,ws,e)
        assert got==brute(rows,ws,e) and got[6] and got[9]
    rows,_ = data()
    results = []
    for m in range(8):
        e = cuts(m)[1]
        ws = [[e if w=='EYES' else w for w in words0] for words0 in WORDS]
        got = run(rows,ws,e)
        results.append(got)
        print(m,got,flush=True)
    (OUT/'join.json').write_text(json.dumps(dict(rows=results,seconds=perf_counter()-start),indent=2)+'\n')


if __name__=='__main__':
    main()
