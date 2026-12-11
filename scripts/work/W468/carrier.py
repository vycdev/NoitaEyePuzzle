"""Public-source supplied-key controls on actual 83-label, no-double blocks."""
import re
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter
from trial import MENU, OUT, CHART, KEYS, DIGITS, independent, route, permutation
from pupils import scan


def book(name):
    raw = Path('data/reference_texts/kalevala_'+name+'.txt').read_bytes()
    text = raw.decode('utf-8').split('*** START OF THE PROJECT GUTENBERG EBOOK')[1].split('\n',1)[1]
    text = text.split('*** END OF THE PROJECT GUTENBERG EBOOK')[0]
    clean = re.sub('[^A-ZÅÄÖ]+',' ',text.upper()).strip()
    assert len(clean)>100022
    return sha256(raw).hexdigest(),[CHART.index(v) for v in clean[:100022]]


def first(source,s,n,start):
    mapping,shift = permutation(n,s)
    positions = [None]*(3*n)
    for i,slot in enumerate(mapping):
        positions[slot] = divmod(i,3)
    steps = [(*positions[3*j:3*j+3],offset) for j,offset in enumerate(shift)]
    for i in range(100000):
        prev = start
        for (a,x),(b,y),(c,z),t in steps:
            v = (25*DIGITS[source[i+a]][x]+5*DIGITS[source[i+b]][y]+DIGITS[source[i+c]][z]+t)%125
            if v>82 or v==prev:
                break
            prev = v
        else:
            p = source[i:i+n]
            out = route(p,s,False)
            assert max(out)<83 and all(a!=b for a,b in zip([start]+out,out))
            assert route(out,s,True)==independent(out,s,True)==p
            assert independent(p,s,False)==out and scan(out,s)[0]==0
            return i,out[-1]
    return None,None


def main():
    start = perf_counter()
    result = {}
    for name in ['english_pg5186','finnish_pg7000']:
        pin,source = book(name)
        samples = {}
        for s in MENU:
            n = len(KEYS[s[0]])
            i,last = first(source,s,n,66)
            j = first(source,s,n-1,last)[0] if last is not None else None
            samples[' '.join(s)] = [i,j]
        print(name,sum(i is not None for i,j in samples.values()),sum(j is not None for i,j in samples.values()),flush=True)
        result[name] = dict(sha256=pin,samples=samples)
    seconds = perf_counter()-start
    print(seconds)
    (OUT/'carrier.json').write_text(json.dumps(dict(seconds=seconds,cases=result))+'\n')


if __name__=='__main__':
    main()
