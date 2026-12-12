"""Uniform bounds for one entire previous ciphertext group as feedback."""
import subprocess
import itertools
import time
from trial import OUT, MENU, M, data, encode, verses, ABC, json
from verify import convert

BIN='generated/work_W478/feedback'


def cells(packet,m,i,alt=False):
    for j,row in enumerate(packet):
        if alt:
            text=convert(row,'BWS'+m,False)
        for t in range(1,len(row)//3):
            last=row[3*t-3:3*t]
            if alt:
                w=['BLOOD','WHISKEY','SILVER'][i]
                v=(ABC.index(text[3*t+i])+ord(w[t%len(w)])-65)%83
            else:
                v=sum(a*b for a,b in zip(M[3,m][1][i],row[3*t:]))%83
            yield [j,t,*last,v]


def line(group,key=None):
    text=f'{len(group)} {int(key is not None)}\n'+''.join(' '.join(map(str,g))+'\n' for g in group)
    if key is not None:
        text+=' '.join(map(str,key))+'\n'
    return text


def plants():
    h=[[12,76,45],[8,37,5],[25,71,29]]
    lines=[]
    expected=[]
    for s in verses():
        for tag,w,m in MENU:
            pkt=[]
            for j in range(9):
                txt=s[100*j:100*j+108]
                r=[]
                for t in range(36):
                    prev=r[-3:] or [0,0,0]
                    block=''.join(ABC[(ABC.index(x)+sum(u*v for u,v in zip(row,prev)))%83]
                                  for row,x in zip(h,txt[3*t:3*t+3]))
                    r.extend(encode('A'*(t*3)+block,w,m)[-3:])
                pkt.append(r)
            for i in range(3):
                g=list(cells(pkt,m,i))
                assert g==list(cells(pkt,m,i,True))
                lines.append(line(g,[(-v)%83 for v in h[i]]))
                expected.append(len(w[i])-5)
    result=subprocess.check_output([BIN],input=''.join(lines),text=True).splitlines()
    assert len(result)==len(expected)
    for r,p in zip(result,expected):
        a=list(map(int,r.split()[:-1]))
        assert all(a[2*i:2*i+2]==[0,0] for i in (p,p+3,6))


def main():
    start=time.perf_counter()
    plants()
    _,_,pkt=data()
    out={}
    for m,i in itertools.product('FRI',range(3)):
        k=m+str(i)
        group=list(cells(pkt,m,i))
        assert group==list(cells(pkt,m,i,True)) and len(group)==327
        # F third and R first are opposite projections. Both coefficient
        # enumeration and the circular interval system are reflection-invariant.
        if k=='R0':
            assert all((u[-1]+v[-1])%83==0 for u,v in zip(group,cells(pkt,'F',2)))
            out[k]={**out['F2'],'times':[0,0]}
            continue
        scores=[]
        times=[]
        for args in ([],['alt']):
            raw=subprocess.check_output([BIN]+args,input=line(group),text=True).split()
            scores.append(list(map(int,raw[:-1])))
            times.append(float(raw[-1]))
            print(k,args,times[-1],scores[-1],flush=True)
        assert scores[0]==scores[1]
        out[k]=dict(base=scores[0][:14],general=scores[0][14:],times=times)
        (OUT/'feedback_rows.json').write_text(json.dumps(out,indent=1)+'\n')
    results={}
    for m in 'FRI':
        for s in ('base','general'):
            results[m+s]=[[min(sum(out[m+str(j)][s][2*(k+p if k!=6 else k)+w]
                                  for j,p in enumerate(ps)) for ps in itertools.permutations(range(3)))
                           for w in range(2)] for k in (0,3,6)]
    print(results)
    (OUT/'feedback.json').write_text(json.dumps(dict(bounds=results,
        seconds=time.perf_counter()-start),indent=1)+'\n')


if __name__=='__main__':
    main()
