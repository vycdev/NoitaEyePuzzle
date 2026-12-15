"""Smallest total untrimmed opening length inside the c1..c10 rectangle."""
import ctypes as ct
from time import process_time as cpu
from setup814 import TMP, packets, eyes, save, rng
import itertools as it
P,I=ct.c_char_p,ct.c_int
lib=ct.CDLL(str(TMP/'minimum.dylib'))
lib.smallest.argtypes=[I]*4+[P]*2+[I,P,I,ct.POINTER(I)]
lib.smallest.restype=I

def cost(x):
    return sum(x),sum(bool(j) for j in x),x

def candidates(raw):
    # The canonical carrier is the first row with a given prefix.
    # An antichain cannot use one carrier twice.
    owner={}
    for i,w in enumerate(raw):
        for j in range(1,len(w)+1): owner.setdefault(w[:j],i)
    def generate(root):
        if root: yield (root,)
        children=sorted(w for w in owner if len(w)==len(root)+1 and w.startswith(root))
        for parts in it.product(*(generate(w) for w in children)):
            yield sum(parts,())
    vectors=[]
    for group in generate(b''):
        plan=bytearray(len(raw))
        for w in group:
            assert not plan[owner[w]]
            plan[owner[w]]=len(w)
        vectors.append(bytes(plan))
    return sorted(vectors,key=cost)

def independent(raw):
    unique=sorted(set(raw))
    result=set()
    for vals in it.product(range(len(raw[0])+1),repeat=len(unique)):
        seg={x[:l] for l,x in zip(vals,unique) if l}
        plan=bytearray(len(raw))
        for x in seg:
            if not any(y!=x and y.startswith(x) for y in seg):
                plan[next(i for i,w in enumerate(raw) if w.startswith(x))]=len(x)
        result.add(bytes(plan))
    return sorted(result,key=cost)

def minimum(raw,models,plans,lim=37,cap=500000):
    m=len(raw)
    n=len(models[0][0])
    rows=b''.join(w.ljust(10,b'\0') for w in raw)
    # First test with every distinct full prefix. Dominated copies
    # are removed in the canonical list.
    whole=max(plans,key=lambda p:sum(p))
    assert all(any(v[:k]==w for v,k in zip(raw,whole)) for w in raw)
    menu=b''.join(b''.join(model) for model in models)
    z=(I*5)()
    k=lib.smallest(n,m,len(models),lim,menu,rows,len(plans)+1,
                   whole+b''.join(plans),cap,z)
    assert k!=-2
    return dict(status='cap' if k==-3 else 'none' if k==-1 else 'proved',
                lengths=list(plans[k-1]) if k>0 else None,
                cheaper_or_tied_before=k-1 if k>0 else None,
                probes=z[0],splits=z[1:3],maximum=z[3:5])

def tiny():
    rand=rng('short')
    n=3
    b=bytes(range(n))
    count=0
    for _ in range(32):
        s,q=(bytes(rand.sample(range(n),n)) for i in range(2))
        raw=[bytes(rand.choices(b,k=4)) for i in range(3)]
        plans=candidates(raw)
        assert independent(raw)==plans
        result=minimum(raw,[(b,s,q)],plans,2)
        assert result['status']!='cap'
        def possible(lengths,f,d):
            wires=[r[f-1:k] for r,k in zip(raw,lengths)]
            count=sum(map(len,wires))
            for mask in range(1<<count):
                bank=set();out=set()
                for w in wires:
                    deck=b
                    for g in w:
                        r=deck.index(g)
                        bank.add(r)
                        deck=[deck[j] for j in s]
                        if mask&1:
                            x,y=q[r],q[(r+d)%n]
                            deck[x],deck[y]=deck[y],deck[x]
                        mask>>=1
                        out.add(deck.index(g))
                if bank.isdisjoint(out) and len(bank)<=2: return True
            return False
        expect=next((x for x in sorted(it.product(range(5),repeat=3),key=cost)
                     if not any(possible(x,f,d) for f,d in it.product((3,1),[1,2]))),None)
        assert (expect is None)==(result['lengths'] is None)
        if expect: assert cost(expect)[:2]==cost(result['lengths'])[:2]
        count+=1
    return count

if __name__=='__main__':
    st=cpu()
    summary=dict(tiny=tiny())
    print(summary,flush=True)
    rows,_=eyes()
    plans=candidates([w[1:11] for w in rows])
    assert plans==independent([w[1:11] for w in rows])
    summary.update(candidates=len(plans),checks_cpu=cpu()-st,packets={})
    for name,models,obs in packets(rows):
        st=cpu()
        raw=[w[1:11] for w in obs]
        assert plans==candidates(raw)
        result=minimum(raw,models,plans)
        result['cpu']=cpu()-st
        print(name,result,flush=True)
        summary['packets'][name]=result
        save('minimum',summary)
