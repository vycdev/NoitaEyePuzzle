"""Lossless first-fault index. No bodies or solver output, only slot contradictions."""
from independent import digits, Reference
from model import *
import time


def main():
    begin=time.perf_counter()
    runs=json.loads((OUT/'literal.json').read_text())
    faults={}
    registry={}
    maximum=[]
    targets=digits()
    for c in cells():
        ref=Reference(c)
        seq=[list(ref.y(w)) for w in targets]
        row=[]
        stream=bytearray()
        # Loop by partial-program legality. Key names with identical active slots
        # and bits have identical first contradictions despite different texts.
        cache={}
        for lang,w,a in it.product(ALPHA,KEYWORDS,range(82)):
            key=literal(lang,w,a)
            code=tuple(sorted(key.values()))
            if code not in cache:
                values=[]
                lookup=dict(code)
                for panel in seq:
                    h=()
                    for i,y in enumerate(panel):
                        r=ref.rank(y,h)
                        if r not in lookup:
                            values.extend((i,r))
                            break
                        h=(*h,lookup[r])[-c.width:]
                    else:raise ValueError('Unexpected complete panel')
                cache[code]=bytes(values)
            pattern=cache[code]
            stream.extend(pattern)
            row.append(registry.setdefault(pattern,len(registry)))
            for p,k in enumerate(pattern[::2]):
                if k==9:
                    s,r=ref.literal(targets[p],ALPHA[lang],w,a)
                    maximum.append([c.name,PANELS[p],lang,w,a,s,r])
        check=runs['records'][c.name]
        assert len(cache)==check['distinct_slot_bit_maps']
        assert sha(stream)==check['first_fault_sha']
        faults[c.name]=row
    print(len(registry),maximum)
    save('faults.json',dict(signatures=[list(s) for s in registry],programs=faults,
                            longest=maximum,seconds=time.perf_counter()-begin))


if __name__=='__main__':main()
