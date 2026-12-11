"""Simultaneous ceilings for all disjoint splits with nominal sign resolution."""
from verify import *
from calibrate import observed_rank

def main():
    start=time.monotonic()
    key=load(G/'key.json')
    flat=load(G/'flat.json')
    tapes=dict(zip(map(tuple,key['index']),flat))
    data={}
    for tag,rec in key['records'].items():
        t=tapes[tag,'reset','clean','plant']
        names=rec['names']
        roles=[{names[x+str(i)] for i in range(3)} for x in 'AB']
        all_names=set.union(*roles)
        observed=[]
        for i,row in enumerate(rec['plans']):
            seq=t[i][24:]
            loc=[p for p,x,k in row['sites']['plant'] if k>=0]
            m=len(loc)//2
            reverse=sum(y-x<=4 for x,y in zip(loc[1::2],loc[2::2]))
            assert [m,reverse]==counts(seq,*roles)
            assert m==0 or reverse<m
            labels=set(seq)&all_names
            assert labels=={names[x] for mark in row['marks'] for x in mark[2:]}
            observed.append((labels,m,reverse))
        data[tag]=observed
    results=[]
    for n in range(1,5):
        for chosen in combinations(range(9),n):
            test=sorted(set(range(9))-set(chosen))
            row={book:[0,0,0,0] for book in ['EN','FI','GR']}
            for tag,events in data.items():
                vis=len(set().union(*(events[i][0] for i in chosen)))==6
                fr=[events[i][1:] for i in test]
                units=sum(f>0 for f,r in fr)
                rank=observed_rank(fr)
                assert rank==2**(len(test)-units)
                exposure=sum(map(sum,fr))>=12
                out=row[tag[:2]]
                out[0]+=vis and units>=5 and exposure
                out[1]+=vis and units>=5
                out[2]+=vis
                out[3]+=units>=5 and exposure
            results.append([chosen,row])
    for n in range(1,5):
        rows=[r for c,r in results if len(c)==n]
        for j in range(2):
            print(n,j,[max(row[b][j] for row in rows) for b in ('EN','FI','GR')],
                  max(min(v[j] for v in row.values()) for row in rows))
    invariant={}
    for name,row in load(R/'plant.json').items():
        if row['law']['size']!=row['law']['denom']:continue
        tag,mode,profile=name.split('.')
        rec=key['records'][tag]
        lookup={z:x for x,z in rec['names'].items()}
        lookup.update({z:c for c,bank in rec['banks'].items() for z in bank})
        invariant[name]=[lookup[x] for x in row['chosen']]
    print(invariant)
    (R/'layouts.json').write_text(json.dumps(dict(results=results,invariant=invariant,
                                  seconds=time.monotonic()-start),separators=(',',':'))+'\n')
if __name__=='__main__':main()
