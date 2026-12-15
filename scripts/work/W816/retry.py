"""Repeat incomplete comparison batches with remaining budgets."""
from scan import *

if __name__=='__main__':
    I.prepare()
    w,_=public()
    work={}
    with process('scan') as proc:
        cat,_=catalogue(proc)
        for mode,job in enumerate(('columns','clock'),1):
            t=process_time()
            data=json.loads((OUT/(job+'.json')).read_text())
            out=[]
            for name,wires,decks in packets(w):
                for row in data['packets'][name]:
                    if not row['unknown'] and row['count']==row['requested']:continue
                    c=L.Cell(row['cid'],decks)
                    z=submit(proc,c,wires,mode,cat[c.A].index(sorted(c.C)),10,3)
                    assert z['count']==z['requested'] and not z['unknown']
                    print(job,name,z)
                    out.append([name,z])
            work[job]=dict(cpu=process_time()-t,rows=out)
    save('retry',work)
