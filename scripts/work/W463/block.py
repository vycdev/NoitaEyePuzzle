"""One arbitrary contiguous defect per window. Compile XOR compatibility to lookup tables."""
from check_slips import maps
from replay import *
from operator import xor
from functools import reduce
from itertools import combinations
from time import process_time

def indices(v):
    while v:
        yield (v&-v).bit_length()-1
        v &= v-1


def menu(n,rule):
    if rule=='error':
        return sorted({0,(1<<n)-2}|{1<<j for j in range(1,n)})
    if rule=='slip':
        return [0]+[(1<<n)-(1<<j) for j in range(1,n)]
    return [0]+[(1<<b)-(1<<a) for a,b in combinations(range(1,n+1),2)]


def compile_bank(words,rule,adj):
    order = sorted(words,key=lambda j:(-len(words[j]),j if adj else -j))
    piv = {}
    checks = []
    options = []
    pos = 0
    for j in order:
        w = words[j]
        defects = []
        for i in range(1,len(w)):
            v = w[i]^w[i-1 if adj else 0]
            z = 1<<(pos+i)
            while v:
                key = 1<<(v.bit_length()-1) if adj else v&-v
                if key not in piv:
                    piv[key] = v,z
                    break
                x,y = piv[key]
                v ^= x
                z ^= y
            else:
                defects.append(z)
        checks.append(defects)
        options.append([((x^(x<<1))&((1<<len(w))-1) if adj else x)<<pos for x in menu(len(w),rule)])
        pos+=len(w)
    expression = {}
    for key in sorted(piv,reverse=not adj):
        a,b = piv[key]
        expression[key] = reduce(xor,(expression.get(1<<j,0) for j in indices(a^key)),b)
    # Encode all dependent RHSs below the colour bits in one Python integer.
    vectors = [0]*pos
    k = 0
    for chunk in checks:
        for r in chunk:
            for i in indices(r):
                vectors[i] |= 1<<k
            k+=1
    for key,r in expression.items():
        for i in indices(r):
            vectors[i] |= key<<k
    stages = []
    off = 0
    for chunk,bank in zip(checks,options):
        width = len(chunk)
        mask = (1<<width)-1
        lookup = defaultdict(list)
        for option in bank:
            state = reduce(xor,(vectors[i] for i in indices(option)),0)>>off
            lookup[state&mask].append(state>>width)
        stages.append((width,mask,lookup))
        off+=width
    return stages,len(piv)


def run(words,rule,adj,m,limit=900):
    start = process_time()
    stages,rank = compile_bank(words,rule,adj)
    seen = [0]*(len(stages)+1)
    hist = Counter()
    leaves = set() if m==8 else None
    def visit(i,state):
        seen[i]+=1
        if not seen[i]%100000:
            assert process_time()-start<limit
        if i==len(stages):
            if leaves is not None:
                leaves.add(state)
            n = bin(state).count('1')
            hist[min(n,m-n)]+=1
            return
        width,mask,lookup = stages[i]
        options = lookup.get(state&mask)
        if options:
            state >>= width
            for tail in options:
                visit(i+1,state^tail)
    visit(0,0)
    assert process_time()-start<limit
    return dict(order='adjacent' if adj else 'star',rank=rank,hist=hist,nodes=seen),leaves


def tiny():
    rng = Random(46309)
    for _ in range(24):
        words = {j:[(1<<rng.randrange(8))^(1<<rng.randrange(8)) for i in range(rng.randrange(2,9))]
                 for j in range(rng.randrange(2,8))}
        def norm(v):
            seqs = [[bin(r&v).count('1')%2 for r in w] for w in words.values()]
            if any(sum(a!=b for a,b in zip(s,s[1:]))>2 for s in seqs):
                return None
            return tuple(tuple(x^s[0] for x in s) for s in seqs)
        expected = set(map(norm,range(256)))-{None}
        for adj in (False,True):
            rep,leaves = run(words,'block',adj,8)
            assert len(leaves)==len(expected)==sum(rep['hist'].values())
            assert set(map(norm,leaves))==expected


if __name__=='__main__':
    tiny()
    words = maps()
    refs = json.loads((out/'slips.json').read_text())
    reports = []
    for adj in (False,True):
        for rule in ('slip','error','block'):
            start = process_time()
            r,_ = run(words,rule,adj,78)
            assert r['rank']==77
            print(adj,rule,r,process_time()-start,flush=True)
            if rule!='block':
                assert {str(k):v for k,v in r['hist'].items()}==refs[rule]['minority']
            else:
                reports.append(r)
    assert reports[0]['hist']==reports[1]['hist']
    (out/'block.json').write_text(json.dumps(reports,indent=1)+'\n')
