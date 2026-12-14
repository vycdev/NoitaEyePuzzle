"""One-sided descriptive calibration for the full interleaving/subsequence menu."""
from collections import Counter
import json
from subprocess import Popen,PIPE
import sys
from time import monotonic
from lattice import TMP, flags, vectors
from weave import OUT, TEXT, WORDS, ARMS, panels, rng, draw, scramble, route, check_hit, pattern
from routes import bitpath, encode

ORDER='E3 E4 W3 W4 E5 W2 E2 E1 W1'.split()


def packet(arm,i,p):
    r=rng(arm,i)
    if arm=='N12':
        return TEXT,draw(p,r)[0]
    return tuple(map(''.join,scramble(r))),p


def query(proc,tracks,p):
    args=[*tracks,len(p)]
    names=[n for n in ORDER if n in p]
    for n in names:
        args.extend([len(p[n])-1,*p[n][1:]])
    proc.stdin.write(' '.join(map(str,args))+'\n')
    proc.stdin.flush()
    line=list(map(int,proc.stdout.readline().split()))
    first,*data,nmask,cases,tests=line
    example=None
    if first>=0:
        n=names[first]
        mask,*pos=data
        path=bitpath(mask,31)
        assert len(pos)==len(set(pos))==31 and pos==sorted(pos) and pos[-1]-pos[0]<79
        assert path.count(0)==13
        t=encode(tracks,path,0)
        wire=[p[n][j] for j in pos]
        assert min(pos)>0 and pattern(t)==pattern(wire)
        check_hit(wire,[(l,c,b) for c,l,b in t],path,tuple((s,) for s in tracks))
        example=[n,''.join(map(str,path)),pos]
    else:
        assert cases==len(p)*nmask
    return [nmask,cases,tests,example]


def controls(proc,p):
    real=query(proc,TEXT,p)
    assert real[-1][0]=='E3' and real[-1][2][-1]-real[-1][2][0]==78
    assert real[0]==5744
    for i in range(24):
        r=rng('quick',i)
        path=list(route(*ARMS[i%8][:2]))
        if i>=4:
            r.shuffle(path)
        v=[66]+list(range(32,32+min(50,35+i)))
        pos=sorted(r.sample(range(1,len(v)),31))
        for j,c in zip(pos,pattern(encode(TEXT,path,0))):
            v[j]=c
        assert query(proc,TEXT,{'E3':v})[-1]
    assert not query(proc,TEXT,{'E3':range(80)})[-1]
    return real


def main(arm):
    start=monotonic()
    p=panels()
    proc=Popen([str(TMP/'quick')],stdin=PIPE,stdout=PIPE,text=True)
    data=[]
    try:
        if arm=='N12':
            print('actual and plants',controls(proc,p),monotonic()-start,flush=True)
        for i in range(1,200):
            tracks,v=packet(arm,i,p)
            row=query(proc,tracks,v)
            if i==1:
                assert row[0]==len(vectors(tracks))
            data.append(row)
            if i<=5 or i%20==0 or i==199:
                print(arm,i,row[:3],sum(x[-1]!=None for x in data),monotonic()-start,flush=True)
                (OUT/(arm+'.json')).write_text(json.dumps(dict(rows=data,seconds=monotonic()-start),
                                                            separators=(',',':'))+'\n')
    finally:
        proc.stdin.close()
        assert proc.wait()==0


if __name__=='__main__':
    main(sys.argv[1])
