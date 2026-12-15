"""Necessary SD constraints from matched predecessor/glyph pairs, E4 template."""
from model import *

def necessary(word):
    M,N,_=matrices(word)
    T=(-np.array(invert(M)).reshape(2,2)@np.array(N).reshape(2,2))%82
    T2=T@T%82
    first=[d for d in range(1,82) if d*T[1,1]%82==0 and d*T2[0,1]%82==0]
    middle=[(p,d,(d+N[2]*p)%82) for d in first for p in range(82)
            if (M[1]*d+N[0]*p)%82==0]
    valid=sorted((p,d,q) for p,d,q in middle if q!=0)
    # Independent: drive the whole transition sequence via the two shears.
    a,b,c,d,e,f=map(ord,(word*6)[:6])
    def advance(r,s,x,y):
        w=y-e*r-f*s
        u=(x-c*r-d*s-a*w)%82
        return u,(w-b*u)%82
    checks=[]
    for p in range(82):
        for edit in range(1,82):
            x,y=advance(p,0,0,edit)
            if x or not y: continue
            u,v=advance(x,y,0,0)
            h,j=advance(u,v,0,0)
            if not v and not h: checks.append((p,y,edit))
    assert sorted(checks)==valid
    charts={law:sum(1 for x in vals for y in vals if (y-x)%82 in {q for p,d,q in valid})
            for law,vals in LAWS.items()}
    return dict(T=T.tolist(),T2=T2.tolist(),possible_d=first,middle=middle,valid=valid,charts=charts)

if __name__=='__main__':
    data={w:necessary(w) for w in KEYS}
    print(data)
    practice=json.loads((R/'shapes.json').read_bytes())['stats']
    admitted=set()
    for lang in LANGS:
        settings=product(CELLS,KEYS,'JS')
        for (cell,key,mode),row in zip(settings,practice[lang+'E4']['counts'],strict=True):
            if cell.rule[0]!='SD' or not sum(row[4:]): continue
            assert data[key]['charts'][lang+mode]
            admitted.add((key,lang+mode))
    print(admitted)
    save('short.json',dict(words=data,practice=sorted(admitted),cpu_s=time.process_time()))
