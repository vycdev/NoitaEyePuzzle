"""Supply the source to attribute same-letter marked pairs. No real inputs."""
from itertools import combinations
from statistics import mean, stdev
from math import sqrt
import hashlib
import sys
from main import (OUT, Panel, FREE, Counter, save, json, time, parameters, rng,
                  design, emit, replay)

def source(arm,lang,i,block,par):
    r=rng(arm+'-'+lang+'-source',i)
    for k in range(10000):
        words,banks=design(r,block,'scaled',par)
        wires=[emit(r,w,b) for w,b in zip(words,banks)]
        if len(set(b''.join(wires)))==83:
            return wires,words,banks,k+1
    raise RuntimeError('source cap')

def analyze(ws,words,banks,r):
    observed=[0]*3
    direct=[0]*3
    expected=[0.]*3
    exposure=0
    for j,(w,f,word,bank) in enumerate(zip(ws,FREE,words,banks)):
        p=Panel(w,f,True)
        lookup=dict(zip(w,word))
        assert ''.join(map(lookup.__getitem__,w))==word
        doubles={c for c in set(word) if word.count(c)==2 and c+c in word}
        exposed=0
        for c in doubles:
            start=word.index(c)
            assert bank[c]==2 and all(w.count(x)==1 for x in w[start:start+2])
            exposed+=int(start in p.edge)
        exposure+=exposed
        marks=[w[i] for i in f if p.mark[w[i]]]
        if len(marks)<2: continue
        def kind(x,y):
            if lookup[x]!=lookup[y]: return 2
            return 0 if lookup[x] in doubles else 1
        pairs=Counter(kind(x,y) for x,y in combinations(marks,2))
        denom=sum(pairs.values())
        assert pairs[0]==exposed
        classes={(x,y):kind(x,y) for x in marks for y in marks if x!=y}
        def count(b,result):
            bits=b.translate(p.mark)
            score=0
            for t in p.edge:
                if bits[t] and bits[t+1]:
                    result[classes[b[t],b[t+1]]]+=1
                    score+=1
            return score
        assert count(w,observed)==replay(w,j)
        ss=0
        for l in range(199):
            b=p.draw(r)
            edges=count(b,direct)
            if l==0: assert edges==replay(b,j)
            ss+=edges
        for k in range(3): expected[k]+=ss*pairs[k]/denom
    assert exposure==observed[0] and abs(sum(expected)-sum(direct))<1e-8
    return observed,expected,direct

def describe(rows):
    out=[]
    for group in [[0],[1],[2],[1,2],[0,1,2]]:
        vals=[[sum(x[k] for k in group)/scale for x,scale in zip(row,(1,199,199))] for row in rows]
        errors=[a-b for a,b,c in vals]
        checks=[c-b for a,b,c in vals]
        out.append(dict(group=group,obs=mean(a for a,b,c in vals),
                        expected=mean(b for a,b,c in vals),drawn=mean(c for a,b,c in vals),
                        delta=mean(errors),se=stdev(errors)/sqrt(len(rows)),
                        discrepancy=mean(checks),check_se=stdev(checks)/sqrt(len(rows))))
    return out

def run(lang,arm):
    start=time.perf_counter()
    texts,par=parameters(lang)
    old=json.loads((OUT/('natural_'+lang+'.json')).read_text())
    digest=hashlib.sha256()
    rows=[]
    attempts=0
    for i in range(1024):
        ws,words,banks,k=source(arm,lang,i,texts[14:],par)
        attempts+=k
        digest.update(b''.join(ws))
        tag='split' if arm=='natural' else 'fresh'
        row=analyze(ws,words,banks,rng(tag+'-'+lang+'-low',i))
        if arm=='natural':
            assert sum(row[0])==old['rows'][i][3][0] and k==old['rows'][i][1]
        rows.append(row)
        if (i+1)%256==0: print(lang,arm,i+1,time.perf_counter()-start,flush=True)
    if arm=='natural':
        assert digest.hexdigest()==old['summary']['digest']
    summary=describe(rows)
    receipt=dict(digest=digest.hexdigest(),attempts=attempts,seconds=time.perf_counter()-start,
                 summary=summary,rows=rows,fields='observed expected_times199 direct_times199')
    (OUT/('split_'+lang+'_'+arm+'.json')).write_text(json.dumps(receipt,separators=(',',':'))+'\n')
    print(lang,arm,[(a['delta'],a['se']) for a in summary],flush=True)

if __name__=='__main__':
    for arm in ['natural','fresh']:
        run(sys.argv[1],arm)
