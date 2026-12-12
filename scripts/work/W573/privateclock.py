from states import old, time, sys, json, OUT, TMP, subprocess, random


def run(packet,banks,rev):
    data = ' '.join(map(str,banks))+' 0\n'+''.join(
        ' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans=subprocess.check_output([str(TMP/'privateclock'),str(rev)],
                                input=data,text=True,timeout=300)
    result={}
    for line in ans.splitlines():
        c,*xs=line.split()
        v=list(map(int,xs))
        if c=='B':
            bank=v[0]
            result[bank]=[v[1:]]
        else:
            assert c=='T'
            result[bank].append(v)
    return dict(seconds=time.monotonic()-begin,results=result)


if __name__=='__main__':
    r=random.Random(57311)
    fixed=list(range(3,30))
    packet=[]
    for n in old.w539.LENGTHS:
        deck=list(range(83))
        r.shuffle(deck)
        row=[]
        for t in range(n):
            g=deck.pop(r.choice(fixed))
            deck.insert(82 if t%2 else 0,g)
            row.append(g)
        packet.append(row)
    control=sum(1<<d for d in fixed)
    banks=list(map(int,json.loads((OUT/'groups.json').read_text())['panels']))
    report=[]
    for rev in (0,1):
        ctrl=run(packet,[control],rev)
        assert all(v[0] for v in ctrl['results'][control][1:])
        result=run(old.w539.eyes(),banks,rev)
        result['control_seconds']=ctrl['seconds']
        report.append(result)
        print(rev,result['seconds'],{k:[x[0] for x in v[1:]] for k,v in result['results'].items()},flush=True)
    for k in banks:
        a,b=[t['results'][k] for t in report]
        assert a[0]==b[0] and [x[0] for x in a[1:]]==[x[0] for x in b[1:]]
    (OUT/'privateclock.json').write_text(json.dumps(report)+'\n')
