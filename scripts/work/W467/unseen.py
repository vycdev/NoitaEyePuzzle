"""A permutation upper bound granting true visible roles in training."""
from power_bounds import *

def main():
    start=time.monotonic()
    key=load(G/'key.json')
    plant=load(R/'plant.json')
    events=defaultdict(list)
    counts_by=Counter()
    for (tag,mode,profile,arm),seq in zip(key['index'],load(G/'flat.json')):
        if arm!='plant':continue
        row=plant[tag+'.'+mode+'.'+profile]
        hidden=set(range(83))-{66}-{x for i in TRAIN for x in seq[i][24:]}
        a,b=(len(hidden&set(role)) for role in row['true'])
        u=len(hidden)
        assert a+b==6-row['visible']
        guesses=comb(u,a)*comb(u-a,b)
        assert guesses==comb(u,a+b)*comb(a+b,a)
        if guesses<=100000:
            assert guesses==sum(1 for first in combinations(hidden,a) for second in combinations(hidden-set(first),b))
            counts_by['enumerated']+=1
        counts_by['total']+=1
        events['.'.join([tag[:2],mode,profile])].append([tag,u,a,b,guesses,row['oracle']['passed']])
    summary={}
    for k,rows in sorted(events.items()):
        ps=[Q(int(passed),g) for tag,u,a,b,g,passed in rows]
        summary[k]=dict(expected=float(sum(ps)),prob=float(tail(ps)),exact=str(tail(ps)),
                        opportunities=sum(p>0 for p in ps),definite=sum(p==1 for p in ps))
        print(k,summary[k])
    (R/'unseen.json').write_text(json.dumps(dict(stats=summary,rows=events,checks=counts_by,
                         seconds=time.monotonic()-start),separators=(',',':'))+'\n')
if __name__=='__main__':main()
