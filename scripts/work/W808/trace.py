"""Mechanism and repeat-count stress checks on the primary reference packets."""
import struct,time,subprocess,json
from shared import TMP,OUT,dump,table,seed,digest
from controls import packet,scale,units,counts,scores,label
from target import names
from statistics import median

def split(v):
    a=b=0
    for (n,h,g,j,h1,j1),unit in zip(v,units):
        a+=(n*j1-g*h1)*unit
        b+=(n*(j-j1)-g*(h-h1))*unit
    return a,b

def main():
    eye=struct.unpack('<144H',(TMP/'eyes.nulls').read_bytes()[:288])
    best=max(scores(eye))
    observed=[]
    for i,name in enumerate(names):
        rows=counts(eye)[6*i:6*i+6]
        a,b=split(rows)
        assert a+b==scores(eye)[i]
        observed.append([name,*map(sum,zip(*rows)),a,b])
    table('parts.tsv','split N H G J Hfirst Jfirst excessFirst excessOther'.split(),observed)
    output=[]
    info={}
    for lang in ['EN','FI']:
        start=time.monotonic()
        path=TMP/(lang+'.trace')
        with (TMP/('reference'+lang+'.bin')).open('rb') as f,path.open('wb') as g:
            subprocess.run([TMP/'trace',str(27 if lang=='EN' else 30),str(seed('transport','reference',lang))],stdin=f,stdout=g,check=True)
        cells=[[] for _ in range(8)]
        records=struct.iter_unpack('<B30H',path.read_bytes())
        for cell,*v in packet.iter_unpack((TMP/('reference'+lang+'.counts')).read_bytes()):
            idx=2*(cell%2)+(len(cells[cell])//2)%2
            s=scores(v)[idx]
            z,*values=next(records)
            assert z==cell
            r=counts(v)[6*idx:6*idx+6]
            a,b=split(r)
            assert a+b==s
            sameExcess=0
            traces=[values[i:i+5] for i in range(0,30,5)]
            for (n,h,g,j,h1,j1),(same,clean,back,other,diff),unit in zip(r,traces,units):
                assert clean+back+diff==j and clean+back<=same and same+other+diff<=h
                sameExcess+=(n*(clean+back)-g*same)*unit
            cells[cell].append([s,a,b,sameExcess,s-sameExcess,*map(sum,zip(*r)),*map(sum,zip(*traces))])
        assert next(records,None) is None
        for cell,rows in enumerate(cells):
            assert len(rows)==4999
            low=sorted(rows,key=lambda x:x[7])[:499]
            means=[round(sum(x)/len(rows)/(scale if j<5 else 1),5) for j,x in enumerate(zip(*rows))]
            output.append([label(lang,cell),*means,low[0][7],low[-1][7],sum(x[7]<=45 for x in rows),
                round(median(x[0] for x in low)/scale,5),sum(x[0]<=best for x in low)])
        info[lang]=dict(digest(path),seconds=round(time.monotonic()-start,3))
    table('mechanism.tsv',('law score first other sameExcess diffExcess N H G J Hfirst Jfirst same cleanSame '
        'backSame cleanDifferent hitDifferent minG decileG countLE45 lowMedian lowHits').split(),output)
    dump('trace.json',info)
if __name__=='__main__':main()
