"""Recompute F/H/I decisions with integer edge transition counts."""
import json
from statistics import median
import time
from replay import rebuild, parse, recode, stream, lengths
from screen import OUT, save
from power import packets
from burst import sample


def verify(rows,name,i,record):
    def score(a,b):
        return parse(a)+parse(b)-parse(a+b)
    panels = [rows,recode(rows,stream(name+'-rename',i))]
    joins = [[score(a[-32:],b[:32]) for a,b in zip(r,r[1:])] for r in panels]
    bank = [[score(r[j:j+32],r[j+32:j+64]) for j in range(len(r)-63)] for r in rows]
    low = sum(v<median(b) for b,v in zip(bank,joins[0]))
    p = []
    for side,k in [('left',0),('right',1)]:
        g = stream(name+'-'+side,i)
        totals = [sum(b[g.randrange(len(b))] for b in bank[k:k+8]) for _ in range(1999)]
        p.extend((1+sum(x<=sum(v) for x in totals))/2000 for v in joins)
    assert record[1]==p
    # Step-down test multiplying integer exceedance ranks by remaining count.
    passed = set()
    for j,k in enumerate(sorted(range(4),key=p.__getitem__)):
        if round(2000*p[k])*(4-j)>100:
            break
        passed.add(k)
    assert record[0]==(low>=6 and {0,2}<=passed)


def trace():
    s = rebuild()[4]
    births = []
    for start in range(40):
        edge = {}
        node = 0
        for i in range(start,93):
            prev = node
            node = edge.get((prev,s[i]),0)
            if not node:
                edge[prev,s[i]] = len(edge)+1
            if i==44 and (0,58) in edge and (edge[0,58],56) in edge:
                births.append(start)
            if i==92:
                assert prev==edge[0,4] and node==0 and s[i]==58
    return births


if __name__=='__main__':
    t = time.perf_counter()
    result = dict(births=trace())
    print(result)
    for name in ['power','burst']:
        obj = json.loads((OUT/(name+'.json')).read_text())
        count = 0
        for arm,records in obj.items():
            if not arm.startswith(('F-','H-')):
                continue
            prefix,mode,w = arm.split('-')
            for i,r in enumerate(records):
                a,rows = (packets if prefix=='F' else sample)(mode,int(w),i)
                assert a==arm
                verify(rows,a,i,r)
                count += 1
        result[name] = count
    gap = json.loads((OUT/'gap.json').read_text())
    for i,cases in enumerate(gap['records'],24):
        _,full = sample('continuous',8,i,True)
        s = b''.join(full)[24:]
        ends = [sum(len(x)-24 for x in full[:n]) for n in range(10)]
        verify([r[24:] for r in full],'I-pair',i,cases[0])
        verify([s[a:b] for a,b in zip(ends,ends[1:])],'I-pair',i,cases[1])
        verify(sample('new',8,i)[1],'I-new',i,cases[2])
    result['gap'] = len(gap['records'])*3
    save('audit',result,t)
