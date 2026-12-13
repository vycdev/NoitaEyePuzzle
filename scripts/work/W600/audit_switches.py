"""Reverse scan with independent W578 L count tables."""
from collections import defaultdict
import json
import time
import recount as r
from audit_switch import build


def main():
    src = r.load()
    words = r.words(*src)
    book = r.ref.parse('FI')
    pairs,score = build(book,'FI',29)
    vocab = set(w for i in range(1,17) for w in r.words(*book[i]))
    total = sum(map(len,words))
    future = defaultdict(list)
    groups = {k:[[0]*7 for _ in range(4)] for k in ('all','restricted','different','same','local')}
    pos = total-len(words[-1])
    for i in reversed(range(len(words)-1)):
        a,b = words[i:i+2]
        pos -= len(a)
        if len(a)<3 or len(b)<3:
            continue
        q = int(pos/(total/4))
        pool = future[q,len(a),len(b)]
        for j,c,d,end in pool:
            if j-i<2 or a==c or b==d:
                continue
            tags = ['all']
            if ((a in vocab,b in vocab)==(c in vocab,d in vocab)
                and all(x+' '+y not in pairs for x in (a,c) for y in (b,d))):
                tags.extend(['restricted','different' if b[0]!=d[0] else 'same'])
                if end<=pos+136:
                    tags.append('local')
            scores = [u-v+w-x for u,v,w,x in zip(score(a[-3:],b[:3]),score(a[-3:],d[:3]),
                                                   score(c[-3:],d[:3]),score(c[-3:],b[:3]))]
            for label in tags:
                row = groups[label][q]
                row[0] += 1
                for h,z in zip((1,4),scores):
                    row[h+(z==0)] += z>=0
                    row[h+2] += z
        pool.append((i,a,b,pos+len(a)+len(b)))
    assert pos==0
    assert groups==json.loads((r.OUT/'switches.json').read_text())['cells']
    return sum(row[0] for row in groups['all'])


if __name__=='__main__':
    t = time.monotonic()
    result = dict(checked=main(),seconds=time.monotonic()-t)
    print(result)
    (r.OUT/'audit_switches.json').write_text(json.dumps(result)+'\n')
