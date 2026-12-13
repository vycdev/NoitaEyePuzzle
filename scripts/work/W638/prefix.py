from draws import *
import time

start=time.process_time()
summary={}
rows=(BULK/'short.txt').read_text().splitlines()
for line in rows[:-1]:
    n,trace,length,m,total,cost,*word=map(int,line.split())
    if len(word)<length:
        word+=[word[-1]]*(length-len(word))
    assert len(word)==length and max(word)<n
    wires=set()
    for a,b in running.PAIRS:
        tr=[]
        raw=running.stream(word,(a,b),False,tr)
        assert raw==audit.scan(word,a,b,False)
        w=emit([[0]+word],(a,b,0))
        assert w==audit.forward([[0]+word],(a,b,0))
        assert audit.invert(w,(a,b,0))==[[0]+word]
        wires.add(tuple(tr) if trace else bytes(w[0]))
    assert len(wires)==8*m
    summary.setdefault(str((n,trace)),[]).append(dict(maximum=m,count_if_full=total,
                tests_to_date=cost,witness=''.join(running.ABC[x] for x in word)))
auditrows=(BULK/'confirm.txt').read_text().splitlines()
for line in auditrows[:-1]:
    n,mode,*counts=map(int,line.split())
    result=summary[str((n,1-mode))][-1]
    assert sum(counts)==result['count_if_full'] and result['maximum']==8
    result['by_distinct_2_to_5']=counts
write(OUT/'prefix.json',dict(data=summary,primary_cpu=rows[-1],replay=auditrows[-1],
                            python_cpu=time.process_time()-start))
