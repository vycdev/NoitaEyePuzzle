"""Per-panel necessary supports, then exact switch decisions on unresolved cells."""
import subprocess
from collections import Counter
from time import process_time
from common import load_eyes,packets,LOG,moves,TMP,RESULT,save
from support import inputs
from decision import solve

def run():
    data=inputs()
    cases={name:(d,w) for name,d,w in packets(load_eyes()[0])}
    model=[moves(LOG),moves(LOG[::-1])]
    stats={}
    final={}
    active=[0,0]
    count=0
    proofs=Counter()
    logs=[]
    lines=subprocess.check_output([TMP/'panel'],input=data,text=True).splitlines()
    native=float(lines[-1].split()[1])
    for line in lines:
        tag,name,*args=line.split()
        if tag=='cpu':
            break
        if tag=='plant':
            count+=9
            continue
        h,f,rev=map(int,args[:3])
        cell=stats.setdefault(name,{}).setdefault(f'{h}/{f}/{rev}',{})
        tally=final.setdefault(name,[Counter() for _ in range(9)])
        if tag=='stats':
            for field,items in zip(('clock','kind','pass'),[' '.join(args[3:]).split(' ;')[i] for i in range(3)]):
                cell[field]=dict(tuple(map(int,x.split(':'))) for x in items.split())
                assert sum(cell[field].values())==166
            tally[h]['forced']+=166-cell['kind'].get(0,0)
        else:
            assert tag=='open'
            a,b=map(int,args[3:])
            d,w=cases[name]
            pair=[]
            for route in [0,1]:
                start=process_time()
                z=solve([w[h][f:]],d,LOG[::-1] if rev else LOG,model[rev],[(a*r+b)%83 for r in range(83)],
                        switch=True,route=route,budget=1500-native-active[route])
                active[route]+=process_time()-start
                pair.append(z)
            category='cap' if any(r[1]==-2 for r in pair) else ('pass' if pair[0][1]==-1 else 'closed')
            if category!='cap': assert pair[0][1]==pair[1][1]
            tally[h][category]+=1
            proofs[category]+=1
            logs.append(' '.join([name,*args]+[str(n) for row in pair for n in row]))
    assert count==432
    assert len(final)==17
    for name in final:
        assert all(sum(x.values())==664 for x in final[name])
    save('panel.json',dict(native=native,cpu=active,controls=count,total=final,stats=stats))
    (RESULT/'panel_extra.txt').write_text('packet panel frame rev a b pos_reason t splits gather_reason t splits\n'+'\n'.join(logs)+'\n')
    print(native,active,proofs,final['eye'])


if __name__=='__main__':
    run()
