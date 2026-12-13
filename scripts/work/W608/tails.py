"""Tail-only rivals in W608. Diagnostic, never imported by the gate."""
from draws import *
import math,time
import certificate
from collections import Counter,defaultdict
from running import term
from model import PALETTES
ARMS=[(w,d) for w in (5,6,7) for d in (w,-w)]

def options(w,d):
    return [a for a in range(1,9) if 1<=a+d<=8]

def clip(b,w,d):
    r=(len(b)-1)%w
    if not r or d%r==0:return b
    split=len(b)-d%r
    return b[:-r]+b[split:]+b[-r:split]

def maximum(n,w):
    r=(n-1)%w
    return r if r and w%r else 0

def check(plain,lang,band,windows,w,d,a,exact=False):
    key=[w,a,plain[0][0]]
    q=[w,a+d,key[2]]
    samples.check_source(dict(plain=plain,windows=windows,key=key,band=band),books[lang],lang)
    wire=emit(plain,key)
    rival=[clip(b,w,d) for b in plain]
    assert audit.forward(rival,q)==wire==audit.forward(plain,key)
    packet_shape(wire)
    out=running.solve(wire,tables)
    audit.verify(wire,out,replay)
    if exact:
        cert=certificate.certify([wire],[out],[dict(key=key,plain=plain)],books)[0]
        assert cert['exact_agreement']
    o=out['offer']
    return dict(key=key,windows=windows,winners=out['winners'],offer=o and o['key'],
                score_language=o and o['language'],errors=o and hamming(plain,o['text']),
                rival_errors=hamming(plain,rival),exact_check=exact)

def setup(lang,band):
    global tables,replay,books,score
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    score=lambda q:term(tuple(q),PALETTES[lang],tables[lang])

def stress(lang,band,w,d):
    pools=defaultdict(lambda:[[] for _ in LENGTHS])
    for k in band:
        b=books[lang][k]
        bonuses={}
        for i in range(len(b)-min(LENGTHS)+1):
            q=b[i:i+4]
            if q not in bonuses:
                bonuses[q]=max(score(bytes([h])+q[1:]) for h in range(29) if h!=q[0])-score(q)
            for j,n in enumerate(LENGTHS):
                if i+n>len(b): continue
                x=b[i:i+n]
                y=clip(x,w,d)
                r=maximum(n,w)
                if r and any(u==v for u,v in zip(x[-r:],y[-r:])):continue
                delta=math.fsum(score(y[m-3:m+1])-score(x[m-3:m+1]) for m in range(n-r,n))
                pools[q[0]][j].append((-(bonuses[q]+delta),k,i))
    examples=[]
    target=sum(maximum(n,w) for n in LENGTHS)+9
    for h,candidates in sorted(pools.items()):
        selected={}
        for j in sorted(range(9),key=lambda j:len(candidates[j])):
            for _,k,i in sorted(candidates[j]):
                end=i+LENGTHS[j]
                if all(t!=k or i>=hi or lo>=end for t,lo,hi in selected.values()):
                    selected[j]=[k,i,end]
                    break
        if len(selected)<9:continue
        windows=[selected[j] for j in range(9)]
        plain=[list(books[lang][k][i:e]) for k,i,e in windows]
        for a in options(w,d):
            if samples.full(emit(plain,[w,a,h])):
                rec=check(plain,lang,band,windows,w,d,a,True)
                assert rec['rival_errors']==target-9
                examples.append(rec)
                break
        if examples and examples[-1]['errors']==target and examples[-1]['offer'][:2]==[w,examples[-1]['key'][1]+d]:
            break
    print(lang,band.start,w,d,target,[e['errors'] for e in examples],flush=True)
    return dict(lang=lang,start=band.start,w=w,d=d,target=target,examples=examples)

def risk(lang,band):
    starts=samples.Starts(books[lang],band)
    hist=[Counter() for _ in ARMS]
    examples=[{} for _ in ARMS]
    failures=[]
    heads=Counter()
    for rep in range(2048):
        try:
            c=next(proposals(starts,['W608','risk',lang,band.start,rep]))
        except samples.Exhausted:
            failures.append(rep)
            continue
        plain=c['plain']
        h=plain[0][0]
        hx=[[score([v]+b[1:4]) for b in plain] for v in range(29)]
        tails=[[score(b[i-3:i+1]) for i in range(4,len(b))] for b in plain]
        terms=sum(tails,[])
        def choose(t):
            s=[math.fsum(t+p)/1000 for p in hx]
            return max(s),[j for j,z in enumerate(s) if z==max(s)]
        best,hh=choose(terms)
        heads['tie' if len(hh)>1 else 'right' if hh==[h] else 'wrong']+=1
        for arm,(w,d) in enumerate(ARMS):
            rival=[clip(b,w,d) for b in plain]
            ds=hamming(plain,rival)
            alt=[]
            for b,t in zip(rival,tails):
                r=maximum(len(b),w)
                alt.extend(t[:len(t)-r])
                alt.extend(score(b[i-3:i+1]) for i in range(len(b)-r,len(b)))
            assert len(alt)==len(terms)==991
            other,oh=choose(alt)
            tie=(ds and best==other) or (len(oh if other>best else hh)>1)
            err=None if tie else (ds if other>best else 0)+9*((oh if other>best else hh)!=[h])
            a=options(w,d)[0]
            supported=samples.full(emit(plain,[w,a,h]))
            summary=hist[arm]
            summary['unsupported']+=not supported
            summary['ties']+=bool(tie)
            summary['tail_wins']+=other>best
            summary['aliases']+=not ds
            summary['over20']+=err!=None and err>20
            if supported:
                group=examples[arm]
                if not group or (err!=None and err>20 and 'over20' not in group):
                    record=check(plain,lang,band,c['windows'],w,d,a)
                    record.update(rep=rep,conditional_errors=err)
                    if not group:group['first']=record
                    if err!=None and err>20:group['over20']=record
    print(lang,band.start,heads,failures,flush=True)
    return dict(lang=lang,start=band.start,heads=heads,failures=failures,hist=hist,examples=examples)

if __name__=='__main__':
    import sys
    mode=sys.argv[1]
    if (OUT/(mode+'.json')).exists():
        assert read(OUT/(mode+'.json'))['arms']==list(map(list,ARMS))
        print(mode,'previous run retained')
        sys.exit(0)
    result=[]
    start=time.process_time()
    for lang in ['EN','FI']:
        for band in DEVELOPMENT:
            setup(lang,band)
            if mode=='stress':
                result.extend(stress(lang,band,w,d) for w,d in ARMS)
            else:
                assert mode=='risk'
                result.append(risk(lang,band))
    write(OUT/(mode+'.json'),dict(records=result,cpu=time.process_time()-start,arms=ARMS))
