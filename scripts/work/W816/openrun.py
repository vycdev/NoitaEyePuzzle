"""Partition the unrestricted-initialization checks without double counting."""
from biasrun import *

def execute(proc,samples,budget,book,job):
    py,wall=process_time(),monotonic()
    worklist=[]
    for name,w,d in samples:
        for record in book[name]['records']:
            cid=record['cid']
            view=record.get('limited',record['local'])
            assert all(q['complete'] for q in view)
            hist=view[0]['counts']
            for start,stop in [(1,3),(4,9)]:
                if job!='null':
                    group=str(cid) if start==4 and cid in (13,23) else 'small'
                    if group!=job:continue
                if len(hist)<stop:continue
                total=sum(hist[start-1:stop])
                if total:worklist.append((start,total,cid,name,stop,w,d,hist))
    worklist.sort(key=lambda t:t[:4])
    a=b=0.
    done=[]
    for i,(start,total,cid,name,stop,w,d,hist) in enumerate(worklist):
        room=budget-2-max(a,b)-(process_time()-py)
        if room<.1:break
        cap=room if job!='null' else min(room,.45+room/(len(worklist)-i))
        c=L.Cell(cid,d)
        z=send(proc,c,w,start,stop,cap,.3 if job!='null' else .025)
        assert all(q['total']==hist[k-1] for k,q in z['width'].items())
        init,sa,sb,elapsed=z['cpu']
        a+=elapsed-sb;b+=elapsed-sa
        done.append([name,cid,start,z])
        if i%50==0 or total>30000:
            print(i,name,cid,start,total,sum(v['done'] for v in z['width'].values()),
                  sum(map(len,z['caps'].values())),round(a,2),round(b,2),flush=True)
        if job!='null':
            save('open_'+job,dict(batches=len(worklist),cases=done,cpu=[process_time()-py,a,b],wall=monotonic()-wall))
    return dict(batches=len(worklist),cases=done,cpu=[process_time()-py,a,b],wall=monotonic()-wall)

if __name__=='__main__':
    job=sys.argv[1]
    limit={'small':185,'null':75,'13':280,'23':490}[job]
    book=json.loads((OUT/'opening.json').read_text())['packets']
    w,_=public()
    group=list(packets(w))
    with process('initialrun') as proc:
        result=execute(proc,group[:-1] if job=='null' else group[-1:],limit,book,job)
        save('open_'+job,result)
