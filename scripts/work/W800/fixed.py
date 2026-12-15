"""The fixed constant and variable decision menus. No fitted keys."""
from common import *

def packets():
    rows=w.inputs()
    return list(controls(rows))+[('eyes',rows,w.DECKS)]

def constants():
    tic=time.process_time()
    start=time.monotonic()
    out=[]
    for tag,rows,decks in packets():
        hist=Counter()
        identity=[]
        records=[]
        for cell in CELLS:
            stop,frame,inv=cell
            g=body(rows,frame)
            b=bar(decks[stop],frame)
            h=max(map(len,g))
            assert not any(w.conflicts(g,0,links(frame)))
            identity.append(len(failures(g,b)))
            for width in range(2,17):
                seq=[i-i%width for i in range(h)]
                d=replay(rows,decks,cell,seq)
                # Same covering starts on both sides preserve both equalities.
                assert all(x[1]==x[5]==0 for x in d['spans'])
                for route in ROUTES:
                    got,_=solve(route,g,links(frame),stop,inv,b,lo=width,limit=width,count=True)
                    assert got['ways']==int(not (d['bars'] or d['failed']))
                hist[d['failed']]+=1
                if tag=='eyes':records.append(d)
        out.append(dict(tag=tag,identity_bad=identity,failed_hist=hist,records=records))
        print(tag,hist,flush=True)
    dump('constant.json',dict(cells=CELLS,widths=list(range(2,17)),packets=out,
         cpu=time.process_time()-tic,elapsed=time.monotonic()-start))

def run(route):
    lib(route)
    out=[]
    start=time.monotonic()
    menu=packets()
    for subset,cap in [(menu[:-1],600),(menu[-1:],1500)]:
        tic=time.process_time()
        remaining=len(subset)*len(CELLS)
        for tag,rows,decks in subset:
            records=[]
            for cell in CELLS:
                budget=(cap-(time.process_time()-tic))/remaining
                remaining-=1
                assert budget>0
                m=run_one(route,rows,decks,cell,budget)
                records.append(m)
                if tag=='eyes' or m['status']<0:print(tag,cell,m,flush=True)
            out.append(dict(tag=tag,cases=records))
            print(route,tag,[d['status'] for d in records],round(time.process_time()-tic,3),flush=True)
    dump(route+'.json',dict(cells=CELLS,packets=out,elapsed=time.monotonic()-start))

if __name__=='__main__':
    ctrl=json.loads((OUT/'controls.json').read_text())
    assert len(ctrl['practice'])==48
    if sys.argv[1]=='constant':constants()
    else:run(sys.argv[1])
