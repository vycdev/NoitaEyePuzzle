"""Second exact calculation via incomplete pairs and packed integer polynomials."""
from primary import *
from fractions import Fraction
from math import factorial
from itertools import permutations

def scan(m,a,b,t,inner=None):
    _,_,i,j,k,_,_=t
    C=Counter(m[a:b])
    S=sum(v==1 for v in C.values())
    K=sum(v==2 for v in C.values())
    sites=[q for q in range(a,b) if C[m[q]]<=2]
    base=lambda u,v: sum(C[z]<3 for z in m[u+1:v])+len({z for z in m[u+1:v] if C[z]>=3})
    delta=base(i,j)-base(j,k)
    if inner:
        u,v,w=inner[2:5]
        assert i<u<v<w<j
        assert base(u,v)-base(v,w)==-2 and w-v==6
        # Both pairs inside five cells required, none inside three.
    bits=factorial(len(sites)).bit_length()+1
    mask=(1<<bits)-1
    # state = unopened pairs, open pairs, in current main interval, inside current
    # subinterval, previous site opened a pair, required pairs already made
    D={(K,0,0,0,0,0):1<<(K*bits)}
    last=-2
    for h,q in enumerate(sites):
        region=-1 if i<q<j else 1 if j<q<k else 0
        sub=0 if not inner else -1 if u<q<v else 1 if v<q<w else 0
        A=defaultdict(int)
        for (r,o,g,f,prior,z),n in D.items():
            if q>last+1: prior=0
            if last<=i or (q>j and last<=j) or not region: g=0
            if not sub or last<=u or (q>v and last<=v): f=0
            if inner and q>w and z!=2: continue
            left=len(sites)-h-2*r-o
            choices=left-int(q==a and a>0 and C[m[a-1]]==1)
            if choices>0:
                A[r,o,g,f,0,z]+=n*choices
            if r:
                A[r-1,o+1,g+bool(region),f+bool(sub),1,z]+=n*r
            external=o-g-(prior if not region else 0)
            if external:
                A[r,o-1,g,f,0,z]+=n*external
            if g:
                near=g-f-(prior if not sub else 0)
                val=(n>>bits if region<0 else n<<bits)
                if near:
                    A[r,o-1,g-1,f,0,z]+=near*val
                if sub==1 and f>prior:
                    A[r,o-1,g-1,f-1,0,z+1]+=(f-prior)*val
        D=A
        last=q
    h=sum(n for (r,o,g,f,prior,z),n in D.items() if not inner or z==2)
    H={}
    for q in range(-K,K+1):
        if h&mask: H[q+delta]=h&mask
        h>>=bits
    assert h==0
    return H

def main():
    start=time.perf_counter()
    x,R=prev.load()
    rows=json.loads((OUT/'conditional.json').read_text())['exact']
    T=[row['t'] for row in rows]
    assert list(map(list,stack(x,R)[0]))==T
    for row in rows:
        t=row['t']
        p,v,i,j,k,d,e=t
        a,b=next((a,b) for q,a,b in R if q==p and a<=i<b)
        H=scan(x[p],a,b,t)
        assert H=={int(k):v for k,v in row['difference'].items()},(p,v,i,H)
        print(names[p],v,i,'ok',flush=True)
    H=scan(x[3],24,101,T[2],T[4])
    assert sum(H.values())==rows[4]['difference']['0']
    both=H.get(0,0)
    n=sum(rows[2]['difference'].values())
    one=rows[2]['difference']['0']+sum(H.values())-2*both
    z=rows[14]['difference']['0']
    m=sum(rows[14]['difference'].values())
    assert [i for i,r in enumerate(rows) if r['eligible'] and r['p']>0]==[2,4,14]
    joint=Counter()
    for c,f in enumerate([n-one-both,one,both]):
        joint[c]+=f*(m-z)
        joint[c+1]+=f*z
    assert sum(joint.values())==n*m
    print({t:v/(n*m) for t,v in joint.items()})
    out=dict(outer_given_inner_counts=H,joint=joint,denominator=n*m,seconds=time.perf_counter()-start)
    (OUT/'scan.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__': main()
