"""Reconcile reduced-mask comparisons and compute certificate margins."""
import sys
import time
import subprocess
from collections import defaultdict
from openscan import data,jobs
from price import SIZES,CAPS,PENALTY
from draws import *
from ablate import masked


def scalar_input():
    return ''.join(' '.join(map(str,[i,j,len(t),*t]))+'\n' for i,j,t in data())


def scan(back):
    name='converse_back' if back else 'converse'
    with (BULK/(name+'.dat')).open('w') as stream:
        subprocess.run([str(BULK/'converse')]+(['back'] if back else []),
                       input=scalar_input(),text=True,stdout=stream,check=True)


def paired(first,second,size):
    rec=[]
    stats=[]
    for name in (first,second):
        p=BULK/(name+'.dat')
        lines=p.read_text().splitlines()
        assert len(lines)==size+1
        stats.append(dict(file=pin(p),cpu=float(lines.pop())))
        rec.append([list(map(int,t.split())) for t in lines])
    assert [r[:7] for r in rec[0]]==[r[:7] for r in rec[1]]
    return rec,stats


def reduced_examples(tags,keys,rows):
    count=0
    for i,(a,b,rail,d) in enumerate(keys):
        lut={}
        for band,row in enumerate(rows[4*i:4*i+4]):
            song,t,p,q=row[7:11]
            if not song:
                assert tuple(row[:7])==CAPS
                continue
            if not lut:
                def f(r,w):
                    return (w+d*r if rail else r+d*w)%82
                for r in range(82):
                    for w in range(82):
                        s=w+b*r
                        lut[f(r,w),f(r+a*s,s)]=((r-a*w)%82,w)
            u,v=lut[p,q]
            text=tags[band,song]
            before=running.mix(text[t%2:t],(a,b))
            if before:
                u,v=(u+before[-2])%82,(v+before[-1])%82
            block=text[t:t+110]
            z=audit.scan(block,a,b,False,(u,v))
            trial=(a,b-d) if rail else (-d,b)
            # Replay the reduced inverse beginning with the prescribed carry.
            out=masked([u,v]+z,trial,1 if rail else 2,True)[2:]
            bad=[v>=29 for v in out[rail::2]]
            assert any(len(block)>=2*m and val<cap and
                       val==sum(x or y for x,y in zip(bad[:m-1],bad[1:m]))
                       for m,val,cap in zip(SIZES,row,CAPS))
            count+=1
    return count


def converse_examples(tags,keys,rows):
    count=0
    for i,(a,b,mode,trial) in enumerate(keys):
        for band,row in enumerate(rows[4*i:4*i+4]):
            song,t,h,k,v=row[7:]
            if not song:
                assert tuple(row[:7])==CAPS
                continue
            length=SIZES[k]-2
            # Only the active component of the preceding pair matters.
            text=tags[band,song][t%2:t+2*length]
            u,w=(h,0) if mode==1 else (0,h)
            z=[]
            for x,y in zip(text[::2],text[1::2]):
                x+=u if mode==1 else 0
                y+=w if mode==2 else 0
                u,w=(x+a*y)%82,(b*x+(1+a*b)*y)%82
                z.extend((u,w))
            alt=(a,trial) if trial<=8 else (trial-8,b)
            assert all(x in range(1,9) for x in alt)
            out=running.restore(z,alt)[-2*length:]
            bad=[x>=29 for x in out[int(trial<=8)::2]]
            assert v==row[k]==sum(x or y for x,y in zip(bad,bad[1:]))
            count+=1
    return count


def main():
    start=time.process_time()
    tags={(b,j):s for b,j,s in data()}
    direct=[(a,b,rail,b-t if rail else -t) for a,b in running.PAIRS
            for rail in range(2) for t in range(1,9)]
    inverse=[(a,b,m,t) for a,b in running.PAIRS for m in range(3)
             for t in range(1,17 if m==2 else 9) if not (m==2 and t==b)]
    forward,fx=paired('reduced_open','reduced_open_back',4*len(direct))
    backward,bx=paired('converse','converse_back',4*len(inverse))
    n=reduced_examples(tags,direct,forward[0])
    m=[converse_examples(tags,inverse,r) for r in backward]
    price=read(OUT/'price.json')
    result=[]
    for band,limits in enumerate(price['bounds']):
        groups=defaultdict(list)
        def record(group,key,y,row):
            counts=dict(zip(SIZES,row))
            terms=sum(2*counts[(n-25)//2]-int(y and n%2==1) for n in LENGTHS)
            groups[group].append((terms,key,row[:7]))
        for key,row in zip(direct,forward[0][band::4]):
            record('drop_v' if key[2] else 'drop_u',key,key[2],row)
        for key,row in zip(jobs(),price['minima'][band::4]):
            if key[2]:
                record('drop_u',key,1,row)
        for key,row in zip(inverse,backward[0][band::4]):
            record('from_'+str(key[2]),key,key[3]<=8,row)
        best={}
        for label,items in groups.items():
            terms,key,row=min(items)
            best[label]=dict(terms=terms,key=key,counts=row,
                              gap_bits=(terms*PENALTY-limits['packet'])/16)
        result.append(best)
        print(band,{label:v['gap_bits'] for label,v in best.items()})
    write(OUT/'compare.json',dict(cpu=time.process_time()-start,examples=[n,*m],
                                   programs=fx+bx,bounds=result))


if __name__=='__main__':
    if len(sys.argv)>1:
        assert sys.argv[1] in ('forward','backward')
        scan(sys.argv[1]=='backward')
    else:
        main()
