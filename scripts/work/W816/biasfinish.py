"""Accounting and retries for the outstanding three-bias comparison cases."""
from biasrun import *

if __name__=='__main__':
    I.prepare()
    w,_=public()
    packets_by_name={name:(v,d) for name,v,d in packets(w)}
    old=json.loads((OUT/'bias_null.json').read_text())
    local=json.loads((OUT/'bias.json').read_text())
    report=dict(counts=[],retries=[])
    py=process_time()
    a=b=0.
    with process('bias') as proc:
        for name,(wires,decks) in packets_by_name.items():
            for record in local['packets'][name]['records']:
                if 'limited' not in record:continue
                cid=record['cid']
                cap=min(.35,2.7-max(a,b)-(process_time()-py))
                if cap<=0:break
                z=request(proc,L.Cell(cid,decks),wires,9,cap)
                a+=z[0]['cpu'];b+=z[1]['cpu']
                if all(q['complete'] for q in z):
                    assert record['limited'][0]['counts']==z[0]['counts'][:3]
                report['counts'].append([name,cid,z])
    report['localcpu']=[process_time()-py,a,b]
    todo=[]
    for name,cid,k,z in old['cases']:
        for key,row in z['width'].items():
            missing=z['caps'].get(key,[])[:]
            if key=='3':missing.extend(range(row['done'],row['total']))
            if missing:todo.append((int(key),len(missing),cid,name,missing))
    a=b=0.
    py=process_time()
    with process('biasrun') as proc:
        for k,n,cid,name,missing in sorted(todo):
            cap=16.5-max(a,b)-(process_time()-py)
            if cap<.3:break
            wires,decks=packets_by_name[name]
            c=L.Cell(cid,decks)
            z=send(proc,c,wires,k,k,cap,.25,order=1,indices=missing)
            init,sa,sb,elapsed=z['cpu']
            a+=elapsed-sb;b+=elapsed-sa
            report['retries'].append([name,cid,k,z])
            print(k,name,cid,z['width'][k],round(max(a,b),2),flush=True)
    report['cpu']=[process_time()-py,a,b]
    save('biasfinish',report)
