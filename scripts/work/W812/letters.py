"""Follow-ups 10 and 11. A letter set, not a plaintext."""
from collections import Counter
import ctypes as ct
from common import GEN, W, S, L, IDS, source, save, rng
from practice import plants
from solve import Budget

I,U,B=ct.c_int,ct.c_uint32,ct.c_char_p
lib=ct.CDLL(str(GEN/'letters.so'))
lib.clauses.argtypes=[B,I,B,B,B,I,B,ct.POINTER(U),ct.POINTER(I)]
lib.clauses.restype=None
lib.smallest.argtypes=[ct.POINTER(U),I,ct.POINTER(U)]
lib.smallest.restype=I


def size(x):
    return bin(x).count('1')


def minimal(sets):
    rest=[]
    for s in sorted(sets,key=lambda a:(size(a),a)):
        if not any(t&s==t for t in rest):
            rest.append(s)
    return rest


def cover(causes):
    assert causes and 0 not in causes
    # Branch on one letter of a still uncovered smallest clause.
    # Record all tied minima as sets to remove duplicate visit orders.
    reduced=minimal(causes)
    best=31
    hits=set()
    def extend(chosen,left):
        nonlocal best
        if not left:
            if size(chosen)<best:
                best=size(chosen)
                hits.clear()
            hits.add(chosen)
            return
        if size(chosen)>=best:
            return
        for a in W.bits(left[0]):
            extend(chosen|1<<a,[s for s in left if not s>>a&1])
    extend(0,reduced)
    # Exhaustive verification on original clauses, including supersets.
    full=sorted(causes,key=size)
    proof=U()
    count=lib.smallest((U*len(full))(*full),len(full),ct.byref(proof))
    assert proof.value in hits and count==len(hits)
    assert all(all(s&h for s in causes)for h in hits)
    letters='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ_'
    return dict(observed=len(causes),minimal=len(reduced),n=best,ties=count,
                sample=''.join(letters[j] for j in W.bits(min(hits))),
                masks=reduced)


def get(c,y,text,width):
    result=(U*(len(text)-63))()
    stop=(I*65)()
    cols=c.C if width==30 else range(82)
    lib.clauses(text,len(text),bytes(y[:64]),bytes(v for q in c.Q for v in q),
                bytes(v for q in c.Qinv for v in q),width,bytes(cols),result,stop)
    assert sum(stop)==len(result)
    return result,stop


def controls(text,starts):
    g=rng('hitsets')
    for _ in range(100):
        family=set(g.choices(range(1,256),k=20))
        sol=cover(family)
        sizes=Counter(size(t)for t in range(256)if all(a&t for a in family))
        assert sol['n']==min(sizes) and sol['ties']==sizes[min(sizes)]
    for c,rep,_,xs,ys,_,_ in plants(text,starts,1,'lettersets'):
        for x,y in zip(xs,ys):
            for width in (30,82):
                assert get(c,y,x,width)[0][0]==0
    return dict(tiny=100,positive=48)


if __name__=='__main__':
    text,starts=source()
    proof=controls(text,starts)
    w=L.eye_wires()
    rows=[]
    tables={}
    budget=Budget(160)
    for width,ids in [(30,IDS),(82,(6,7,12,13,20,21,28,29,38,39,46,47))]:
        family=[set(),set()]
        for cid in ids:
            c=L.Cell(cid)
            ys,_=S.traces(c,w)
            for i,h in enumerate((0,6)):
                res,stop=get(c,ys[h],text,width)
                word=Counter(res[j] for j in starts)
                hist=Counter()
                for s,m in word.items():
                    hist[size(s)]+=m
                family[i].update(word)
                rows.append(dict(width=width,cid=cid,panel=h,word=hist,pass_any=stop[64],
                                 last=max(i for i,v in enumerate(stop)if v)))
        for j,cause in enumerate([*family,set.union(*family)]):
            tables[str(width)+'/'+('E1','E4','both')[j]]=cover(cause) if 0 not in cause else None
        print(width,budget.elapsed(),flush=True)
        budget.check()
    save('letters',dict(rows=rows,cert=tables,controls=proof,cpu=budget.elapsed()))
