"""Fresh maximum-to-maximum check of the two borderline larger-menu comparisons."""
from shared import TMP,OUT,table,dump,seed,digest
from draw import generate
from controls import rank,scale
import subprocess,json,time

def run():
    start=time.monotonic()
    info={}
    data={}
    for phase,n,target in [('ref',52000,49999),('own',5400,5000),('fixed',5400,5000)]:
        tic=time.monotonic()
        name='margin'+phase
        src=TMP/(name+'EN.bin')
        result=generate(name,n,'EN')
        print(phase,'draws',result,flush=True)
        dst=TMP/(name+'.tsv')
        with src.open('rb') as f,dst.open('wb') as g:
            p=subprocess.run([TMP/'margin',str(n),str(target),str(int(phase=='fixed')),
                  str(seed('margin','split',phase)),str(seed('margin','pi',phase))],stdin=f,stdout=g,stderr=subprocess.PIPE,
                  timeout=1320-(time.monotonic()-start))
        if p.returncode:raise RuntimeError(p.stderr)
        src.unlink()
        data[phase]={1:[],3:[]}
        for row in dst.read_text().splitlines():
            frame,x,y,j,ties=map(int,row.split())
            assert x<=y
            data[phase][frame].append((x,y))
        assert all(len(v)==target for v in data[phase].values())
        info[phase]=dict(digest(dst),draws=result,seconds=round(time.monotonic()-tic,3),seams=list(map(int,p.stderr.split())))
        print(phase,info[phase],flush=True)

    s=json.loads((OUT/'affine.json').read_text())['data']['eyes']['best']
    output=[]
    for f in (1,3):
        raw,full=map(sorted,zip(*data['ref'][f]))
        own=sum(rank(full,x)<=500 for _,x in data['own'][f])
        a,b,c=[sum(x<full[j-1] for _,x in data['fixed'][f]) for j in (440,500,560)]
        assert b==sum(rank(full,x)<=500 for _,x in data['fixed'][f])
        output.append([f,rank(raw,s),rank(full,s),full[499],own,a,b,c,int(own<=100 and b>=4500)])
        print(output[-1])
    table('margin.tsv','frame splitRank maxRank cut own fixed440 fixed500 fixed560 power'.split(),output)
    dump('margin.json',info)

if __name__=='__main__':run()
