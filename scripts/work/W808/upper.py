"""Measure positive detection, using a certified crossing bound on early misses."""
from shared import TMP,OUT,table,dump,seed,digest
from controls import packet,scores,label
from target import reference
import sys,time,subprocess
from collections import Counter

def run(lang):
    refs=reference()
    info={}
    output=[]
    start=time.monotonic()
    for phase in ('own','fixed'):
        tic=time.monotonic()
        path=TMP/('positive'+phase+lang+'.tsv')
        with (TMP/(phase+lang+'.bin')).open('rb') as f,path.open('wb') as g:
            subprocess.run([TMP/'upper',str(27 if lang=='EN' else 30),str(int(phase=='fixed')),
                 str(seed('transport',phase,lang)),str(seed('positive',phase,lang))],stdin=f,stdout=g,check=True,
                 timeout=1200-(tic-start))
        groups=[Counter() for _ in range(8)]
        records=packet.iter_unpack((TMP/(phase+lang+'.counts')).read_bytes())
        for line in path.read_text().splitlines():
            cell,*data=map(int,line.split())
            code,*v=next(records)
            assert cell==code and scores(v)==data[:4]
            best=max(data[:4])
            h,a,b,c=data[4:]
            g=groups[cell]
            assert h==1999 or a==20
            assert b==1999 or c==20
            assert 0<=a<=20 and 0<=c<=20
            ok=max(a,c)<20
            low=best<refs[label(lang,cell)][49]
            g['upper']+=ok
            g['lower']+=low
            g['both']+=ok and low
            g['head']+=a<20
            g['body']+=c<20
            g['top']+=phase=='own' and data[2*(cell%2)+(g['n']//2)%2]==best
            g['n']+=1
            g['draws']+=h+b
        assert next(records,None) is None
        for cell,g in enumerate(groups):
            assert g['n']==500
            output.append([phase,label(lang,cell)]+[g[k] for k in 'head body upper lower both top draws'.split()])
        info[phase]=dict(digest(path),seconds=round(time.monotonic()-tic,3))
        print(lang,phase,info[phase],[g['upper'] for g in groups],flush=True)
    table('positive'+lang+'.tsv','phase law head body upper lower both top draws'.split(),output)
    dump('positive'+lang+'.json',info)
if __name__=='__main__':run(sys.argv[1])
