"""Complete the last omitted panel using three substitutions."""
from update import old, time, sys, json, OUT, TMP, subprocess, random


def run(packet,rev,j,p,k):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin=time.monotonic()
    ans=subprocess.check_output([str(TMP/'complete'),str(rev),str(j),str(p),str(k)],
                                input=data,text=True,timeout=600)
    return dict(seconds=time.monotonic()-begin,
                rows=[[line[0],*map(int,line.split()[1:])] for line in ans.splitlines()])


def control(rev,j):
    r=random.Random(57315)
    table=old.TABLES[j]
    packet=[]
    bank=r.sample(range(42),27)
    for n in old.w539.LENGTHS:
        deck=list(range(83))
        r.shuffle(deck)
        s=0
        row=[]
        for t in range(n):
            d=r.choice(bank)
            g=deck.pop(r.choice([d,82-d]))
            q=table[2*s+(g in row)]
            if t in [10,23,51]:
                q^=2
            deck.insert(0 if q<2 else 82,g)
            s=q%2
            row.append(g)
        packet.append(row)
    result=run(packet,rev,j,5,sum(1<<d for d in bank))
    assert result['rows'][0][1]
    return result


def verify(packet,rev,j,p,choices,record):
    table=old.TABLES[j]
    tag,yes,n,k,start,*edits=record
    assert tag=='C' and yes and old.pop(k)<=27
    walks,starts,mods=[],[],[]
    for i,row in enumerate(packet):
        s,t,x,u,y=choices[5*i:5*i+5]
        if i==p:
            s=start
            changes=dict(zip(edits[::3],edits[2::3]))
        else:
            changes={t:x,u:y}
        starts.append(s)
        word=''
        for a,g in enumerate(row):
            q=table[2*s+(g in row[:a])]
            if a in changes:
                v=changes[a]
                alt=v if i==p else ((q+v)%4 if rev else q^v)
                assert alt!=q
                mods.append([i,a,q,alt])
                q=alt
            word+='FB'[q//2]
            s=q%2
        demands=old.w539.piles([row],word,83)
        walks.append([next(b for b in range(l,h+1) if k>>min(b,82-b)&1)
                      for l,h,*_ in demands])
    assert len(mods)==10
    return dict(bank=k,table=table,starts=starts,changes=mods,positions=walks)


if __name__=='__main__':
    rev=int(sys.argv[1])
    packet=old.w539.eyes()
    records=json.loads((OUT/f'gap{rev}.json').read_text())['eyes']['records']
    v,=[r for r in records if r[1]==10]
    j,k,choices=v[0],v[5],v[6:]
    p=choices.index(-2)//5
    ctrl=control(rev,j)
    result=run(packet,rev,j,p,k)
    print(rev,result,flush=True)
    records=result['rows']
    if records[-1][1]:
        if not records[0][1]:
            _,p,*choices=records[-2]
        result['witness']=verify(packet,rev,j,p,choices,records[-1])
    else:
        assert sorted(v[1] for v in records if v[0]=='G')==list(range(9))
    (OUT/f'complete{rev}.json').write_text(json.dumps(dict(control=ctrl,eyes=result))+'\n')
