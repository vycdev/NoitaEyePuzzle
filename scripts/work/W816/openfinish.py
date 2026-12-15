"""Additional timed control using the new proof interpreter, same indices."""
from biasrun import *

def run(proc):
    w,_=public()
    packets_by_name={name:(v,d) for name,v,d in packets(w)}
    old=json.loads((OUT/'open_null.json').read_text())
    book=json.loads((OUT/'opening.json').read_text())['packets']
    task=[]
    visited=set()
    for name,cid,k,z in old['cases']:
        for key,row in z['width'].items():
            missing=z['caps'].get(key,[])[:]
            if int(key)<=3:missing.extend(range(row['done'],row['total']))
            if missing:task.append((int(key),len(missing),cid,name,missing))
            visited.add((name,cid,int(key)))
    for name,v in book.items():
        if name=='eyes':continue
        for record in v['records']:
            hist=record.get('limited',record['local'])[0]['counts']
            for k,n in enumerate(hist[:3],1):
                if n and (name,record['cid'],k) not in visited:
                    task.append((k,n,record['cid'],name,list(range(n))))
    py=process_time()
    a=b=0.
    results=[]
    for k,n,cid,name,missing in sorted(task):
        cap=46-max(a,b)-(process_time()-py)
        if cap<.5:break
        wires,decks=packets_by_name[name]
        c=L.Cell(cid,decks)
        z=send(proc,c,wires,k,k,cap,.3,order=1,indices=missing)
        init,sa,sb,elapsed=z['cpu']
        a+=elapsed-sb;b+=elapsed-sa
        results.append([name,cid,k,z])
        if n>3000:print(name,cid,k,n,z['width'][k]['proof'],a,b,flush=True)
    save('openfinish',dict(cpu=[process_time()-py,a,b],retries=results))

if __name__=='__main__':
    with process('quick') as proc:run(proc)
