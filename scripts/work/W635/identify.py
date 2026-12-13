"""Re-encode the held sources and verify ranking and abstention decisions."""
from common import OUT,TMP,t,lit,rep as w
from collections import deque
from random import Random
from itertools import chain
import json,time,sys

def rebuild(tag,i,j,bc,ec,books):
    (poems,sizes),(rows,vocabulary,_)=books
    fresh='fresh-'+tag
    name='dose-'+tag+'-'+str(j) if j else fresh
    tokens=Random(w.seed(fresh+'-tokens',i)).sample(vocabulary,83)
    wires=[]
    for arm in 'BC':
        ranks=Random(w.seed(fresh+('-key' if arm=='B' else '-new'),i)).sample(range(83),83)
        group={c:[ranks.pop() for _ in range(n)] for c,n in sizes.items()}
        if arm=='B':
            decode={a:c for c,g in group.items() for a in g}
        gen=Random(w.seed(name+'-emit'+arm,i))
        wire=[]
        for (k,pos),n in zip(bc,w.L):
            body=[66]
            assert 33<=k<50
            if tag.endswith('cycle'):
                wheels={}
                for c,p in group.items():
                    a=gen.choice(p)
                    wheels[c]=deque(p[p.index(a):]+p[:p.index(a)])
            for c in poems[k][pos:pos+n-1]:
                if tag.endswith('cycle'):
                    wheel=wheels[c]
                    if body[-1]==wheel[0]: wheel.rotate(-1)
                    body.append(wheel[0])
                    wheel.rotate(-1)
                else:
                    choices=group[c][:]
                    if body[-1] in choices: choices.remove(body[-1])
                    body.append(choices[gen.randrange(len(choices))])
            assert len(body)==n
            wire.append(body)
        wires.append(wire)
    e=[]
    for (k,pos),n in zip(ec,w.L):
        assert 17<=k<34
        panel=[66]+[tokens.index(x) for x in rows[k][pos:pos+n-1]]
        assert len(panel)==n and all(x!=y for x,y in zip(panel,panel[1:]))
        e.append(panel)
    return decode,wires+[e],name

def score(y,arm,i,indices):
    wire=b''.join(map(bytes,y))
    pairs=[w.PAIRS[q] for q in indices]
    obs=w.score(wire,pairs)
    sums=map(sum,zip(*(w.score(shuffle,pairs) for shuffle in w.draws(wire,arm,i))))
    vals=[199*a-b for a,b in zip(obs,sums)]
    tbl=t.table(y,arm,i,audit=False)
    assert [199*tbl[0][q]-sum(row[q] for row in tbl[1:]) for q in indices]==vals
    return dict(zip(indices,vals))

def process(tag,books):
    tic=time.monotonic()
    rows=[]
    vecs=(TMP/('fresh-'+tag+'.jsonl')).open()
    with (TMP/('leaders-'+tag+'.jsonl')).open('w') as f:
        for i,line in enumerate((TMP/('dose-'+tag+'.jsonl')).open()):
            key,vec=json.loads(next(vecs))
            needed,series=json.loads(line)
            top={}
            for arm,train in zip('BCE','AAD'):
                r=vec[train][1]
                top[arm]=[q for value,q in sorted((-x,q) for q,x in enumerate(r))[:34]]
                assert top[arm]==t.select(r)
            valid=[key[w.PAIRS[q][0]]==key[w.PAIRS[q][1]] for q in top['B']]
            raw=[]
            for j,(bc,ec,old) in enumerate(series):
                decode,wires,name=rebuild(tag,i,j,bc,ec,books)
                assert key==''.join(decode[a] for a in w.K)
                entry={}
                for h,y in zip('BCE',wires):
                    idx=sorted(set(needed[h]+top[h]))
                    s=score(y,name+'-M'+h,i,idx)
                    assert [s[q] for q in needed[h]]==old[h]
                    if not j: assert all(s[q]==vec[h][1][q] for q in idx)
                    entry[h]=[s[q] for q in top[h]]
                raw.append(entry)
            rows.append((top,valid,raw))
            print(json.dumps(rows[-1],separators=(',',':')),file=f)
            if i%32==31: print(tag,i+1,time.monotonic()-tic,flush=True)
    assert len(rows)==256
    result={str(d):decide(rows,d) for d in [1,8]}
    print(tag,result,flush=True)
    (OUT/('leaders-'+tag+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-tic,
                         results=result),indent=1)+'\n')

def decide(rows,d):
    scores=[]
    maxima=[]
    for top,valid,raw in rows:
        vec={h:list(map(sum,zip(*(r[h] for r in raw[:d])))) for h in 'BCE'}
        scores.append(vec)
        maxima.append(max(vec['C']+vec['E']+[v for v,ok in zip(vec['B'],valid) if not ok]))
    threshold=sorted(maxima[:128])[122]
    assert sum(x>threshold for x in maxima[:128])<=5 and sum(x>=threshold for x in maxima[:128])>=6
    witnesses=[]
    for i in range(128,256):
        top,valid,raw=rows[i]
        win={h:min(range(34),key=lambda j:(-scores[i][h][j],top[h][j])) for h in 'BCE'}
        hit=valid[win['B']]
        calls=[scores[i][h][win[h]]>threshold for h in 'BCE']
        witnesses.append([sum(valid),int(valid[0]),int(hit),int(hit and calls[0]),int(not hit and calls[0]),
                          int(not calls[0]),int(calls[1]),int(calls[2])])
    # Independent route using pair-indexed totals and rejection by calibration ranks.
    def bypair(record):
        top,valid,raw=record
        good={p for p,flag in zip(top['B'],valid) if flag}
        data={h:{p:sum(r[h][j] for r in raw[:d]) for j,p in enumerate(top[h])} for h in 'BCE'}
        return good,data
    reference=[]
    for record in rows[:128]:
        good,data=bypair(record)
        reference.append(max(x for h,s in data.items() for q,x in s.items() if h!='B' or q not in good))
    assert threshold==sorted(reference,reverse=True)[5]
    for witness,record in zip(witnesses,rows[128:]):
        good,data=bypair(record)
        leaders={h:sorted(s,key=lambda p:(s[p],-p))[-1] for h,s in data.items()}
        calls={h:sum(x>=s[leaders[h]] for x in reference)<6 for h,s in data.items()}
        hit=leaders['B'] in good
        assert witness==[len(good),record[0]['B'][0] in good,hit,hit and calls['B'],not hit and calls['B'],
                         not calls['B'],calls['C'],calls['E']]
    result=dict(zip(['trueAmong4352','trainingLeader','heldLeader','correct','wrong','abstain','rekey','literal'],
                    map(sum,zip(*witnesses))))
    return dict(threshold=threshold/(199*d),thresholdNumerator=threshold,**result)

if __name__=='__main__':
    for lang in sys.argv[1:]:
        books=w.corpus(lang),lit.dictionary(lang)
        for tag in [lang+'-cycle',lang+'-iid']: process(tag,books)
