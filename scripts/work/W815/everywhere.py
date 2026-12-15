"""No-detector control and unanchored placement search."""
from ctypes import CDLL, c_int, c_char_p, POINTER
from collections import Counter
import sys
from data815 import TMP, model, packet, CELLS, ARMS
from search import positions, extract, cap, verify
from run import Timer, save, offset
from census import focus_cases, known

lib=CDLL(str(TMP/'global.so'))
ptr=POINTER(c_int)
lib.global_scan.argtypes=[c_char_p,ptr,c_int,c_int,c_int,ptr,ptr]
lib.global_scan.restype=c_int
lib.supplied.argtypes=[c_char_p,c_int,c_int,c_int,ptr]
lib.supplied.restype=c_int


def supplied(rows,left=-1,alt=1,check=False):
    n=len(rows[0])
    buf=(c_int*12)()
    grade=lib.supplied(b''.join(rows),n,alt,left,buf)
    if grade and check:
        cuts=tuple(buf[(grade-1)*4:grade*4])
        assert all(t<left or t>=left+28 for t in cuts) if left>=0 else True
        verify(rows,cuts,grade-1)
    return grade


def scan(ct,n,alt=0,check=True):
    buf=(c_int*(21*8192))()
    totals=(c_int*4)()
    k=lib.global_scan(b''.join(bytes([0,*r[1:]]) for r in ct),(c_int*9)(*map(len,ct)),n,alt,
                      len(buf)//21,buf,totals)
    assert k>=0
    hits={}
    for i in range(0,k*21,21):
        grade=buf[i]
        loc=tuple(zip(buf[i+1:i+9:2],buf[i+2:i+9:2]))
        cuts=tuple(buf[i+9+4*(grade-1):i+9+4*grade])
        if alt:
            loc=loc[::-1]
            cuts=cuts[::-1]
        assert loc==tuple(sorted(loc)) and loc not in hits
        if check:
            verify(extract(ct,loc,n),cuts,grade-1)
        hits[loc]=(grade,cuts)
    return hits,list(totals)


def run():
    clock=Timer()
    results={}
    for name,ct,tx,info in focus_cases():
        cases={}
        def one(n):
            if n not in cases:
                hits,stats=scan(ct,n)
                other,t=scan(ct,n,1)
                assert stats==t
                assert {k:v[0] for k,v in hits.items()}=={k:v[0] for k,v in other.items()}
                rates=[]
                for level in range(3):
                    passing=[loc for loc,(grade,cuts) in hits.items() if grade>level]
                    rates.append([len(passing),len(set(map(offset,passing)))])
                cases[n]=dict(menu=stats,rates=rates,placements=sorted(hits.items()))
                print(name,n,stats,rates,clock.end()['cpu'],flush=True)
            return cases[n]['rates']
        one(35)
        bounds=[]
        for level,low in enumerate(info['maxima']):
            assert one(low)[level][0]
            while low<69 and one(low+1)[level][0]:
                low+=1
            bounds.append(low)
        results[name]=dict(maxima=bounds,cases=cases)
        save('global',dict(cases=results,timing=clock.end()))


def shifts(ct,loc,texts,check=False):
    central=tuple((p,c+3) for p,c in loc)
    groups=Counter()
    for where in positions(ct,central,35):
        rows=extract(ct,where,35)
        j=central[0][1]-where[0][1]
        legal,cost,worst,cuts=known(texts,where,35)
        any_pass=supplied(rows,-1,1,check)
        clear=supplied(rows,j,1,check)
        assert any_pass>=clear
        if check:
            assert supplied(rows[::-1],-1,0)==any_pass and supplied(rows[::-1],j,0)==clear
        if legal:
            verify(rows,cuts)
            assert any_pass==3
            if all(t<j or t>=j+28 for t in cuts):
                assert clear==3
        groups['positions']+=1
        for tag,flag in [('legal',legal),('any',any_pass==3),('protected',clear==3),
                         ('pair',any_pass>0),('clean_pair',clear>0)]:
            if flag:
                groups[tag]+=1
                if j==3:
                    groups[tag+'_35']=1
    return groups


def controls():
    clock=Timer()
    results={}
    for cell in CELLS:
        label=cell[0]+str(cell[1])
        out={}
        for i in range(300):
            texts,loc,cuts,k,_=packet(*cell,i)
            for x in ARMS:
                ct=model.encode(texts[x],k)
                values=shifts(ct,loc,texts[x],check=i<12)
                if x=='long':
                    assert values['any_35']==values['legal_35']==1
                arm=out.setdefault(x,dict(packet=Counter(),place=Counter()))
                arm['packet'].update({k:1 for k,v in values.items() if v})
                arm['place'].update(values)
        results[label]=out
        print(label,out,clock.end()['cpu'],flush=True)
        save('shifts',dict(cells=results,timing=clock.end()))


if __name__=='__main__':
    cap()
    {'focus':run,'controls':controls}[sys.argv[1]]()
