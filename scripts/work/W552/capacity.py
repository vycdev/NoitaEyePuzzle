"""Upper envelopes for unchanged verse windows. No ciphertext-to-letter match."""
import itertools
from functools import lru_cache
import json
import math
import time
from collections import Counter
from test_screen import L, LANG, OUT, eye, c
from screen import book

N = L[0]
T = sum(L)


def matched(a):
    # Assigning a 1 to a double buys one extra seat. Once all 1s
    # are placed, sorted matching maximizes sum of minima.
    ds = sorted(f for f,d in a if d)
    rest = sorted(f for f,d in a if not d)
    seats = sorted(min(5,(f+2)//3) for f,d in a)
    k = seats.count(1)
    return max(k+x+sum(map(min,seats[k:],sorted(ds[x:]+rest[k-x:])))
               for x in range(max(0,k-len(rest)),min(len(ds),k)+1))


@lru_cache(None)
def cost_mask(k,n,total,stride):
    return ((1<<(total-n+1))-1)*sum(1<<(stride*j) for j in range(5*k+1))


def packet(a,n=N,total=T):
    # Bit (s*stride+y) denotes s usable signs for y required extra letters.
    # Mask after each step; each increment costs <= total. Skip free baseline.
    stride = 2*total+1
    mask = cost_mask(len(a),n,total,stride)
    bits = 1
    base = 0
    for f,d in a:
        low = 1+d
        base += low
        v = bits
        for sign in range(low+1,min(5,f)+1):
            cost = max(0,3*total*(sign-1)//n+1-f)
            if cost<=total-n:
                v |= bits<<((sign-low)*stride+cost)
        bits = v&mask
    return base+(bits.bit_length()-1)//stride


def compact(a,n=N,total=T):
    # Necessary cost of s increments over the free baseline.
    # Only letters capable of using a first increment can contribute.
    low = sum(1+d for f,d in a)
    credit = sum(max(0,f-d*(3*total//n)) for f,d in a if f>1+d)
    return low+((total-n+credit)*n-1)//(3*total)


def brute():
    tests = 0
    for k in (1,2,3):
        for a in itertools.product([(f,d) for f in range(1,7) for d in range(1+int(f>=2))],repeat=k):
            n = sum(f for f,d in a)
            total = n+6
            m = max(sum(min(f,max(s,1+d)) for (f,d),s in zip(a,b))
                    for b in itertools.permutations([(f+2)//3 for f,d in a]))
            p = 0
            for cuts in itertools.combinations_with_replacement(range(7),k-1):
                bounds = (0,)+cuts+(6,)
                p = max(p,sum(min(f,5,max(1+d,math.ceil(n*(f+y-x)/(3*total))))
                              for (f,d),x,y in zip(a,bounds,bounds[1:])))
            assert matched(a)==m and packet(a,n,total)==p
            tests += 1
    return tests


def scan(text):
    high = [0]*3
    starts = [None]*3
    solves = [0]*3
    for i in range(len(text)-N+1):
        word = text[i:i+N]
        freq = Counter(word)
        a = [(f,int(c+c in word)) for c,f in freq.items()]
        scaled = sum(max(1+d,min(5,(f+2)//3)) for f,d in a)
        m_upper = sum(min(5,(f+2)//3)+d for f,d in a)
        p_upper = compact(a)
        for j,u in enumerate([scaled,m_upper,p_upper]):
            if u<=high[j]:
                continue
            solves[j] += 1
            v = (scaled if j==0 else matched(a) if j==1 else packet(a))
            assert v<=u
            if v>high[j]:
                high[j],starts[j] = v,i
    return dict(windows=len(text)-N+1,maxima=high,starts=starts,computed=solves)


def main():
    start = time.perf_counter()
    result = dict(tiny=brute(),required=len(set(eye()[0])))
    for lang in LANG:
        texts = book(lang)[0]
        assert texts[16:]==c.read_book(lang)[0]
        result[lang] = [scan(t) for t in texts]
        for group in (result[lang][:30],result[lang][30:]):
            print(lang,sum(r['windows'] for r in group),list(map(max,zip(*(r['maxima'] for r in group)))),flush=True)
    result['seconds'] = time.perf_counter()-start
    (OUT/'capacity.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
