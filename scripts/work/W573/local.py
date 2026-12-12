"""Minimum maximum misses. Require full-deck replay of a legal bank."""
from states import old, time, sys, json, OUT, TMP, subprocess
from collections import Counter


def run(packet,k,allow,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans=subprocess.check_output([str(TMP/'local'),str(k),str(allow),str(rev)],
                                input=data,text=True,timeout=300)
    yes,viable,nodes,leaves,j,bits,bank=map(int,ans.split())
    result=dict(seconds=time.monotonic()-begin,viable=viable,nodes=nodes,leaves=leaves)
    if yes:
        assert old.pop(bank)==k
        table=old.TABLES[j]
        starts=[bits>>p&1 for p in range(9)]
        positions,missed=[],[]
        for p,(row,s) in enumerate(zip(packet,starts)):
            deck=[None]*83
            walk=[]
            for t,g in enumerate(row):
                seen=g in deck
                idx=min((i for i,x in enumerate(deck) if x==(g if seen else None)),
                        key=lambda r:1-(bank>>min(r,82-r)&1))
                if not bank>>min(idx,82-idx)&1:
                    missed.append([p,t,idx])
                side,s=divmod(table[2*s+seen],2)
                deck.pop(idx)
                deck.insert(82 if side else 0,g)
                walk.append(idx)
            positions.append(walk)
        assert max(Counter(p for p,t,d in missed).values(),default=0)<=allow
        result.update(table=table,starts=starts,bank=bank,missed=missed,positions=positions)
    return result


if __name__=='__main__':
    packet=old.w539.eyes()
    report={}
    for rev in [0,1]:
        assert 'bank' in run(old.plant(2)[0],27,0,rev)
        for k,low,high in [(30,1,2),(27,2,4)]:
            for a in range(low,high+1):
                result=run(packet,k,a,rev)
                print(rev,k,a,{j:v for j,v in result.items() if j!='positions'},flush=True)
                report[f'{rev}-{k}-{a}']=result
                if 'bank' in result:
                    break
            assert 'bank' in result
    (OUT/'local.json').write_text(json.dumps(report)+'\n')
