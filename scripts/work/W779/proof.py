"""Standard library only. Default checks E1, --all checks all individual panels.
No predecessor code, NumPy, prebuilt traces, or stored answers needed.
"""
import csv
import json
from pathlib import Path
import sys
import time

WORDS="NOITA SAMPO LUMIKKI SALAKIELI KIRJOKANSI TAIVAANNUPPI KORTITRIIMUJA EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE".split()
PANELS="E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
HEADS=[50,80,36,76,63,34,27,77,33]
OUT=Path('results/work/W779')


def draw(k,last):
    state=pow(16807,k,2147483647)*234899046%2147483647
    return (2*last*state+2147483647)//4294967294


def shuffle(n,consumed,calls):
    # Reconstruct the inverse by starting with the last swap.
    at=list(range(n))
    for k in range(calls,0,-1):
        a=n-k
        b=draw(consumed+k,a)
        at[a],at[b]=at[b],at[a]
    return at


def perm_inverse(a):
    return sorted(range(len(a)),key=a.__getitem__)


def reader(frame,deck,wire):
    cut=1 if frame in ('c1','F3U0','F3U1') else 3
    prev=deck[0] if cut==1 else wire[2]
    base=list(deck)
    if cut==3:
        i=base.index(prev)
        base[0],base[i]=base[i],base[0]
    out=[]
    for glyph in wire[cut:]:
        assert glyph!=prev
        if frame.startswith('c'):
            i=deck.index(glyph)
            out.append(i-int(deck.index(prev)<i))
        else:
            assert base[0]==prev
            i=base.index(glyph)
            out.append(i-1)
            base[i]=prev
            base[0]=glyph
            if frame.endswith('U1'):
                base=[glyph]+base[i+1:]+base[1:i+1]
        prev=glyph
    return bytes(out)


def tables():
    for stop,k in zip(['s9','s82','single'],[9,82,83]):
        deck=perm_inverse(shuffle(83,0,k))
        assert deck[74:]==HEADS
        reverse=[shuffle(82,k+81*t,81) for t in range(136)]
        forward=[perm_inverse(a) for a in reverse]
        for frame in ('c1','c3','F2U0','F2U1','F3U0','F3U1'):
            for o,inv in [('W',reverse),('I',forward)]:
                yield f'{stop}/{frame}/{o}',frame,deck,inv


def literals(y,tables):
    out=[]
    for word in WORDS:
        for alpha in ('ABCDEFGHIJKLMNOPQRSTUVWXYZ ','ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '):
            order=''.join(dict.fromkeys(c for c in word+alpha if c in alpha))
            for spread in (False,True):
                palette={82*j//len(order) if spread else j:c for j,c in enumerate(order)}
                start=0
                length=0
                for t,r in enumerate(y):
                    idx=(tables[start][r]-ord(word[(t-start)%len(word)]))%82
                    if idx not in palette:
                        break
                    length+=1
                    if palette[idx]==' ':
                        start=t+1
                out.append(length)
    return out


def thresholds(y,inv,keys):
    # Split the prefix shared by all space values at their *first*
    # appearance. No hit => same observations for all remaining values.
    z=[bytes(tab[r] for r in y[b:]) for b,tab in enumerate(inv[:len(y)])]
    hist=[[0]*(len(y)+1) for _ in range(3)]
    def record(times,num):
        for i,k in enumerate((26,29,36)):
            assert len(times)>k
            hist[i][times[k]]+=num
    for key in keys:
        used=set()
        times=[]
        for t,x in enumerate(z[0]):
            v=(x-key[t])%82
            if v in used:
                continue
            seen=used.copy()
            first=times.copy()
            b=t+1
            for u in range(b,len(y)):
                a=(z[b][u-b]-key[u-b])%82
                if a==v:
                    b=u+1
                elif a not in seen:
                    seen.add(a)
                    first.append(u+1)
                    if len(seen)==37:
                        break
            record(first,1)
            used.add(v)
            times.append(t+1)
            if len(times)==37:
                record(times,82-37)
                break
        else:
            raise AssertionError('absent marker still feasible')
    assert all(sum(a)==90*82 for a in hist)
    return hist


def run(count):
    wires=[[] for _ in range(count)]
    names="east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
    with open('data/derived/trigrams.csv',newline='') as f:
        for r in csv.DictReader(f):
            p=names.index(r['message'])
            if p<count:
                v=0
                for d in r['digits_base5']:
                    v=5*v+int(d)
                assert len(wires[p])==int(r['index'])
                wires[p].append(v)
    keys=[[ord(word[t%len(word)])%82 for t in range(136)] for word in WORDS]
    keys.extend([[d*t%82 for t in range(136)] for d in range(82)])
    overall=[[[0]*137 for _ in range(3)] for p in wires]
    first={}
    traces=set()
    literals_by_label={}
    for label,frame,deck,inv in tables():
        first[label]=[]
        ranks=[reader(frame,deck,w) for w in wires]
        traces.add(tuple(ranks))
        literals_by_label[label]=[literals(y,inv) for y in ranks]
        for p,y in enumerate(ranks):
            hist=thresholds(y,inv,keys)
            entry=[]
            for a,h in zip(overall[p],hist):
                for i,n in enumerate(h):
                    a[i]+=n
                entry.append(max(i for i,n in enumerate(h) if n))
            first[label].append(entry)
    assert len(traces)==12
    summary={}
    for panel,counts in zip(PANELS,overall):
        summary[panel]=[]
        for h in counts:
            t=max(i for i,n in enumerate(h) if n)
            assert sum(h)==265680
            summary[panel].append([t,h[t]])
    print('Size 27/30/37: [first impossible length, still possible one earlier]')
    print(summary)
    if '--save' in sys.argv:
        assert count==9
        expected=json.loads((OUT/'literal.json').read_text())
        for label,values in literals_by_label.items():
            assert list(map(list,zip(*values)))==expected[label]
        raw=json.loads((OUT/'decision.json').read_text())
        for label,fails in raw['latest_first_failure'].items():
            assert max(fails)==first[label][0][2]
        return dict(summary=summary,per_packet=first,traces=len(traces))


if __name__=='__main__':
    t=time.process_time()
    result=run(9 if '--all' in sys.argv else 1)
    print(time.process_time()-t)
    if result:
        result['cpu']=time.process_time()-t
        (OUT/'proof.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
