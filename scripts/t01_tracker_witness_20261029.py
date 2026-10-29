"""Independent tiny oracle and exact periodic non-synchronization witness."""
import itertools,json
from t01_tracker_followup_20261029 import OUT,put,clock
N=7;V=2;STEP=1;PRIORITY=0;WORD=(1,0,0,0)
def transition(state,a):
    voice,age,t,h,prev=state
    energy=[sum((2 if p==0 else 1)*(N//2-min((x-p)%N,(p-x)%N)) for p in voice) for x in range(N)]
    contacts=sorted(range(N),key=lambda x:(-energy[x],(x-PRIORITY)%N))
    pool=[(x+h)%N for x in contacts if (x+h)%N!=prev];y=pool[a]
    at=age.index(max(age)) if a else t
    voice=list(voice);voice[at]=a
    ages=[v+1 for v in age];ages[at]=0
    rank=tuple(sorted(ages).index(v) for v in ages)
    return (tuple(voice),rank,(t+1)%V,(h+STEP)%N,y),y
def compatible(a,b):
    f={};g={}
    for x,y in zip(a,b):
        if x in f and f[x]!=y or y in g and g[y]!=x:return False
        f[x]=y;g[y]=x
    return True
def main():
    clock('Stage1 before exact periodic witness')
    states=[(v,age,t,0,p) for age in itertools.permutations(range(V)) for v in itertools.product(range(2),repeat=V) for t in range(V) for p in range(-1,N)]
    for ia,a0 in enumerate(states):
        for b0 in states[ia+1:]:
            a,b=a0,b0;seen={};aa=[];bb=[]
            for t in range(5000):
                key=(a,b,t%4)
                if key in seen:
                    begin=seen[key];x=aa[begin:];y=bb[begin:]
                    if not compatible(x,y):
                        result=dict(N=N,voices=V,step=STEP,priority=PRIORITY,word=WORD,initial_a=a0,initial_b=b0,preperiod=begin,period=t-begin,cycle_outputs_a=x,cycle_outputs_b=y,cycle_isomorphic=False,conclusion='Exact repeated paired state with incompatible cycle outputs proves no eventual fixed bijection for this pair under this common periodic plaintext.')
                        put('PERIODIC_WITNESS.json',result);print(json.dumps(result));clock('Stage1 exact witness checkpoint');return
                    break
                seen[key]=t;a,u=transition(a,WORD[t%4]);b,v=transition(b,WORD[t%4]);aa.append(u);bb.append(v)
    raise AssertionError('expected witness absent')
if __name__=='__main__':main()
