"""Fixed W816 run. Keep receipts, never candidate tables."""
from pairs import *
from itertools import product

def main(solver,other):
    wall,py=monotonic(),process_time()
    w,split=public()
    rows={}
    timing={'eyes':[process_time()-py,0.,0.],'null':[0.,0.,0.]}
    for name,wires,decks in packets(w):
        t=timing['eyes' if name=='eyes' else 'null']
        start=process_time()
        rows[name]=packet=[]
        for cid in IDS:
            c=I.cell(cid,decks)
            ys,_=I.traces(c,wires)
            row=dict(cid=cid)
            packet.append(row)
            if ys is None:
                row['reason']='first deletion'
                continue
            lit=literal(c,wires,ys)
            row['literal']=lit if name=='eyes' else Counter(len(s) for _,_,ss,_ in lit for s in ss)
            assert not any(a for _,_,_,a in lit), 'Stop for manual reading'
            R,edges,rev,events=groups(c,wires,ys)
            row.update(inspect(c,wires,events,rev))
            row['reset']=sorted(R)
            if not R or row['empty']:
                row['reason']='reset' if not R else 'empty pair'
                continue
            budget=50 if name=='eyes' else 1
            cases={}
            a=b=budget
            for i,(e,d) in enumerate(product((1,-1),range(30))):
                z,H=shared(solver,30,83,edges,rev,e,d,(a/(60-i),b/(60-i)))
                a-=z['a'];b-=z['b']
                if H is not None:replay(c,wires,ys,min(R),*signs(H,e,d))
                cases[f'{e},{d}']=z
                t[1]+=z['a'];t[2]+=z['b']
            row['shared']=cases if name=='eyes' else Counter(z['status'] for z in cases.values())
            z,uv=independent(other,30,83,edges,rev,(budget,budget))
            row['independent']=z
            if uv:replay(c,wires,ys,min(R),*uv)
            t[1]+=z['a'];t[2]+=z['b']
        t[0]+=process_time()-start
        print(name,Counter(q.get('reason',q.get('independent',{}).get('status')) for q in packet),t,flush=True)
        if name=='eyes':
            for q in packet:
                print(q['cid'],q['pairs'],q['repeated'],q['different'],len(q['empty']),q.get('independent'),
                      Counter(z['status'] for z in q.get('shared',{}).values()))
            prefixes=Counter(x for q in packet for _,_,ss,_ in q['literal'] for x in ss)
            print(Counter(map(len,prefixes.elements())),[(x,k) for x,k in prefixes.items() if len(x)>=2])
            print('empty pairs',[(q['cid'],q['empty']) for q in packet])
    save('main',dict(packets=rows,rejected=split,cpu=timing,wall=monotonic()-wall))

if __name__=='__main__':
    with process('shared') as solver,process('rows') as other:
        main(solver,other)
