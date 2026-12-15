"""Follow-up 1. Audit two-out-of-three passes and one physical break."""
from common import *
from collections import Counter

class Literal:
    def __init__(self,B,wire):
        self.lib=ct.CDLL(str(TMP/'literal.dylib'))
        self.lib.init.argtypes=[ct.c_char_p]
        self.lib.audit.argtypes=[ct.c_int,ct.c_int,ct.c_char_p,ct.c_void_p]
        self.lib.init(bytes(B))
        self.wire=b''.join(bytes(row).ljust(160,b'\xff') for row in wire)
        assert len(self.wire)==1440
        self.out=(ct.c_ubyte*1440)(*([255]*1440))
    def read(self,h,typ):
        last=self.lib.audit(state(h),typ,self.wire,self.out)
        assert last==state(h+73*81)
        return bytes(self.out)

def rows_of(slots,spans=SEQ):
    return [[(p*160+a+i,q*160+b+i,slots[p*160+a+i],slots[q*160+b+i])
             for i in range(n)] for p,a,q,b,n in spans]

def possible(rows):
    # Intersect the sets of physical positions between conflicting endpoints.
    possible=None
    ok=[]
    for row in rows:
        last=-1
        first=len(row)
        live=[(i,x,y) for i,(_,_,x,y) in enumerate(row) if 255 not in (x,y)]
        for (i,x,y),(j,u,v) in it.combinations(live,2):
            if (x==u)!=(y==v):
                last=max(last,i)
                first=min(first,j)
        ok.append(last==-1)
        if last>=0:
            ids={pos for z in row[last:first+1] for pos in z[:2]}
            possible=ids if possible is None else possible & ids
    return ok,possible

def direct(row,skip=-1):
    a,b={},{}
    for u,v,x,y in row:
        if skip==u or skip==v:
            a.clear()
            b.clear()
        elif x!=255 and y!=255 and (a.setdefault(x,y)!=y or b.setdefault(y,x)!=x):
            return False
    return True

def exhaustive(rows):
    # A reset outside any failed row cannot help that row. Try every other
    # position literally (including skipped columns) without interval logic.
    good=[direct(r) for r in rows]
    bad=[r for r,g in zip(rows,good) if not g]
    if not bad:
        return good,None
    choices=set.intersection(*({i for z in r for i in z[:2]} for r in bad))
    return good,{x for x in choices if all(direct(r,x) for r in rows)}

def tiny():
    cases=0
    for vals in it.product((0,1,255),repeat=9):
        spans=[(0,0,1,0,3),(1,0,2,0,3),(0,0,2,0,3)]
        slots=b''.join(bytes(vals[i:i+3]).ljust(160,b'\xff') for i in range(0,9,3))
        rows=rows_of(slots,spans)
        flags,choices=possible(rows)
        assert (flags,choices)==exhaustive(rows)
        ids={v for row in rows for z in row for v in z[:2]}
        assert (ids if choices is None else choices)=={
            v for v in ids if all(direct(row,v) for row in rows)}
        cases+=1
    # A missing observation cannot clear an existing map. A real error can.
    gap=[(0,10,1,2),(1,11,255,1),(2,12,1,3)]
    assert not direct(gap) and direct(gap,1)
    assert possible([gap])==([False],{0,1,2,10,11,12})
    return cases

def selected():
    b=(TMP/'selected.bin').read_bytes()
    assert [len(b),signature(b)]==read('coverage')['selected']
    return decode(b)

def run():
    t0=time.monotonic()
    nt=tiny()
    eyes=f.inputs()
    words=selected()
    report=[]
    for cell in range(4):
        deck=f.DECKS[9 if cell<2 else 82]
        literal=Literal(deck,eyes)
        masks=Counter()
        reasons=Counter()
        breaks=[]
        firsttwo=[]
        hits=[]
        for word in words:
            if word>>3&3!=cell:continue
            phase=word>>5
            z=literal.read(phase,cell%2)
            rows=rows_of(z)
            flags,choices=possible(rows)
            assert exhaustive(rows)==(flags,choices)
            assert flags_word(phase,cell,flags)==word
            mask=sum(int(x)<<i for i,x in enumerate(flags))
            masks[mask]+=1
            if flags[0] and flags[1]:
                firsttwo.append([phase,mask])
            if all(flags):
                hits.append(phase)
            if choices is None or choices:
                breaks.append([phase,None if choices is None else sorted(choices)])
                reasons['possible']+=1
            else:
                bad=[r for r,g in zip(rows,flags) if not g]
                ids=set.intersection(*({i for z in r for i in z[:2]} for r in bad))
                reasons['conflict' if ids else 'no_common_position']+=1
        counts=read('coverage')['new'][cell]
        assert len(firsttwo)==counts[2] and sum(h for h,m in firsttwo)==counts[18]
        for j in range(3,16):
            prefix=(1<<j)-1
            phases=[h for h,m in firsttwo if m&prefix==prefix]
            assert (len(phases),sum(phases))==(counts[j],counts[16+j])
        record=dict(cell=CELLS[cell],tested=sum(masks.values()),all_pass=hits,
                    best=max(bin(m).count('1') for m in masks),
                    reasons=reasons,possible=breaks,
                    first_two=len(firsttwo),
                    plus_third=[sum(m>>j&1 for _,m in firsttwo) for j in range(2,15)],
                    only_one_failure=sum(n for m,n in masks.items() if bin(m).count('1')==14))
        print(record,flush=True)
        report.append(record)
        dump('patterns'+str(cell),dict(masks=masks,first_two=firsttwo))
    dump('robust',dict(tiny=nt,records=report,seconds=time.monotonic()-t0))
if __name__=='__main__':
    run()
