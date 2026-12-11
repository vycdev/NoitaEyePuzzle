"""Branch on allowed complete XOR words and extend a low-pivot linear basis."""
from replay import *
from time import process_time

def maps():
    ret = defaultdict(list)
    for k,row in enumerate(rows):
        for j in events[coords[k]]:
            ret[j].append((int(row['clock']),(1<<int(row['a']))^(1<<int(row['b']))))
    return {j:[v for t,v in sorted(w)] for j,w in ret.items()}


def allowed(n,rule):
    # Normalize first bit to zero, use a star instead of adjacent differences.
    ones = (1<<n)-1
    if rule=='slip':
        return [ones^(ones>>i) for i in range(n)]
    return [0,ones-1]+[1<<i for i in range(1,n)]


def compile_steps(words,rule):
    # Track symbolic RHS as a bitmask of earlier star equations.
    basis = {}
    start = 0
    steps = []
    order = sorted(words,key=lambda j:(-len(words[j]),-j))
    for j in order:
        w = words[j]
        tests = []
        for i,v in enumerate(w[1:],1):
            v ^= w[0]
            rhs = 1<<(start+i)
            while v:
                a = v&-v
                if a not in basis:
                    basis[a] = (v,rhs)
                    break
                x,y = basis[a]
                v ^= x
                rhs ^= y
            else:
                tests.append(rhs)
        bank = defaultdict(list)
        for word in sorted(set(allowed(len(w),rule))):
            signature = tuple(bin((word<<start)&t).count('1')%2 for t in tests)
            bank[signature].append(word<<start)
        steps.append((tests,bank))
        start+=len(w)
    return steps,basis


def count(rule):
    start = process_time()
    words = maps()
    steps,basis = compile_steps(words,rule)
    assert len(basis)==77
    hist = Counter()
    seen = [0]*19
    def visit(i,path):
        seen[i]+=1
        if seen[i]%100000==0:
            assert process_time()-start<600
        if i==len(steps):
            col = 0
            for key in sorted(basis,reverse=True):
                x,y = basis[key]
                if (bin(x&col).count('1')+bin(y&path).count('1'))%2:
                    col |= key
            for w in words.values():
                seq = ''.join(str(bin(v&col).count('1')%2) for v in w)
                if rule=='slip':
                    assert seq.count('01')+seq.count('10')<=1
                else:
                    assert min(seq.count('1'),seq.count('0'))<=1
            n = bin(col).count('1')
            hist[str(min(n,78-n))]+=1
            return
        tests,bank = steps[i]
        required = tuple(bin(path&t).count('1')%2 for t in tests)
        for option in bank.get(required,()):
            visit(i+1,path|option)
    visit(0,0)
    print(rule,seen,hist,process_time()-start,flush=True)
    assert hist==json.loads((out/'slips.json').read_text())[rule]['minority']

if __name__=='__main__':
    count('slip')
    count('error')
