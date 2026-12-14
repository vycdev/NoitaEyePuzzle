"""Check the W683 certificates from count thresholds, plus direct projections."""
import csv
import itertools
import json
import random
import time
from collections import Counter
from boundary import GEN,OUT,save
from pairs import bags

FULL=(1<<82)-1
RULES=('cycle','fresh','common','partial')
BIT=[1<<i for i in range(82)]


def masks(lines):
    # On a visit to a, for k=1..3 mark rows which are now >=k visits
    # behind it. Extremes can increase only at a visit to a.
    reverse=[0]*82
    twice=[0]*82
    three=[0]*82
    cyc=[0]*82
    partial=[0]*82
    for line in lines:
        at_least=[FULL]+[0]*len(line)
        count=[0]*82
        one=[0]*82
        two=[0]*82
        for a in line:
            count[a]+=1
            j=count[a]
            at_least[j]|=BIT[a]
            one[a]|=FULL^at_least[j]
            if j>=2:
                two[a]|=FULL^at_least[j-1]
            if j>=3:
                three[a]|=FULL^at_least[j-2]
        for a in range(82):
            twice[a]|=two[a]
            rev=sum(BIT[b] for b in range(82) if one[b]&BIT[a])
            reverse[a]|=rev
            cyc[a]|=one[a]&rev
            partial[a]|=two[a]&rev
    common=[x|(y&z) for x,y,z in zip(three,twice,reverse)]
    return dict(cycle=[x|y for x,y in zip(cyc,twice)],fresh=twice,common=common,
                partial=[x|y for x,y in zip(partial,three)])


def controls():
    rng=random.Random(723)
    checks=Counter()
    for mode,n in itertools.product(('partial','common'),(27,30)):
        for _ in range(16):
            order=list(range(82))
            rng.shuffle(order)
            groups=[order[i::n] for i in range(n)]
            def subset():
                return [rng.sample(g,rng.randint(1,len(g))) for g in groups]
            start=subset()
            lines=[]
            for j in range(9):
                bags_now=[v[:] for v in start] if mode=='common' else subset()
                for v in bags_now:
                    rng.shuffle(v)
                seq=[]
                for _ in range(120):
                    i=rng.randrange(n)
                    if not bags_now[i]:
                        bags_now[i]=groups[i][:]
                        rng.shuffle(bags_now[i])
                    seq.append(bags_now[i].pop())
                lines.append(bytes(seq))
            graph=masks(lines)
            for g in groups:
                for a,b in itertools.permutations(g,2):
                    assert not graph[mode][a]&BIT[b]
                    assert bags.ok(lines,a,b,'partial')
                    checks[mode]+=1
    return checks


def main():
    before=time.perf_counter()
    plants=controls()
    print('plants',plants,flush=True)
    stats={r:Counter() for r in RULES}
    direct=Counter()
    edges=Counter()
    smallest={}
    with (GEN/'pool.csv').open() as a,(GEN/'shared.csv').open() as b,(GEN/'packets.txt').open() as packets, \
         (OUT/'cliques.tsv').open('w') as proof:
        print('packet',*RULES,sep='\t',file=proof)
        p,s=csv.DictReader(a),csv.DictReader(b)
        for k,line in enumerate(packets):
            key,first,*payload=line.split()
            assert first=='3' and len(payload)==9
            seq=list(map(bytes.fromhex,payload))
            graph=masks(seq)
            rec=[next(p) for _ in range(3)]+[next(s) for _ in range(2)]
            flags={}
            for row in rec:
                assert row['setting']==key
                rule=row.get('rule') or row['initial']
                bits=row.get('certificate_in_rank_order') or row['rank_flags']
                members=[j for j,v in enumerate(bits) if v=='1']
                assert len(members)==int(row['lower']) and len(bits)==82
                if rule in flags:
                    assert flags[rule]==bits
                    continue
                flags[rule]=bits
                stats[rule][len(members)]+=1
                if rule not in smallest or smallest[rule][0]>len(members):
                    smallest[rule]=[len(members),key]
                valid=0
                mask=graph[rule]
                for x,y in itertools.combinations(range(82),2):
                    if not ((mask[x]&BIT[y]) or (mask[y]&BIT[x])):
                        valid+=1
                assert valid==int(row['compatible'])
                for x,y in itertools.combinations(members,2):
                    assert (mask[x]&BIT[y]) or (mask[y]&BIT[x])
                    edges[rule]+=1
                    # W683 directly filters every certified pair. Common
                    # initial state has its own binary automaton in sharedbags.
                    if rule!='common':
                        assert not bags.ok(seq,x,y,rule)
                        direct[rule]+=1
            print(key,*[format(int(flags[r][::-1],2),'x') for r in RULES],sep='\t',file=proof)
            if k%250==0:
                print(k,round(time.perf_counter()-before,3),flush=True)
        assert next(p,None) is None and next(s,None) is None
    assert k+1==json.loads((OUT/'delayed.json').read_text())['packets']
    receipt=dict(checks=plants,hist=stats,smallest=smallest,direct=direct,edges=edges,
                 seconds=time.perf_counter()-before)
    print(receipt)
    save('conflicts',receipt)


if __name__=='__main__':
    main()
