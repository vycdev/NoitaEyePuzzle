"""Fresh dual search. A positive is never credited before full slot replay."""
from base import *

def run(route):
    c.lib(route)
    assert len(json.loads((OUT/'practice.json').read_text())['practice'])==48
    rows=inputs()
    aliases={}
    start=time.monotonic()
    data=[]
    for tag,wire,decks in list(controls(rows))+[('eyes',rows,w.DECKS)]:
        tic=time.process_time()
        cases=[]
        for cell,period in it.product(CELLS,(2,1)):
            stop,frame,inv=cell
            g=c.body(wire,frame)
            b=bar(wire,decks[stop],frame)
            check_prefix(wire,frame)
            h=max(map(len,g))
            banned=[p for p,row in enumerate(g) if c.masks(stop,inv,h)[0][b]==row[0]]
            key=('heads' if tag.startswith('heads') else tag,cell,period,bool(banned))
            alias=None
            if key in aliases:
                alias,m,tr=aliases[key]
                m=dict(status=m['status'])
            else:
                m,tr=c.solve(route,g,runs(frame,period),stop,inv,b,budget=50 if tag=='eyes' else 3)
                if m['status']!=-1:aliases[key]=(tag,m,tr)
            record=dict(cell=cell,period=period,first_bar=banned,alias=alias,**m)
            if tr:
                rec=replay(wire,decks,cell,tr,period)
                if rec is None:
                    print('continue needed',route,tag,cell,period,flush=True)
                    record.update(status=-2)
                else:
                    record.update(witness=rec)
            cases.append(record)
        dt=time.process_time()-tic
        data.append(dict(tag=tag,cases=cases,cpu=dt))
        print(route,tag,' '.join(''.join({-2:'!',-1:'?',0:'-',1:'+'}[x['status']] for x in cases if x['period']==u) for u in (2,1)),round(dt,3),flush=True)
        assert sum(d['cpu'] for d in data if d['tag']!='eyes')<510
        save(route,dict(packets=data,elapsed=time.monotonic()-start))

if __name__=='__main__':run(sys.argv[1])
