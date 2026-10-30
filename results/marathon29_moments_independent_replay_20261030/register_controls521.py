"""Direct physical register vs independent site-deck representations."""
from model521 import build
from itertools import product
# Signed basis table using ±(1,i,j,k) as ±1..±4.
Q=[[1,2,3,4],[2,-1,4,-3],[3,-4,-1,2],[4,3,-2,-1]]
def mul(q,r):
    x=-(q-4+1) if q>=4 else q+1; y=-(r-4+1) if r>=4 else r+1
    z=Q[abs(x)-1][abs(y)-1]*(1 if x*y>0 else -1)
    return abs(z)-1+(4 if z<0 else 0)
def physical(name,A,word):
    state=(0,0) if name in ('D41','Q80') else (0 if name=='ADD83' else (1,0));out=[]
    for a in word:
        if name=='D41':
            x,p=state;out.append(2*((x+(-1 if p else 1)*a)%41)+p);state=((x+(-1 if p else 1)*a)%41,p^1)
        elif name=='Q80':
            q,c=state;out.append(10*mul(q,a%8)+(c+2*(a//8))%10);state=(mul(q,a%4+4*((a//4)%2)),(c+1+2*(a//8))%10)
        elif name=='ADD83':
            state=(state+1+(a+1)**3%82)%83;out.append(state)
        else:
            u,v=state;out.append((u*a+v)%83);alpha=pow(2,a+1,83);bad={(a-alpha*b)%83 for b in range(A)};beta=next(((a+1)**3+j)%83 for j in range(83) if ((a+1)**3+j)%83 not in bad);state=(u*alpha%83,(v+u*beta)%83)
    return out

def deck(name,A,word):
    U,r=build(name,A);d=list(range(83));out=[]
    for a in word:
        out.append(d[r[a]]);d=[d[i] for i in U[a]]
    return out

def main():
    count=0
    for name in ('D41','Q80','ADD83','AFF83'):
        for A in (27,30):
            for a,b in product(range(A),repeat=2):
                word=(a,b,(7*a+b)%A);assert physical(name,A,word)==deck(name,A,word),(name,A,word);count+=1
    print('PASS',count,'physical-register paths of three symbols')
if __name__=='__main__': main()
