"""Recompute the L menu with wire-driven transitions. Verify physical rows."""
from collections import Counter
import csv, json, time, re
from trial import OUT, BULK, rng, A, MENU, test, corpus
from lag4_isomorph_precision import EulerSampler


def alternative(body,k):
    q = [int(''.join('0123456789abcdefghijklmnopq'[ord(c)-64] for c in w),27)%83
         for w in ['PRIDE','TIME','TRUTH','DEATH']]
    if k[0]=='R':
        q.reverse()
    direction = {'+':1,'-':-1}[k[1]]
    length = longest = 0
    letters = []
    for y in body[1:]:
        a,b,c,d = q
        if k[2]=='y':
            new = a+y+d*d
        elif direction==1:
            new = y-b*c+d*d
        else:
            new = 2*a+y+b*c+d*d
        q = q[1:]+[new%83]
        char = A[(y-direction*a-direction*b*c)%83]
        letters.append(char)
        length = length+1 if char.isalpha() or char==' ' else 0
        longest = max(longest,length)
    return ''.join(letters),longest,q


def physical(m,raw):
    rows = [[None]*len(row) for row in m['rows']]
    stream = iter(raw)
    for r in range(0,len(rows),2):
        u,d = rows[r:r+2]
        for j in range(0,len(u),3):
            u[j],z = divmod(next(stream),25)
            u[j+1],d[j] = divmod(z,5)
            if j+2<len(u):
                d[j+2],z = divmod(next(stream),25)
                d[j+1],u[j+2] = divmod(z,5)
    assert next(stream,None) is None and rows==m['rows']


def shuffle(rows,i):
    g = rng('N',i)
    for row in rows:
        while True:
            p = list(row[1:])
            for j in range(len(p)-1,0,-1):
                t = g.randrange(j+1)
                p[t],p[j] = p[j],p[t]
            if all(a!=b for a,b in zip([66]+p,p)):
                yield (66,*p)
                break


def audit(rows):
    return [[alternative(row,key) for row in rows] for key in MENU]


def peak(data):
    return [max(t[1] for t in group) for group in data]


def best_text(data):
    return [t[0] for t in data[peak(data).index(max(peak(data)))]]


def main():
    start = time.perf_counter()
    prev = json.loads((OUT/'trial.json').read_text())
    read = json.loads((BULK/'read.json').read_text())
    raw = corpus.load()
    rows = {name:[] for name in raw}
    with open('data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            rows[record['message']].append(int(record['digits_base5'],5))
    packet = [tuple(row[1:]) for row in rows.values()]
    data = audit(packet)
    spans = {}
    for key,group in zip(MENU,data):
        assert [x[0] for x in group]==read['actual'][key]
        assert [x[1] for x in group]==prev['scores'][key]
        assert [x[2] for x in group]==prev['ends'][key]
        spans[key] = max((len(m.group()),i,m.start(),m.group()) for i,(s,_,_) in enumerate(group)
                         for m in re.finditer('[A-Za-zÅÄÖ ]+',s))
        for idx,(s,_,_) in enumerate(group):
            # Descend from the saved final state using the supplied plaintext
            # or y. Recompute the transmitted digit at every step.
            b,c,d,e = prev['ends'][key][idx]
            wire = []
            for ch,y in zip(s[::-1],packet[idx][:0:-1]):
                x = A.index(ch)
                a = (e-(y if key[2]=='y' else x)-d*d)%83
                wire.append((x+(a+b*c)*(1 if key[1]=='+' else -1))%83)
                b,c,d,e = a,b,c,d
            assert [b,c,d,e]==prev['seed'][::1 if key[0]=='L' else -1]
            physical(list(raw.values())[idx],prev['frame'][idx]+wire[::-1])
    target = max(peak(data))
    n_max = -1
    for i in range(199):
        alt = audit(list(shuffle(packet,i)))
        assert peak(alt)==prev['null_scores'][i]
        if max(peak(alt))>n_max:
            n_max = max(peak(alt))
            n_best = best_text(alt)
    assert n_best==read['null']['rows']
    samplers = [EulerSampler(row[23:]) for row in packet]
    draws,dist = [],[]
    high = -1
    for i in range(199):
        g = rng('Euler',i)
        obs = [x[:23]+tuple(s.draw(g)) for x,s in zip(packet,samplers)]
        for x,y in zip(obs,packet):
            assert x[:24]==y[:24] and x[-1]==y[-1]
            assert Counter(zip(x,x[1:]))==Counter(zip(y,y[1:]))
        dist.append(sum(a!=b for x,y in zip(obs,packet) for a,b in zip(x,y)))
        data = audit(obs)
        draws.append(peak(data))
        if max(peak(data))>high:
            high = max(peak(data))
            k = MENU[peak(data).index(high)]
            text = best_text(data)
            assert test(obs)[0][k]==text
            winner = (i,k)
            strongest = text
    ge = sum(max(x)>=target for x in draws)
    report = dict(spans=spans,top=winner,score=high,ge=ge,dist=dist,
                  scores=draws,seconds=time.perf_counter()-start)
    (OUT/'replay.json').write_text(json.dumps(report,separators=(',',':'))+'\n')
    print(spans,Counter(map(max,draws)),winner,ge,min(dist),max(dist),report['seconds'])
    print(*strongest,sep='\n')


if __name__=='__main__':
    main()
