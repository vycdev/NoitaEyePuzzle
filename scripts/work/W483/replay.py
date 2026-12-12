"""Cross-first replay of ownership-first C++ enumeration."""
from collections import Counter, defaultdict
from itertools import product, combinations_with_replacement
from pathlib import Path
from subprocess import run
from time import monotonic
import json
from blocks import physical
from screen import A, B, OUT, inputs, pattern, tags
from words import WORDS, OFFSET, extract

BIN = Path('generated/work_W483/enumerate')
COMMON = set(A)&set(B)


def chart(v, text):
    return len(set(zip(text,v))) == len(set(v))


def evaluate(v):
    assert chart(v,A+B)
    same = set(zip(A,v[:13]))
    bound = sum(e in same for e in zip(B,v[13:]))
    if bound < 4:
        return None
    cap = max(Counter([x for x,y in set(zip(A+B,v))]).values())
    cyc, common = [],[]
    for restart in [False,True]:
        possible = set(range(1,6))
        ok = True
        for c in set(A+B):
            seen = pattern([y for x,y in zip(A+B,v) if x==c])
            seq = list(range(A.count(c)))+list(range(B.count(c))) if restart else range(len(seen))
            opts = {p for p in range(1,6) if pattern(i%p for i in seq)==seen}
            possible &= opts
            ok &= bool(opts)
        cyc.append(int(ok))
        common.append(sum(2**(p-1) for p in possible))
    return (bound,cap,*cyc,*common)


def replay(v):
    # For each possible warning triplet, group starts of each cue word
    # according to the SET of warning cells it would predict.
    index = defaultdict(list)
    for k,w in enumerate(WORDS[:3]):
        for s in range(1+OFFSET[k],len(v)-31+OFFSET[k]+1):
            for x,y in zip(w,v[s:s+len(w)]):
                index[x,y].append((k,s))
    found = {}
    for u,b,c in combinations_with_replacement(range(len(v)-31),3):
        right = (u+14,b+18,c+23)
        w = extract(v,right,3)
        if not chart(w,B):
            continue
        masks = [defaultdict(int) for _ in range(3)]
        for t,(x,y) in enumerate(zip(B,w)):
            if x in COMMON:
                for k,s in index[x,y]:
                    if s <= 1+u+OFFSET[k]:
                        masks[k][s] |= 1<<t
        groups = []
        for k,m in enumerate(masks):
            d = defaultdict(list)
            for s,val in m.items():
                d[val].append(s)
            d[0] = None
            groups.append(d)
        for h,i,j in product(*groups):
            mask = h|i|j
            if bin(mask).count('1')<4:
                continue
            choices = []
            for k,val in enumerate((h,i,j)):
                if val == 0 and groups[k][0] is None:
                    groups[k][0] = [s for s in range(1+OFFSET[k],u+2+OFFSET[k]) if s not in masks[k]]
                choices.append(groups[k][val])
            for a0,a1,a2 in product(*choices):
                if a1<a0+5 or a2<a1+3:
                    continue
                starts = (a0,a1,a2)+right
                both = extract(v,starts,0)
                if chart(both,A+B):
                    grade = evaluate(both)
                    assert grade and grade[0]==bin(mask).count('1')
                    found[starts] = grade
    return found


def controls():
    out = {}
    for mode in ('plain','continuous','restart'):
        out[mode] = [66]+list(pattern(tags(A,mode)))
    z = list(range(31))
    for j in (1,2,7,10):
        z[13+j] = A.index(B[j])
    z[11] = z[6]  # O has non-cyclic A,B,B pattern
    out['free'] = [66]+z
    out['broken'] = [66]+z[:14]+[82]+z[15:]
    return out


def describe(rows):
    if not rows:
        return dict(count=0)
    return dict(count=len(rows), bound=Counter(g[0] for s,g in rows),
                capacity=Counter(g[1] for s,g in rows),
                min_gap=min(s[5]-s[0]-22 for s,g in rows),
                min_max_gap=min(max(s[k+1]-s[k]-len(WORDS[k]) for k in range(5)) for s,g in rows))


def main():
    start = monotonic()
    data,_ = inputs()
    test = controls()
    stream = ''.join(n+' '+' '.join(map(str,v))+'\n' for n,v in {**test,**data}.items())
    proc = run([str(BIN)],input=stream,text=True,capture_output=True,check=True)
    native = monotonic()-start
    observed = defaultdict(dict)
    for row in proc.stdout.splitlines():
        name,*values = row.split()
        record = tuple(map(int,values))
        assert record[:6] not in observed[name]
        observed[name][record[:6]] = record[6:]
    for n,v in test.items():
        assert observed[n] == replay(v)
        assert bool(observed[n]) == (n!='broken')
    assert list(observed['free'].values())[0][2:4] == (0,0)
    bodies,seams = physical()
    assert data == bodies
    result = {}
    rows = []
    for n,v in bodies.items():
        found = replay(v)
        assert found == observed[n]
        rows.extend(found.items())
        result[n] = dict(free=describe(found.items()),cyclic=describe([(s,g) for s,g in found.items() if g[2]]),
                         opening=sum(s[0]==1 for s in found),warning_seam=sum(s[3] in seams[n] for s in found))
        print(n,result[n],flush=True)
    result['all'] = dict(free=describe(rows),continuous=describe([(s,g) for s,g in rows if g[2]]),
                         restart=describe([(s,g) for s,g in rows if g[3]]),
                         common=sum(bool(g[4] or g[5]) for s,g in rows))
    result['native_seconds'] = native
    result['total_seconds'] = monotonic()-start
    print(result['all'],result['total_seconds'])
    (OUT/'cycles.json').write_text(json.dumps(result,indent=2)+'\n')
    (OUT/'cycles.tsv').write_text('panel HAHMO VOI SANOA THIS SEEMS DANGEROUS bound capacity continuous restart common_cont_mask common_restart_mask\n'.replace(' ','\t')+
        ''.join(line.replace(' ','\t')+'\n' for line in proc.stdout.splitlines() if line.split()[0] in data))


if __name__ == '__main__':
    main()
