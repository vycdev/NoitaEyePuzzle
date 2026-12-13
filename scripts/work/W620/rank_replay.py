from rank import *

start=time.monotonic()
audit={}
for v,cut,ks in [(L,9,range(9,13)),(S,7,[11,12])]:
    keys=sorted(zip(v,L))
    name='len' if v==L else 'sum'
    for k in ks:
        tag=name+str(k)
        for i in range(12):
            s=sum(1<<j for j in rng('rank-'+tag,i).sample(range(15),cut))
            assert run(labels(),keys,k,cut,s)==run(labels(),keys,k,cut,s,'rank_replay')
        row=run(labels(),keys,k,9 if v==L else 8,-1,'rank_replay')
        print(tag,row,time.monotonic()-start)
        audit[tag]=row
audit['seconds']=time.monotonic()-start
(OUT/'rank_replay.json').write_text(json.dumps(audit)+'\n')
