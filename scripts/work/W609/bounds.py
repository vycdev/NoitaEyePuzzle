"""Bit-parallel membership checks of W609 piece permutations."""
import itertools
import json
import re
import subprocess
import time
from functools import lru_cache
import screen as sc
from audit609 import read

SEG = [range(i,j) for i,j in zip([0,10,11,17,24,25],[10,11,17,24,25,26])]
PUNCT = """.,!?:;'"-()"""
MODES = [(sign,'free',None,h) for sign in (1,-1) for h in (0,1)] + [
    (sign,side,phase,0) for sign in (1,-1) for side in ('source','source_reset','wire','wire_reset')
    for phase in range(6)]
RUN = re.compile('1+')


def route(n,order,bits):
    return [s for j in order for s in SEG[j][::-1 if bits & [1,0,2,4,0,0][j] else 1] if s<n]


def test(mode,v,a,s,t):
    sign,side,phase,h = mode
    if side=='free':
        shifts = sc.CUT
    else:
        pos = t if side.startswith('wire') else s
        shifts = (sc.CUT[((0 if side.endswith('reset') else a)+pos+phase)%6],)
    return any(x<30 or (h and (sc.A[x].islower() or sc.A[x] in PUNCT))
               for x in ((v-sign*k)%83 for k in shifts))


def plants():
    count=0
    for i,mode in enumerate(MODES):
        order=list(itertools.permutations(range(6)))[(i*137)%720]
        for n in range(78,104):
            for a in range(0,n,26):
                r=route(min(n-a,26),order,i%8)
                assert sorted(r)==list(range(min(n-a,26)))
                for t,s in enumerate(r):
                    b=0 if 'reset' in mode[1] else a
                    q=(s if 'source' in mode[1] else t)+b+(mode[2] or 0)
                    x=(a+7*s+i)%30
                    assert test(mode,(x+mode[0]*sc.CUT[q%6])%83,a,s,t)
            count+=1
    return count


def main():
    start=time.perf_counter()
    print('plants',plants(),flush=True)
    p=[v[2:] for v in read()]
    assert sc.eyes()[2]==p
    inp=''.join(' '.join(map(str,[len(row)]+row))+'\n' for row in p)
    records = iter(subprocess.check_output(['generated/work_W609/bounds'],input=inp.encode()).splitlines())
    print('native and plants',time.perf_counter()-start,flush=True)
    blocks={}
    for j,row in enumerate(p):
        for a in range(0,len(row),26):
            data=row[a:a+26]
            blocks.setdefault(len(data),[]).append((j,a,data))

    @lru_cache(None)
    def slot(size,s,t):
        out=[0]*len(MODES)
        for j,a,data in blocks[size]:
            for i,mode in enumerate(MODES):
                if test(mode,data[t],a,s,t):
                    out[i]|=1<<(160*j+a+s)
        return out

    @lru_cache(None)
    def chunk(size,r):
        return list(map(sum,zip(*(slot(size,s,t) for t,s in enumerate(r)))))
    agg=[]
    for i in range(len(MODES)):
        agg.append(dict(maxima=[0]*4,two20=0,all30=0,perPanel=[0]*9))
    totals=[]
    for order in itertools.permutations(range(6)):
        for mask in range(8):
            groups=[chunk(n,tuple(route(n,order,mask))) for n in blocks]
            for i,col in enumerate(zip(*groups)):
                bits=sum(col)
                row=format(bits,'01440b')[::-1]
                total=row.count('1')
                runs=[max(map(len,RUN.findall(row[j:j+160])),default=0) for j in range(0,1440,160)]
                assert [total]+runs==list(map(int,next(records).split())),(i,order,mask)
                a=agg[i]
                if (order==tuple(range(6)) and mask==0 and i<4):
                    totals.append([row[j:j+160].count('1') for j in range(0,1440,160)])
                a['perPanel']=list(map(max,a['perPanel'],runs))
                v=sorted(runs,reverse=True)[:3]+[total]
                a['maxima']=list(map(max,a['maxima'],v))
                a['two20']+=v[1]>=20
                a['all30']+=total==1018
    assert next(records,None) is None
    for group in (agg[:1],agg[1:2],agg[2:3],agg[3:4],agg[4:]):
        print(list(map(max,zip(*(a['maxima'] for a in group)))),sum(a['two20'] for a in group))
    print(totals)
    (sc.OUT/'bounds.json').write_text(json.dumps(dict(modes=MODES,counts=totals,stats=agg))+'\n')
    print('seconds',time.perf_counter()-start)


if __name__=='__main__':
    main()
