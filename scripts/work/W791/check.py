"""Finite controls and supplied-key cases. Does not read the eye bodies."""
from itertools import product
from time import process_time
from collections import Counter
import statistics
from common import (books,stream,LOG,D,LENS,K,W,F,moves,laws,swapped,
                    bank,literal_parameters,encode,save)
from decision import solve
from literal import literal

def tiny():
    counts=Counter()
    for n in range(2,8):
        for js in product(*(range(i+1) for i in range(n-1,0,-1))):
            tape=list(zip(range(n-1,0,-1),js))
            d=swapped(range(n),tape,0)
            for log in (tape,tape[::-1]):
                model=moves(log)
                counts['tapes']+=1
                counts['omissions']+=n
                if n>4:
                    continue
                # Every pair of two-event panels. Also two three-event panels for n<=3.
                for length in range(2, 4 if n<=3 else 3):
                    for _,_,off in laws(n):
                        limit=n-1 if length==2 else n
                        # Enumerate physical reader and bit strings, then join
                        # two panels on the actual ordered-pair safety condition.
                        records=[]
                        for seq in product(product(range(n),range(2)),repeat=length):
                            u=d[:]
                            cards=[]
                            used=set()
                            banned=set()
                            for r,b in seq:
                                g=u[r]
                                cards.append(g)
                                u=swapped(u,log,off[r]*b)
                                used.add(r)
                                banned.add(u.index(g))
                            if not used & banned and len(used)<=limit:
                                records.append((seq,tuple(cards),used,banned))
                        ok=[set(),set()]
                        for x,y in product(records,repeat=2):
                            readers=x[2]|y[2]
                            if len(readers)>limit or readers & (x[3]|y[3]):
                                continue
                            pair=(x[1],y[1])
                            ok[1].add(pair)
                            if len(readers)==len(set(x[0]+y[0])):
                                ok[0].add(pair)
                        counts['switch_only']+=len(ok[1]-ok[0])
                        for pair in product(product(range(n),repeat=length),repeat=2):
                            for s in (0,1):
                                answers=[solve(pair,d,log,model,off,limit,s,i) for i in (0,1)]
                                assert answers[0][1]==answers[1][1] and answers[0][1]!=-2
                                assert (answers[0][0]=='pass')==(pair in ok[s])
                                counts['pairs']+=1
                                counts['pass']+=pair in ok[s]
                                counts['splits']+=sum(a[2] for a in answers)
    return counts

def sample(rng,lang,odd,pos,require=()):
    for attempt in range(10000):
        word=rng.choice(K.KEYWORDS)
        order,mark=literal_parameters(lang,word,odd)
        a,b=rng.choice((1,-1)),rng.randrange(83)
        off=[(a*r+b)%83 for r in range(83)]
        start=rng.randrange(83)
        slots=bank(D[start:]+D[:start],mark,off,pos)
        omits=[off[r] if f else 0 for r,f in zip(slots,mark)]
        if len(slots)==len(order) and all(any(mark[i] and off[r]==k for i,r in enumerate(slots)) for k in require):
            return order,slots,omits,off,(word,a,b,start)
    raise RuntimeError('bank missing')

def plants(sources):
    counts=Counter()
    details=[]
    for rep,lang,rev,odd,frame in product(range(3),range(2),range(2),range(2),(1,3)):
        rng=stream(f'plant{rep}{lang}{rev}{odd}{frame}')
        text,alpha=sources[lang]
        log=LOG[::-1] if rev else LOG
        model=moves(log)
        order,slots,omits,off,setting=sample(rng,lang,odd,model[0],[(5,0,1)[rep]])
        rows=[]
        expected=[]
        for h,n in enumerate(LENS):
            n-=frame-1
            q=rng.randrange(len(text)-n)
            letters=[order.index(alpha[i]) for i in text[q:q+n]]
            # Put all letters at the end of one panel and force a late revisit.
            if h==8:
                letters[-len(order)-1:-1]=range(len(order))
                letters[-1]=letters[0]
            row=encode(letters,slots,omits,model[1])
            assert not W.has_double(row)
            deck=D[:]
            for z,c in zip(letters,row):
                r=deck.index(c)
                assert r==slots[z]
                deck=swapped(deck,log,omits[z])
                assert c not in (deck[j] for j in slots)
            counts['characters']+=n
            counts['boundary_equal']+=row[0]==(K.C0[h] if frame==1 else 5)
            rows.append(row)
            expected.append(''.join(order[i] for i in letters))
        word,a,b,start=setting
        given=[rev,a,b,start,lang,K.KEYWORDS.index(word),odd]
        framed=[([K.C0[h],66,5][:frame]+row) for h,row in enumerate(rows)]
        result=literal([('test',D,framed,frame,given)])['test']
        assert [x[1] for x in result['readings']]==expected
        counts['literal_panels']+=len(expected)
        counts['packets']+=1
        counts['panels']+=9
        answers=[]
        for arm in ('full','per12','switch12'):
            for route in (0,1):
                tag,t,s=solve(rows if arm=='full' else [u[:12] for u in rows],D,log,model,off,
                              switch=arm=='switch12',route=route)
                assert tag=='pass',(setting,arm,route,tag,t,s)
                counts[arm+str(route)]+=s
                answers.append(s)
        details.append([rep,lang,rev,odd,frame,*setting,*answers])
    return dict(counts=counts,settings_and_splits=details)

def edits(sources):
    out=[]
    for lang,rev,odd,k in product(range(2),range(2),range(2),range(1,5)):
        text,alpha=sources[lang]
        model=moves(LOG[::-1] if rev else LOG)
        rng=stream(f'fork{lang}{rev}{odd}{k}')
        values=[]
        for j in range(2000):
            order,slots,omits,_,_=sample(rng,lang,odd,model[0])
            x,y=W.make_pair(rng,text,k)
            lut=[order.index(ch) for ch in alpha]
            a,b=[encode([lut[i] for i in p],slots,omits,model[1]) for p in (x,y)]
            assert a[:20]==b[:20] and a[20]!=b[20] and not W.has_double(a) and not W.has_double(b)
            diff=[i!=j for i,j in zip(a[20:],b[20:])]
            q=W.xq(diff,4)
            assert F.fork_length(a,b,20,4)==((40,True) if q is None else (q,False))
            values.append(q or 41)
        out.append([lang,rev,odd,k,statistics.median(values),sum(v<=4 for v in values),values.count(41)])
    return out

if __name__=='__main__':
    times={}
    out={}
    sources=list(books())
    for name,run in [('tiny',tiny),('plants',lambda:plants(sources)),('edits',lambda:edits(sources))]:
        t=process_time()
        out[name]=run()
        times[name]=process_time()-t
        print(name,times[name],out[name]['counts'] if name=='plants' else out[name],flush=True)
        save('checks.json',dict(cpu=times,**out))
