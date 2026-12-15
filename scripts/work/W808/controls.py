"""Run and check the signed reference, own and fixed-direction packets before target."""
import subprocess
import time
import struct
import bisect
import math
from fractions import Fraction
from shared import TMP,OUT,dump,table,seed,digest

total=[1027-9*(50+d) for d in range(2,13,2)]
scale=math.lcm(*total)
units=[scale//n for n in total]
packet=struct.Struct('<B144H')
def counts(v):
    return [v[i:i+6] for i in range(0,144,6)]
def scores(v):
    out=[]
    for i in range(0,144,36):
        s=0
        for j in range(6):
            k=i+6*j
            n,h,g,x,h1,x1=v[k:k+6]
            assert n==total[j] and 0<=x1<=min(h1,x,g) and 0<=x-x1<=h-h1
            s+=(x*n-g*h)*units[j]
        out.append(s)
    return out

def label(lang,cell):
    return f"{lang}-{(50,100)[cell//4]}-c{1+(cell&2)}-"+('D' if cell%2 else 'D9')

def rank(ref,s):
    return 1+bisect.bisect_right(ref,s)

def run():
    data={}
    info={}
    for lang in ('EN','FI'):
        for phase,n,target in [('reference',5450,4999),('own',600,500),('fixed',600,500)]:
            tic=time.monotonic()
            name=phase+lang
            path=TMP/(name+'.counts')
            with (TMP/(name+'.bin')).open('rb') as f, path.open('wb') as g:
                p=subprocess.run([TMP/'practice',str(27 if lang=='EN' else 30),str(n),
                    str(target),str(int(phase=='fixed')),str(seed('transport',phase,lang))],
                    stdin=f,stdout=g,stderr=subprocess.PIPE)
            if p.returncode:
                raise RuntimeError(p.stderr)
            cells=[[] for _ in range(8)]
            for cell,*v in packet.iter_unpack(path.read_bytes()):
                s=scores(v)
                vals=cells[cell]
                idx=2*(cell%2)+(len(vals)//2)%2
                vals.append(s[idx] if phase=='reference' else max(s))
            for cell,vals in enumerate(cells):
                assert len(vals)==target
                data.setdefault(label(lang,cell),{})[phase]=vals
            info[name]=dict(digest(path),seams=list(map(int,p.stderr.split())),seconds=round(time.monotonic()-tic,3))
            print(name,info[name],flush=True)
    summ=[]
    for law,c in data.items():
        ref=sorted(c['reference'])
        cut=ref[49]
        own,fixed=([rank(ref,s)<=50 for s in c[phase]] for phase in ('own','fixed'))
        assert sum(own)==sum(x<cut for x in c['own']) and sum(fixed)==sum(x<cut for x in c['fixed'])
        summ.append([law,ref[0],cut,ref[2499],sum(own),sum(fixed),sum(fixed[::2]),sum(fixed[1::2])])
        print(law,[round(x/scale,4) for x in summ[-1][1:4]],*summ[-1][4:])
    table('controls.tsv','law min cut median own fixed forward backward'.split(),summ)
    dump('practice.json',dict(info=info,scale=scale,power=all(a<=10 and b>=450 for _,_,_,_,a,b,*_ in summ)))

if __name__=='__main__':
    run()
