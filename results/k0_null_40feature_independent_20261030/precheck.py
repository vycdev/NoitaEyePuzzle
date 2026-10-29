import json,random
from extract40 import extract,MASK,NAMES
from learn import folds,nested,auc
import numpy as np

def counter(S):
    z=[]; bins=[1,2,3,4,5,6,7,8,16,24,32,48,64,96,10**9]; pair=[]
    for i in range(9):
        for j in range(i+1,9):
            n=min(len(S[i]),len(S[j]));d=0
            while d<n and S[i][d]==S[j][d]:d+=1
            pair.append([int(S[i][k]==S[j][k]) for k in range(d+1,n)])
    lo=0
    for hi in bins:
        a=[r[k-1] for r in pair for k in range(lo+1,min(len(r),hi)+1)];z.append(sum(a)/len(a) if a else 0);lo=hi
    for lag in range(1,9):
        n=[0]*4
        for r in pair:
            for i in range(len(r)-lag):n[2*r[i]+r[i+lag]]+=1
        z.append((n[3]+.5)/(n[2]+n[3]+1)-(n[1]+.5)/(n[0]+n[1]+1))
    cats=[0]*5
    for ii in (0,6):
        a,b,c=S[ii:ii+3];end=min(len(a),len(b),len(c));d=0
        while d<end and a[d]==b[d]==c[d]:d+=1
        for k in range(d+1,end):
            x,y,w=a[k],b[k],c[k];q=4 if x==y==w else 1 if x==y else 2 if x==w else 3 if y==w else 0;cats[q]+=1
    total=sum(cats);z.extend([x/total if total else 0 for x in cats])
    gaps=[0]*8;o=c=0
    for arr,mask in zip(S,MASK):
        a=arr[mask:]
        for i in range(len(a)):
            prior=[j for j in range(i) if a[j]==a[i]]
            if prior:
                d=i-prior[-1];k=next(k for k,x in enumerate([1,2,3,4,8,16,32,10**9]) if d<=x);gaps[k]+=1
        for i in range(len(a)-3):
            for j in range(i+1,len(a)-3):
                if a[i:i+3]==a[j:j+3]:o+=1;c+=a[i+3]==a[j+3]
    total=sum(gaps);z.extend([x/total if total else 0 for x in gaps]);z.extend([o,c,c/o if o else 0,int(o>0)])
    return z

def main():
    rng=random.Random(353); lengths=[98,102,117,101,136,123,118,119,113]
    fixtures=[[[rng.randrange(12) for _ in range(n)] for n in lengths],[[0]*n for n in lengths], [list(range(n)) for n in lengths]]
    fixtures.append([[0]*24+[i]+[int((j in [0,7,8,31,32,63])) for j in range(n-25)] for i,n in enumerate(lengths)])
    for S in fixtures:
        got=list(extract(S).values());want=counter(S);assert np.allclose(got,want,atol=1e-14,rtol=0)
        assert extract(S)==extract([[1000-x for x in s] for s in S])
    groups=np.array([x for x in range(353010000,353010100) if x%9<3][:16]+[x for x in range(353010000,353010100) if x%9>=3][:16]);g=np.repeat(groups,2);y=np.tile([0,1],len(groups));f=folds(g);assert all(f[2*i]==f[2*i+1] for i in range(len(groups)))
    X=np.zeros((len(g),40));v=nested(X,y,g,'logistic');assert v['AUC']==.5 and auc(y,v['predictions'])==.5
    print(json.dumps({'fixtures':len(fixtures),'features_per_fixture':len(NAMES),'global_bijection':True,'counter_agreement':True,'paired_group_folds':True,'constant_auc':v['AUC']}))
if __name__=='__main__':main()
