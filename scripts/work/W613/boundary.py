from threshold import *
def lattice(s,parts,cap):
    by=clauses(parts); bad=[]; good=[]
    for size in range(10):
        for ids in itertools.combinations(range(9),size):
            ix=set(ids)
            if any(u<=ix for u in bad): continue
            E=sum([by[v] for v in ids],[])
            b,_=s(E,cap)
            if b=='-':
                if cap==83: assert verify(E,cap)[0]=='-'
                bad.append(ix)
            else:
                check([parts[v] for v in ids],b,cap)
                good.append(ix)
    maximal=[u for u in good if not any(u<v for v in good)]
    encode=lambda sets:[' '.join(names[i] for i in sorted(u)) for u in sets]
    return dict(minimal=encode(bad),maximal=encode(maximal),counts=Counter(map(len,good)))

def pack(s,P,S,cells):
    windows={(j,t):tuple(p[t:t+3]) for j,p in enumerate(P) for a,b in S[j] for t in range(max(a,1),b-2)}
    def unsat(ks):
        return s([windows[i] for i in ks],83)[0]=='-'
    avail=list(windows)
    out=[]
    while unsat(avail):
        core=avail.copy()
        step=len(core)//2
        while step:
            for a in range((len(core)-1)//step*step,-1,-step):
                trial=core[:a]+core[a+step:]
                if unsat(trial): core=trial
            step//=2
        assert verify([windows[i] for i in core],83)[0]=='-'
        out.append(core)
        used={(j,t+r) for j,t in core for r in (range(-2,3) if cells else [0])}
        avail=[v for v in avail if v not in used]
        print('pack',cells,len(core),len(avail),flush=True)
    return out

def main():
    s=Solver(); P,S=read(); t=time.monotonic(); out={}
    for f in (*frames,'inner'):
        parts=split(P,S,f)
        for cap in (83,42):
            rec=lattice(s,parts,cap)
            print(f,cap,rec['counts'],len(rec['minimal']),len(rec['maximal']),flush=True)
            out[f+str(cap)]=rec
    for cells in (False,True): out['cells' if cells else 'windows']=pack(s,P,S,cells)
    out['seconds']=time.monotonic()-t
    (D/'boundary.json').write_text(json.dumps(out)+'\n')
if __name__=='__main__': main()
