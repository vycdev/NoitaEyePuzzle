"""Diagnostic comparing route sensitivity of within-runo tetragram support."""
from collections import Counter
import subprocess
from trial import *
from check import constrained,fixed


def lexicons(books):
    return [{b[t:t+4] for i,b in books[lang].items() if i>=25 for t in range(len(b)-3)}
            for lang in ('EN','FI')]


def vector(packet,pair,d):
    scores = [0]*8
    for j,a in enumerate(ARMS):
        for w in packet:
            p = inverse(w,pair,a)
            for i in range(len(p)-3):
                g = p[i:i+4]
                if g in d[0]:
                    scores[2*j]+=1
                if g in d[1]:
                    scores[2*j+1]+=1
    return scores


def counts(packet,a,d):
    parts = [[0]*3 for _ in d]
    for w in packet:
        p = inverse(w,PAIR,a)
        for t in range(3,len(p)):
            for idx,words in enumerate(d):
                parts[idx][2 if len(p)<100 else int(t>=100)]+=p[t-3:t+1] in words
    return parts


def code(g):
    a,b,c,d=g
    return ((a*30+b)*30+c)*30+d


def compile_input(d,tasks):
    def line(x):
        return ' '.join(map(str,x))
    for words in d:
        yield line([len(words)]+sorted(map(code,words)))
    yield line(b''.join(tasks[0][0]))
    for w,pairs in tasks:
        yield str(len(pairs))
        yield line(b''.join(w))
        for pair in pairs:
            yield ' '.join(pair)


def main():
    start = time.perf_counter()
    books = audit_books()
    d = lexicons(books)
    wires = list(map(bytes,load()[2]))
    cases = [(wires,[PAIR])]
    for i in range(24):
        w = plant(i,books)
        for label,packet in [('plant',w),('negative',shuffle(w,'negative',i))]:
            cases.append((packet,[PAIR]+[axes(f'seq-{label}-{i}-axes',j) for j in range(199)]))
    free = fixed()
    cases.extend((shuffle(wires,'N1',i),[PAIR]) for i in range(199))
    cases.extend((constrained(wires,free,i),[PAIR]) for i in range(999))
    data = '\n'.join(compile_input(d,cases))
    lines = subprocess.check_output([ROOT/'sequence'],input=data,text=True).splitlines()
    pair = tuple(lines[0].split())
    hist = list(map(int,lines[1].split()))
    assert sum(hist)==259200
    audit = iter(lines[2:])
    tables = []
    for packet,pairs in cases:
        table = []
        for words in pairs:
            s = vector(packet,words,d)
            assert s==list(map(int,next(audit).split()))
            table.append(s)
        tables.append(table)
    assert next(audit,None) is None
    obs = tables[0][0]
    split = [x for a in ARMS for x in counts(wires,a,d)]
    assert list(map(sum,split))==obs
    best = vector(wires,pair,d)
    assert max(best)==max(i for i,v in enumerate(hist) if v)
    show(wires,pair,best.index(max(best))//2,'anagram')
    result = dict(lexicons=list(map(len,d)),obs=obs,split=split,
                  axes=dict(hist={i:v for i,v in enumerate(hist) if v},
                            top=pair,vector=best,numerator=sum(hist[max(obs):])),
                  verified=len(lines)-2)
    for tag,a,b in [('N1',49,248),('N',248,1247)]:
        vals = [max(t[0]) for t in tables[a:b]]
        i = min(range(b-a),key=lambda j:(-vals[j],str(j)))
        v = tables[a+i][0]
        result[tag]=dict(hist=Counter(vals),top=i,vector=v,
                         numerator=1+sum(x>=max(obs) for x in vals))
        show(cases[a+i][0],PAIR,v.index(max(v))//2,tag+str(i))
    print(result)
    for tag,k in [('plant',1),('negative',2)]:
        rows = []
        for i,t in enumerate(tables[k:49:2]):
            v = max(t[0])
            rows.append(dict(scores=t[0],numerator=1+sum(max(y)>=v for y in t[1:]),
                             correct=t[0].index(v)==2*(i%4)+(i//4%2)))
        result[tag]=rows
        print(tag,sum(x['numerator']<=10 for x in rows),sum(x['correct'] for x in rows))
    result['seconds']=time.perf_counter()-start
    print(result['seconds'])
    (OUT/'sequence.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__':
    main()
