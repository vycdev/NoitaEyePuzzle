"""Repeat the partial header-timing comparison cells within their original cap."""
from delays import *

if __name__=='__main__':
    w,_=public()
    packets_by_name={name:(v,d) for name,v,d in packets(w)}
    old=json.loads((OUT/'delays.json').read_text())
    start=process_time()
    repeats=[]
    spent=0.
    with process('delays') as proc:
        for name,rows in old['null']['packets'].items():
            wires,decks=packets_by_name[name]
            for z in rows:
                if z.get('local_pass')==z.get('proof'):continue
                if spent>23:break
                c=L.Cell(z['cid'],decks)
                r=send(proc,c,wires,2)
                assert z['local_pass']==r['local_pass']
                repeats.append([name,z['cid'],r])
                spent+=r['cpu']
    print(repeats)
    save('delayfinish',dict(cpu=process_time()-start,retries=repeats))
