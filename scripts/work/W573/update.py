"""One exceptional action per panel, scored by number used."""
from states import old, time, sys, json, OUT, TMP, subprocess, random


def run(packet,k,rev,limit=1):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans=subprocess.check_output([str(TMP/'update'),str(k),str(rev),str(limit)],
                                input=data,text=True,timeout=900 if limit==2 else 600)
    lines=ans.splitlines()
    best,j,bank,tested,checked,nodes,peak=map(int,lines[0].split())
    result=dict(seconds=time.monotonic()-begin,best=best,descriptions=tested,
                checked=checked,nodes=nodes,peak=peak)
    if j>=0:
        assert old.pop(bank)<=k and len(lines)==10
        table=old.TABLES[j]
        walks,changes,starts=[],[],[]
        for p,(row,line) in enumerate(zip(packet,lines[1:])):
            s,t,delta,*extra=map(int,line.split())
            faults={t:delta}
            if extra: faults[extra[0]]=extra[1]
            starts.append(s)
            deck=[None]*83
            walk=[]
            for i,g in enumerate(row):
                seen=g in deck
                idx=next(r for r,x in enumerate(deck) if x==(g if seen else None)
                         and bank>>min(r,82-r)&1)
                action=table[s*2+seen]
                if i in faults:
                    delta=faults[i]
                    replacement=(action+delta)%4 if rev else action^delta
                    assert replacement!=action
                    changes.append([p,i,action,replacement])
                    action=replacement
                deck.pop(idx)
                deck.insert(0 if action<2 else 82,g)
                s=action%2
                walk.append(idx)
            walks.append(walk)
        assert len({x[0] for x in changes})==best
        result.update(table=table,bank=bank,starts=starts,changes=changes,positions=walks)
    else:
        assert best==10
    return result


def plant():
    rand=random.Random(57312)
    table=rand.choice(old.TABLES)
    bank=rand.sample(range(42),27)
    packet=[]
    for n in old.w539.LENGTHS:
        deck=list(range(83))
        rand.shuffle(deck)
        s=rand.randrange(2)
        t=rand.randrange(5,30)
        row=[]
        for i in range(n):
            d=rand.choice(bank)
            g=deck.pop(rand.choice([d,82-d]))
            q=table[2*s+(g in row)]
            if i==t:
                q^=rand.randrange(1,4)
            deck.insert(0 if q<2 else 82,g)
            s=q%2
            row.append(g)
        packet.append(row)
    return packet


if __name__=='__main__':
    packet=old.w539.eyes()
    reports=[]
    for rev in (0,1):
        result={}
        for k in (32,33):
            assert run(packet,k,rev,0)['best']==(10 if k==32 else 0)
        control=run(plant(),27,rev)
        assert control['best']<=9
        print(rev,'plant',control['seconds'],control['best'],flush=True)
        result['control']=control
        for k in (30,27):
            result[k]=run(packet,k,rev)
            print(rev,k,{a:b for a,b in result[k].items() if a!='positions'},flush=True)
        reports.append(result)
    assert all(reports[0][k]['best']==reports[1][k]['best'] for k in (27,30))
    (OUT/'update.json').write_text(json.dumps(reports)+'\n')
