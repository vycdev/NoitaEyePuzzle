"""Both randomization arms and all 16 lower comparisons, including batch controls."""
from shared import BASE,TMP,OUT,seed,W,ind,I,dump,table,digest
from controls import packet,scores,counts,scale,label,rank
import json
import struct
import subprocess
import time
from fractions import Fraction

names=['D9-even','D9-low','D-even','D-low']
def samples():
    for kind in ['body','head']:
        for j in range(8):
            tag=kind+str(j)
            pi=ind.perm(83 if kind=='body' else 74,ind.mt(seed('batch',tag)))
            if kind=='body':
                yield tag,[[r[0]]+[pi[g] for g in r[1:]] for r in W.EYES],BASE
            else:
                yield tag,W.EYES,[[B[i] for i in pi] for B in BASE]
    yield 'eyes',W.EYES,BASE

def describe(v):
    rows=[]
    for m in range(4):
        for j,(n,h,g,x,a,y) in enumerate(counts(v)[6*m:6*m+6]):
            rows.append([names[m],2*j+2,n,h,g,x,a,y,h-a,x-y])
    table('lags.tsv','split lag N H G J Hfirst Jfirst Hinterior Jinterior'.split(),rows)

def comparison(tag,rows,B,ref,power):
    p=TMP/(tag+'.nulls')
    with p.open('wb') as f:
        subprocess.run([TMP/'nulls','1999',str(seed('head',tag)),str(seed('body',tag))],
            input=b''.join(map(bytes,B+rows)),stdout=f,check=True)
    records=list(struct.iter_unpack('<144H',p.read_bytes()))
    assert len(records)==3999
    obs=scores(records[0])
    x=max(obs)
    arms=[[max(scores(v)) for v in group] for group in (records[1:2000],records[2000:])]
    upper=[1+sum(y>=x for y in arm) for arm in arms]
    lower={k:rank(r,x) for k,r in ref.items()}
    result='UNCLEAR'
    if power:
        if max(upper)<=20:
            result='SIGNAL'
        elif max(lower.values())<=50:
            result='NOTHING'
    if tag=='eyes':
        describe(records[0])
        dump('nulls.json',dict(head=arms[0],body=arms[1],scale=scale))
    r=dict(digest(p),scores=obs,upper=upper,lower=lower,decision=result)
    print(tag,[round(x/scale,5) for x in obs],upper,max(lower.values()),result,flush=True)
    return r

def reference():
    ref={}
    for lang in ['EN','FI']:
        for cell,*v in packet.iter_unpack((TMP/('reference'+lang+'.counts')).read_bytes()):
            a=ref.setdefault(label(lang,cell),[])
            a.append(scores(v)[2*(cell%2)+(len(a)//2)%2])
    return {k:sorted(v) for k,v in ref.items()}

def main(batch):
    start=time.monotonic()
    ref=reference()
    power=json.loads((OUT/'practice.json').read_text())['power']
    out={}
    for tag,rows,B in samples():
        if batch==(tag!='eyes'):
            out[tag]=comparison(tag,rows,B,ref,power)
    dump('batch.json' if batch else 'eyes.json',dict(seconds=round(time.monotonic()-start,3),data=out))
if __name__=='__main__':
    import sys
    assert sys.argv[1] in ('batch','eyes')
    main(sys.argv[1]=='batch')
