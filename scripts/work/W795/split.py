"""Remove every conflicting branch, then keep only the conflicting branches."""
from model import *
from batch import traces
from monotone import menu
from collections import defaultdict
from itertools import product
import time

def parts(ev):
    counts=Counter((g,t) for g,y,t in ev)
    forks=[v for v in ev if counts[v[0],v[2]]>1]
    rest=[v for v in ev if counts[v[0],v[2]]==1]
    assert set(forks).isdisjoint(rest) and sorted(forks+rest)==sorted(ev)
    assert len(set((g,t) for g,y,t in rest))==len(rest)
    return forks,rest

def controls(A,B):
    from practice import material
    ok=0
    for arm,lang in product(('fixed','free'),range(2)):
        r=rng('practice/'+arm+'/'+str(lang))
        txt=old.P.kal(lang)
        for i in range(12):
            idx,deck,f,s,b,a,dr=material(arm,lang,i,r)
            ws=[]; roots={}
            for j,length in enumerate(old.P.LENS):
                z=r.randrange(len(txt)-200)
                letters=txt[z:z+length-f]
                if j//3!=1:
                    share=(24 if j<3 else 20)-f+1
                    letters=roots.setdefault(j//3,letters[:share])+letters[share:]
                ws.append([W.C0[j],66,5][:f]+old.encode(deck,f,s,b,a,dr,letters))
            ev,full=ranks(ws,deck,f)
            for subset in parts(ev):
                assert C.validate(subset,a,b,s,dr)
                assert A.trial(subset,b,s,limit=1)[0]=='yes'
                assert B.trial(subset[::-1],b,s,limit=1)[0]=='yes'
                ok+=1
    return ok

def main():
    before=time.monotonic()
    A,B=Route('turns'),Route('clocks')
    stats=controls(A,B)
    print('positive',stats,A.cpu,B.cpu,flush=True)
    pack,names=traces()
    rows=[]
    # Reserve time for independent rechecks if a packet needs deeper search.
    max_per=min(.12,(635-max(A.cpu,B.cpu))/(len(pack)*2*len(menu())*2))
    for j,ev in enumerate(pack):
        hist=Counter()
        for arm,subset in enumerate(parts(ev)):
            for label,s in product(menu(),'RF'):
                b=books()[label]
                x=A.trial(subset,b,s,limit=max_per)
                y=B.trial(subset[::-1],b,s,limit=max_per)
                z=x[0],y[0]
                if 'cap' not in z:assert (x[0]=='yes')==(y[0]=='yes')
                if arm:assert 'row' not in z
                hist[arm,z]+=1
                rows.append([j,arm,label,s,x,y])
        print(names[j],hist,A.cpu,B.cpu,flush=True)
        save('split.json',dict(positive=stats,limit=max_per,fields='packet arm(0 forks 1 rest) book sampler pair clock',entry=Route.fields,
                 packets=names,parts=[list(map(len,parts(q))) for q in pack],rows=rows,cpu=[A.cpu,B.cpu],elapsed=time.monotonic()-before))
    A.close();B.close()
if __name__=='__main__':main()
