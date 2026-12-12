"""Grade discovery order and the full survivors, by split."""
from collections import Counter
import sys
from time import process_time
from trial import G,R,read,write,utc
from replay import seals,audit_tape
from split import clip
from decide import test


def record(decision,counts,kind):
    for method,res in decision.items():
        counts[kind+'_'+method+'_s']+=res['cpu']
        counts[kind+'_'+method+'_'+res['verdict']]+=1
    return decision['graph']['verdict']


def grade(h):
    start=process_time()
    base,out=(G,R) if h==24 else (G/str(h),R/str(h))
    times=seals(base,out)
    controls=read(R/'replay.json')['rows']
    rows={}
    counts=Counter()
    for a in read(G/'reveal.json')['answers'].values():
        if a['role']!='plant':
            continue
        i=a['group']
        key=controls[str(i)]
        gen=key['generator']
        status,queries,full,moves,results=audit_tape(base,h,a)
        rank=next((m['index'] for m in moves if m['move']==gen),None)
        keep=[]
        unknown=[]
        horizons=[]
        for m,r in zip(moves,results,strict=True):
            decision=record(r['opening'],counts,'opening')
            bad=record(r['decoy'],counts,'decoy')
            assert bad=='UNSAT'
            if decision=='SAT':
                keep.append(m['index'])
            if decision=='UNKNOWN':
                unknown.append(m['index'])
            if h==30 or m['move']==gen:
                assert decision!='UNSAT'
            stops={}
            for j in range(h+1,30):
                trial=test(clip(full,j),m)
                verdict=record(trial,counts,'intermediate')
                stops[j]=verdict
                if verdict=='UNSAT':
                    assert decision!='SAT'
                    break
            stops[30]=decision
            horizons.append(stops)
        unique=len(keep)==1 and not unknown
        counts.update(dict(offers=len(moves),empty=not moves,queries=queries,
            first=rank==1,offered=rank is not None,absent=rank is None,
            first_correct=rank==1 and 1 in keep,first_wrong=rank!=1 and 1 in keep,
            retained=rank in keep,unique_correct=unique and rank in keep,
            unique_wrong=unique and rank not in keep,tied=len(keep)>1,
            no_selection=not keep and not unknown,unknown=bool(unknown),survivors=len(keep),
            proposal_s=status['total_cpu_s']))
        counts[status['status']]+=1
        rows[i]=dict(pair=a['pair'],width=a['width'],rank=rank,keep=keep,unknown=unknown,
                     n=len(moves),queries=queries,proposal=status,horizons=horizons,offers=results)
    assert len(rows)==12
    write(out/'scores.json',dict(utc=utc(),sealed=times,cpu=process_time()-start,
                                counts=counts,rows=rows))
    print(h,dict(counts))
    for i,r in sorted(rows.items()):
        print(i,r['width'],r['n'],r['rank'],r['keep'],round(r['proposal']['total_cpu_s'],2))


if __name__=='__main__':
    grade(int(sys.argv[1]))
