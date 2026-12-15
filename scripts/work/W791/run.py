"""Run after check.py. Literal outputs and anonymous decision counts only."""
import json
from collections import Counter
import csv
from time import process_time
from common import load_eyes,packets,save,RESULT,LOG,moves,laws
from decision import trie,solve
from literal import literal

def trial(name,d,w,clock):
    rows=[]
    for frame in (1,3):
        long=[u[frame:] for u in w]
        short=[u[:12] for u in long]
        tasks=[(long,False),(short,False),(short,True)]
        prep=[trie(u,d,s) for u,s in tasks]
        for rev in (0,1):
            log=LOG[::-1] if rev else LOG
            model=moves(log)
            for a,b,off in laws(83):
                row=[name,frame,rev,a,b]
                for arm,(data,switch) in enumerate(tasks):
                    pair=[]
                    for route in (0,1):
                        begin=process_time()
                        # A permanent 12-clock witness is already a switch witness.
                        # At each longer horizon re-solve independently from scratch.
                        if switch:
                            n=0
                            z=('pass',-1,0)
                            for length in range(row[9]+1 if row[9]>=0 else 13,13):
                                unique=list(dict.fromkeys(tuple(x[:length]) for x in data))
                                tag,t,add=solve(unique,d,log,model,off,switch=True,route=route,
                                    cap=200000-n,budget=1000-clock[route]-(process_time()-begin))
                                n+=add
                                z=tag,t,n
                                if tag!='pass':
                                    assert t==length-1 or tag=='cap'
                                    break
                        else:
                            z=solve(data,d,log,model,off,route=route,
                                    budget=1000-clock[route],prepared=prep[arm])
                        clock[route]+=process_time()-begin
                        pair.append(z)
                    assert -2 not in [q[1] for q in pair],(row,pair)
                    assert pair[0][1]==pair[1][1],(row,pair)
                    row.extend([pair[0][1],pair[0][0],pair[0][2],pair[1][2]])
                assert row[9]==(row[5] if row[5]<12 else -1)
                assert row[13]==-1 or (0<=row[9]<=row[13])
                rows.append(row)
    assert len(rows)==664
    return rows

def summarize(rows):
    out=[]
    for frame in (1,3):
        for rev in (0,1):
            rr=[r for r in rows if r[1:3]==[frame,rev]]
            assert len(rr)==166
            out.append(dict(frame=frame,rev=rev,failures=[Counter(r[j] for r in rr) for j in (5,9,13)],
                            reasons=Counter(r[6] for r in rr),
                            splits=[sum(r[j] for r in rr) for j in (7,8,11,12,15,16)],
                            peak=max(max(r[j] for j in (7,8,11,12,15,16)) for r in rr),
                            later_switch=sum(r[9]!=r[13] for r in rr)))
    return out

if __name__=='__main__':
    check=json.loads((RESULT/'checks.json').read_text())
    assert len(check['edits'])==32 and check['plants']['counts']['literal_panels']==432
    w,tree=load_eyes()
    inputs=list(packets(w))
    # Literal and decision arms run on the 16 controls before the target.
    times=[0,0]
    out={'opening':tree,'decision':{},'boundary_equal':{}}
    with (RESULT/'cells.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['packet','frame','reverse','a','b']+
            [arm+'_'+key for arm in ('full','per12','switch12') for key in ('t','reason','pos','gather')])
        for batch in (inputs[:-1],inputs[-1:]):
            lit=literal([(name,d,u,0,[0]*7) for name,d,u in batch])
            for name,d,u in batch:
                desc=lit[name]
                print(name,'literal',desc['cpu'],desc['distinct'],desc['readings'],flush=True)
                save('literal_'+name+'.json',desc)
                out['boundary_equal'][name]=[sum(x[k-1]==x[k] for x in u) for k in (1,3)]
                rows=trial(name,d,u,times)
                writer.writerows(rows)
                f.flush()
                out['decision'][name]=summarize(rows)
                print(name,times,Counter(r[5] for r in rows),Counter(r[13] for r in rows),flush=True)
                out['cpu']=times
                save('decision.json',out)
