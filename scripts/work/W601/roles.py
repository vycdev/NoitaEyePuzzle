"""Finite permutation tests conditional on the other two roles."""
from itertools import permutations,product
from collections import Counter
import json,time,subprocess,io
from replay import read,out,flag
from compact import packet
from second import emit


def versions(w):
    # Rebuild flags at equal-letter word seams, with either forced padding
    # or unbroken letter parity across that seam.
    for joins in product(*[('',':') if a[-1]==b[0] else ('',) for a,b in zip(w,w[1:])]):
        u = ''.join(z+b for z,b in zip(('',)+joins,w))
        t = flag(u).replace(':','')
        pos = [i for i,c in enumerate(u) if c!=':']
        if sum(c in t[:18] for c in t[18:])>=4:
            yield '',t,pos,18


def partition(row):
    d = {}
    return tuple(d.setdefault(c,len(d)) for c in row[1]),tuple(row[2])


def main():
    start = time.monotonic()
    xs = read()
    ref = 'SEEK THE END TELEPORT YOUR REWARD'.split()
    patterns,indices = [],{}
    cases = {}
    for k,slots in zip('ABC',[[0,1,2],[3],[4,5]]):
        cases[k]=[]
        for words in product(*(sorted(set(permutations(ref[j]))) for j in slots)):
            w = ref[:]
            for j,word in zip(slots,words):
                w[j]=''.join(word)
            group = []
            for row in versions(w):
                key = partition(row)
                if key not in indices:
                    indices[key]=len(patterns)
                    patterns.append(row)
                group.append(indices[key])
            cases[k].append((w==ref,group))
    buf,alt = io.StringIO(),io.StringIO()
    for i,pat in enumerate(patterns,1):
        for j,y in [(i,xs),(i+len(patterns),[xs[4]])]:
            packet(buf,j,y,[pat])
            # Second executable always takes nine panels.
            panels = y if len(y)==9 else y+[[66,1]]*8
            emit(alt,j,panels,[('','',pat[1],pat[2],18,True)])
    print('partitions',len(patterns),'ready',time.monotonic()-start,flush=True)
    scores = {}
    raw = subprocess.check_output(['generated/work_W601/compact'],input=buf.getvalue(),text=True)
    for line in raw.splitlines():
        j,n,h,s,g = map(int,line.split())
        scores[j]=[h,int(s<=130),int(g<=15)]
    raw = subprocess.check_output(['generated/work_W601/second'],input=alt.getvalue(),text=True)
    for line in raw.splitlines():
        j,*z = map(int,line.split())
        assert z==scores[j]
    assert len(scores)==len(raw.splitlines())==2*len(patterns)
    report = {}
    for k,group in cases.items():
        tab = Counter()
        for original,ids in group:
            data = [scores[i+1] for i in ids]
            e3 = any(scores[i+1+len(patterns)][0] for i in ids)
            bits = [any(row[0] for row in data),e3,any(row[1] for row in data),any(row[2] for row in data)]
            if original:
                assert all(bits)
            tab[''.join(str(int(v)) for v in bits)]+=1
        report[k]=tab
    print(report,time.monotonic()-start)
    (out/'roles.json').write_text(json.dumps(dict(partitions=len(patterns),tables=report)))


if __name__=='__main__':
    main()
