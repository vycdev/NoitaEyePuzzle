"""L with lowercase, paired scores and punctuation support."""
import json
from time import perf_counter
import re
from collections import Counter
from trial import OUT, ABC, MENU, decode, encode, read, NAMES, shuffled
from replay import positions, permute
from bounds import clock, hall, matching


def losses(row,shifts,allowed):
    # Hall neighbourhoods in wire rank space as bitsets over occurrences.
    hist = Counter(shifts)
    masks = {v:sum(1<<j for j,y in enumerate(row) if (y-v)%83 in allowed) for v in hist}
    states = [(0,0)]
    for v,c in hist.items():
        states += [(n+c,mask|masks[v]) for n,mask in states]
    d = max(n-bin(mask).count('1') for n,mask in states)
    # Independent Kuhn matching, wire occurrences on left.
    choices = {v:[j for j,t in enumerate(shifts) if (v-t)%83 in allowed] for v in set(row)}
    owner = {}
    def place(x,seen):
        for j in choices[x]:
            if j in seen:
                continue
            seen.add(j)
            if j not in owner or place(owner[j],seen):
                owner[j] = x
                return True
        return False
    assert sum(not place(x,set()) for x in row)==d
    return d


def score(packet):
    table,lines = {},{}
    for a in MENU:
        lengths = []
        output = []
        for c in packet:
            p = decode(c,a)
            assert encode(p,a)==c
            s = ''.join(ABC[x] for x in p)
            size = max(map(len,re.findall('[A-Za-zÅÄÖ ]+',s)),default=0)
            streak = best = 0
            for j,v in positions(len(c),a):
                streak = streak+1 if (c[j]-v+15)%83<45 else 0
                best = max(best,streak)
            assert best==size
            lengths.append(size)
            output.append(s)
        table[a] = lengths
        lines[a] = output
    return table,lines


def winners(table,lines,only_double=False):
    high = max(max(row) for a,row in table.items() if not only_double or len(a)==4)
    ties = [[a,NAMES[i],m.start(),m.group()] for a in MENU if not only_double or len(a)==4
            for i,s in enumerate(lines[a]) for m in re.finditer('[A-Za-zÅÄÖ ]+',s) if len(m.group())==high]
    return high,ties


def main():
    start = perf_counter()
    _,chart,packet = read()
    marker = chart.index(66)
    letters = {i for i,c in enumerate(ABC) if c.isalpha() or c==' '}
    punct = letters | {ABC.index(c) for c in ",.?!:;-'\""}
    assert letters=={i%83 for i in range(-15,30)} and len(punct)==54
    ds = []
    for c in packet:
        shifts = clock(len(c),1,0)
        x = losses(c,shifts,letters)
        assert x==hall(c,shifts,45,-15)[0]==matching(c,shifts,45,-15)
        ds.append([x,losses(c,shifts,punct)])
    table,lines = score(packet)
    assert lines==json.loads((OUT/'trial.json').read_text())['texts']
    high,ties = winners(table,lines)
    out = dict(losses=ds,table=table,high=high,ties=ties,double=winners(table,lines,True))
    print(out,flush=True)
    for label,keep,reps in [('N',0,199),('N24',23,999)]:
        hist = Counter()
        top = -1
        for i in range(reps):
            null = permute(packet,f'W519|{label}|{i}',keep,marker)
            if not keep:
                assert null==shuffled(packet,marker,i)
            t,l = score(null)
            m = max(map(max,t.values()))
            hist[m] += 1
            if m>top:
                top = m
                args = []
                _,runs = winners(t,l)
                selected = {a:l[a] for a in MENU if max(t[a])==m}
            if m==top:
                args.append(i)
        hits = sum(v for k,v in hist.items() if k>=high)
        info = dict(hist=dict(sorted(hist.items())),draws=args,runs=runs,hits=hits,p=(1+hits)/(reps+1))
        print(label,info,flush=True)
        out[label] = dict(info,selected=selected)
    out['seconds'] = perf_counter()-start
    print(out['seconds'])
    (OUT/'literal.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
