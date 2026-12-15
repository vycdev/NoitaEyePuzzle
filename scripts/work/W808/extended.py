"""Replicate the conditional ranks with W796 rejection and check k sensitivity."""
from shared import BASE,TMP,OUT,seed,dump,digest,table
from controls import packet,scores,scale,label,rank
import json
import subprocess
import sys
import time

def run(lang):
    info={}
    data={}
    for phase,n,target in [('ref',23000,4999),('own',2800,500),('fixed',2800,500)]:
        start=time.monotonic()
        name='ext'+phase+lang
        path=TMP/(name+'.counts')
        with path.open('wb') as g:
            p=subprocess.run([TMP/'extended',str(27 if lang=='EN' else 30),str(n),str(target),
                              str(int(phase=='fixed')),str(seed('class',phase,lang))],
                input=b''.join(map(bytes,BASE))+(TMP/(name+'.bin')).read_bytes(),stdout=g,stderr=subprocess.PIPE)
        if p.returncode:raise RuntimeError(p.stderr)
        totals=[list(map(int,r.split())) for r in p.stderr.splitlines()]
        cells=[[] for _ in range(40)]
        for cell,*v in packet.iter_unpack(path.read_bytes()):
            s=scores(v)
            vals=cells[cell]
            idx=2*(cell%2)+(len(vals)//2)%2
            vals.append(s[idx] if phase=='ref' else max(s))
        assert [len(v) for v in cells]==[r[0] for r in totals]
        for j,c in enumerate(cells):
            data.setdefault(((2,3,4,6,8)[j//8],label(lang,j%8)),{})[phase]=c
        info[phase]=dict(digest(path),totals=totals,seconds=round(time.monotonic()-start,3))
        print(lang,phase,min(map(len,cells)),info[phase]['seconds'],flush=True)
    s=max(json.loads((OUT/'eyes.json').read_text())['data']['eyes']['scores'])
    detail=[]
    for (k,name),v in data.items():
        ref=sorted(v['ref'])
        if [len(v[x]) for x in ('ref','own','fixed')]!=[4999,500,500]:
            detail.append([k,name,'UNKNOWN'])
            continue
        r=rank(ref,s)
        a,b=[sum(rank(ref,x)<=50 for x in v[phase]) for phase in ('own','fixed')]
        assert [a,b]==[sum(x<ref[49] for x in v[phase]) for phase in ('own','fixed')]
        detail.append([k,name,r,a,b,ref[9],ref[49],ref[2499],int(a<=10 and b>=450)])
    table('extended'+lang+'.tsv','k law rank own fixed cut002 cut01 median power'.split(),detail)
    dump('extended'+lang+'.json',info)
    for k in (2,3,4,6,8):
        rows=[r for r in detail if r[0]==k]
        if all(len(r)>3 for r in rows):
            print(k,lang,max(r[2] for r in rows),max(r[3] for r in rows),min(r[4] for r in rows),sum(r[-1] for r in rows))

if __name__=='__main__':run(sys.argv[1])
