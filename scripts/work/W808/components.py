"""Reconcile clean and touched return contributions against the original score."""
import csv,struct
from shared import OUT,TMP,table
from controls import packet,units,scale,label,scores

def main():
    with (OUT/'mechanism.tsv').open() as f:
        summary={row['law']:row for row in csv.DictReader(f,delimiter='\t')}
    result=[]
    for lang in ('EN','FI'):
        source=struct.iter_unpack('<B30H',(TMP/(lang+'.trace')).read_bytes())
        totals=[[[0,0,0] for _ in range(4)] for _ in range(8)]
        counts=[0]*8
        for cell,*u in packet.iter_unpack((TMP/('reference'+lang+'.counts')).read_bytes()):
            c,*v=next(source)
            assert c==cell
            m=2*(cell&1)+counts[cell]//2%2
            counts[cell]+=1
            score=0
            for j in range(6):
                k=36*m+6*j
                n,h,g,x=u[k:k+4]
                same,clean,back,other,diff=v[5*j:5*j+5]
                groups=[(clean,clean),(same-clean,back),(other,0),(h-same-other,diff)]
                assert sum(r[0] for r in groups)==h and sum(r[1] for r in groups)==x
                for accum,(z,y) in zip(totals[cell],groups):
                    assert 0<=y<=z
                    dx=(y*n-z*g)*units[j]
                    score+=dx
                    accum[0]+=z
                    accum[1]+=y
                    accum[2]+=dx
            assert score==scores(u)[m]
        assert next(source,None) is None and counts==[4999]*8
        for c,groups in enumerate(totals):
            name=label(lang,c)
            for tag,(h,x,s) in zip(('same-clean','same-touched','different-clean','different-touched'),groups):
                result.append([name,tag,h,x,s,round(s/scale/4999,6)])
            assert round(sum(g[2] for g in groups)/scale/4999,5)==float(summary[name]['score'])
    table('components.tsv','law group H J excess_numerator mean_excess'.split(),result)

if __name__=='__main__':main()
