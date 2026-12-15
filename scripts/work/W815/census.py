"""Marked-pattern counts, including the four-face and clean-core restrictions."""
from ctypes import CDLL, c_int, c_char_p, POINTER
from collections import Counter
import json
from data815 import TMP, OUT, L, select, model
from search import positions, extract, cap, verify
from run import Timer, save
import short

lib=CDLL(str(TMP/'census.so'))
ptr=POINTER(c_int)
lib.census.argtypes=[c_char_p,c_int,c_int,c_int,c_int,ptr,ptr,ptr]
lib.census.restype=None


def focus_cases():
    info=json.loads((OUT/'focus.json').read_text())['cases']
    yield 'eyes', L.EYES, None, info['eyes']
    for i in (0,124):
        args=('FI',50,i,'agreement')
        tx,org,p,t,key=short.make(*args)
        texts=short.variant(tx,org,p,t,'short',*args)
        yield 'FI50_'+str(i), model.encode(texts,key), texts, info['FI50_'+str(i)]


def known(texts,where,n):
    costs=[]
    assigned=[[] for _ in where]
    for j in range(n):
        obs=[texts[p][c-1+j] for p,c in where]
        letter,freq=Counter(obs).most_common(1)[0]
        costs.append(4-freq)
        if freq>=3:
            for i,x in enumerate(obs):
                if x!=letter:
                    assigned[i].append(j)
    okay=max(costs)<=1 and all(len(r)<=1 for r in assigned)
    return okay,sum(costs),max(costs),tuple(r[0] if r else -1 for r in assigned)


def census(rows,left,alt,faces):
    n=len(rows[0])
    counts=(c_int*40)()
    freq=(c_int*(4*(n+1)))()
    first=(c_int*5)()
    lib.census(b''.join(rows),n,left,alt,faces,counts,freq,first)
    assert sum(counts[15:20])==first[0]
    return tuple(counts),tuple(freq),tuple(first)


def run():
    timer=Timer()
    results={}
    for name,ct,tx,info in focus_cases():
        anchors=select(ct)[0]
        assert len(anchors)==1
        loc=next(iter(anchors))
        pair,common,full=info['maxima']
        data={}
        for n in range(35,pair+2):
            faces=n in (35,full)
            totals=Counter()
            counts=[0]*40
            edits=[Counter() for _ in range(4)]
            starts=[]
            for w in positions(ct,loc,n):
                left=loc[0][1]-w[0][1]
                rows=extract(ct,w,n)
                freq,marks,first=census(rows,left,0,faces)
                assert census(rows,left,1,faces)==(freq,marks,first)
                for k,v in enumerate(freq):
                    counts[k]+=v
                rec=dict(left=left)
                if tx:
                    ok,cost,worst,cuts=known(tx,w,n)
                    rec.update(legal=ok,min_edits=cost,worst=worst)
                    if ok:
                        verify(rows,cuts)
                for j,tag in enumerate(('pair','all_faces','joint','full')):
                    if j==1 and not faces:
                        continue
                    for a,prefix in enumerate(('','clean_')):
                        m=sum(freq[20*a+5*j:20*a+5*j+5])
                        rec[prefix+tag]=m
                        totals[prefix+tag]+=int(m>0)
                if first[0]:
                    verify(rows,tuple(first[1:]))
                    for i,(p,c) in enumerate(w):
                        for h,v in enumerate(marks[i*(n+1):(i+1)*(n+1)]):
                            if v:
                                edits[i][h+c-1 if h else -1]+=v
                starts.append(rec)
            assert all(sum(x.values())==sum(counts[15:20]) for x in edits)
            assert all(bool(totals[tag])==(n<=limit) for tag,limit in zip(('pair','joint','full'),info['maxima']))
            witnesses={k:counts[j:j+5] for a,prefix in enumerate(('','clean_'))
                       for i,t in enumerate(('pair','all_faces','joint','full')) if i!=1 or faces
                       for j,k in [(20*a+5*i,prefix+t)]}
            data[n]=dict(placements=totals,counts=witnesses,by_start=starts,
                         edits=[sorted(c.items()) for c in edits])
            print(name,n,{k:sum(v) for k,v in witnesses.items()},timer.end()['cpu'],flush=True)
        results[name]=data
        save('census',dict(cases=results,timing=timer.end()))


if __name__=='__main__':
    cap()
    run()
