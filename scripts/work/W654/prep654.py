"""Necessary constraints from seven other panels, then the two altered ones."""
from itertools import permutations
from collections import Counter
from common654 import data, cpu, solve, save, digest
from filter654 import agree, records, emit

def variants(u):
    for j in range(6):
        for t in range(27):
            if t!=u[j]: yield j,t,u[:j]+[t]+u[j+1:]

def shifts(u):
    for j in range(6):
        short=u[:j]+u[j+1:]
        for g in range(6):
            if j==g: continue
            for t in range(27):
                v=short[:g]+[t]+short[g:]
                if v[:j]+v[j+1:]!=short: yield j,g,t,v

def banks(p,m,rev):
    for s,bs in records(p,m,rev):
        raw=[emit(b,s,m,r[30:],rev) for b,r in zip(bs,p['crib'])]
        yield s,bs,raw

def candidates(p,m,n,A,B,rev):
    counts=Counter()
    options=set()
    for a,(s,bs,x) in enumerate(A):
        for b,(v,ds,y) in enumerate(B):
            if any(agree(sum(x[:i]+x[i+1:],[]),sum(y[:i]+y[i+1:],[]),rev) for i in range(9)):
                raise AssertionError('single-panel masking possible')
            for i,z in permutations(range(9),2):
                U=sum([x[j] for j in range(9) if j not in (i,z)],[])
                V=sum([y[j] for j in range(9) if j not in (i,z)],[])
                if not agree(U,V,rev): continue
                counts['seven']+=1
                edits=[]
                for l,t,w in variants(p['crib'][i][30:]):
                    h=emit(bs[i],s,m,w,rev)
                    k=emit(ds[i],v,n,w,rev)
                    if agree(h+U,k+V,rev): edits.append((l,t,h,k))
                counts['prep']+=len(edits)
                if not edits: continue
                for j,g,u,w in shifts(p['crib'][z][30:]):
                    r=emit(ds[z],v,n,w,rev)
                    if not agree(x[z]+U,r+V,rev): continue
                    counts['shifts']+=1
                    for l,t,h,k in edits:
                        if agree(h+x[z]+U,k+r+V,rev):
                            options.add((i,30+l,t,z,30+j,30+g,u))
    return counts,options

def run():
    start=cpu()
    by={}
    for pair,(p,r) in enumerate(data(),1):
        moves=r['offers']
        if len(moves)==1: continue
        answers=[]
        for rev in (False,True):
            book={}
            times=Counter()
            total=Counter()
            for j,m in enumerate(moves,1):
                book[j],time=solve.timed(lambda:list(banks(p,m,rev)),limit=30)
                times[j]+=time
            allopts=set()
            for x,y in permutations(book,2):
                (c,choices),time=solve.timed(candidates,p,moves[x-1],moves[y-1],book[x],book[y],rev,limit=30)
                total.update(c)
                times[x]+=time
                allopts.update((x,y,*item) for item in choices)
            assert max(times.values())<30
            answers.append((total,sorted(allopts),times))
            print(pair,rev,total,len(allopts),max(times.values()),cpu()-start,flush=True)
        assert answers[0][:2]==answers[1][:2]
        counts,opts,_=answers[0]
        by[pair]=dict(counts=counts,count=len(opts),hash=digest(opts),options=opts if len(opts)<10000 else None,times=[a[-1] for a in answers])
        save('prep.json',dict(cpu=cpu()-start,rows=by))
if __name__=='__main__': run()
