"""Follow-up 9. Conditional simulation under uniform feasible common moves."""
from average import LABELS
from spread import input_row,COLS
import core as c
from fractions import Fraction
import csv
import json
import subprocess
import time

DEN = (417695,415862,164125)


def calibration():
    tic = time.monotonic()
    p = subprocess.Popen([str(c.TMP/'mixture')],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    p.stdin.write(b''.join(map(bytes,c.BASE)))
    laws = {}
    tries = {}
    redraw = audit = declined = 0
    for lang in ('EN','FI'):
        for phase,n in [('ref',4999),('validation',500)]:
            v = {(lang,q,k,f,b):[] for q,k,f in COLS for b in (0,1)}
            i = 0
            while min(map(len,v.values()))<n:
                check = i%200==0
                packet,misses,rejected = input_row(check,lang,'conditionalMean-'+phase+'-'+str(i))
                p.stdin.write(packet)
                p.stdin.flush()
                out = list(map(int,p.stdout.readline().split()))
                assert len(out)==48
                redraw+=misses
                declined+=rejected
                for j,(q,k,f) in enumerate(COLS):
                    accept,u,w = out[j*3:j*3+3]
                    for b in (0,1):
                        a = v[lang,q,k,f,b]
                        if accept & (1<<b):
                            audit+=check
                            if len(a)<n:
                                a.append((u,w))
                i+=1
                if i%2500==0:
                    print(lang,phase,i,min(map(len,v.values())),round(time.monotonic()-tic,2),flush=True)
                if time.monotonic()-tic>885:
                    p.stdin.close()
                    p.wait()
                    raise TimeoutError('mixture')
            tries[lang+phase]=i
            for key,vals in v.items():
                laws.setdefault(key,[]).append(vals)
    p.stdin.close()
    assert p.wait()==0
    print(tries,redraw,declined,audit,round(time.monotonic()-tic,2),flush=True)
    return laws,dict(tries=tries,infeasible=redraw,declined=declined,transported=audit)


def evaluate(laws,info):
    def maxima(raw):
        return [max(Fraction(x,DEN[i%3]) for i,x in enumerate(raw) if (i%3==2)==late)
                for late in (False,True)]
    with (c.OUT/'average.tsv').open() as f:
        fixed,batch = [],[]
        for r in csv.DictReader(f,delimiter='\t'):
            if not r['tag'].startswith('T'):
                controls=fixed if r['tag'].startswith('U') else batch
                controls.append(maxima([int(r[z+'.'+y]) for z in LABELS for y in ('c1','c3','late')]))
    assert len(fixed)==500 and len(batch)==16
    eye = maxima(json.loads((c.OUT/'average.json').read_text())['nums'])
    summary = []
    detail = []
    for k in (1,2,4,8):
        worst,low,rejections = [0,0],[None,None],[0,0]
        for (lang,q,m,f,b),(ref,own) in sorted(laws.items()):
            if k!=m:
                continue
            assert len(ref)==4999 and len(own)==500
            group=[lang,q,k,f,b]
            for j,den in enumerate([DEN[f==3],DEN[2]]):
                null=sorted(x[j] for x in ref)
                rank=1+sum(x*eye[j].denominator<=eye[j].numerator*den for x in null)
                worst[j]=max(worst[j],rank)
                cut=Fraction(null[11],den)
                low[j]=min(low[j],cut) if low[j] is not None else cut
                rejects=sum(x[j]<null[11] for x in own)
                rejections[j]+=rejects
                group += [rank,rejects,null[0],null[11],null[2499]]
            detail.append(group)
        flags = [sum(all(score<v for score,v in zip(pair,low)) for pair in ctrl) for ctrl in (fixed,batch)]
        summary.append([k,*worst,*rejections,*flags])
        print(summary[-1], [float(v/6806) for v in low])
    c.m.table('mixture.tsv','lang q k frame B'.split()+
              [f'{h}_{v}' for h in ('full','late') for v in ('rank','reject','min','cut','median')],detail)
    c.m.dump('mixture.json',dict(info,summary=summary))


if __name__=='__main__':
    evaluate(*calibration())
