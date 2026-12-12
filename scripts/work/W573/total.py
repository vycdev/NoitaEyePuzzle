"""Charge two to skip a panel in the lower bound. Strict upper with two updates."""
from update import old, time, sys, json, OUT, TMP, subprocess, plant, random


def run(packet,rev,supplied=None):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin=time.monotonic()
    cmd=[str(TMP/'total'),str(rev)]
    if supplied is not None:
        cmd.append(str(supplied))
    status=subprocess.run(cmd,input=data,text=True,capture_output=True,timeout=1200,check=True)
    records,choices,changes,starts,positions=[],[],[],[],[]
    for line in status.stdout.splitlines():
        c,*xs=line.split()
        v=list(map(int,xs))
        if c=='B':
            records.append(v)
        elif c=='Y':
            lower,upper,code,bank,relaxed,strict,checked,peak=v
        else:
            assert c=='W'
            choices.append(v)
    assert lower==min(v[1] for v in records)<=upper and old.pop(bank)<=27
    assert len(choices)==9
    table=old.TABLES[code]
    for p,(row,option) in enumerate(zip(packet,choices)):
        s,a,x,b,y=option
        starts.append(s)
        word=''
        for t,g in enumerate(row):
            q=table[2*s+(g in row[:t])]
            if t==a or t==b:
                delta=x if t==a else y
                alt=(q+delta)%4 if rev else q^delta
                assert alt!=q
                changes.append([p,t,q,alt])
                q=alt
            word+='FB'[q//2]
            s=q%2
        demands=old.w539.piles([row],word,83)
        positions.append([next(i for i in range(l,h+1) if bank>>min(i,82-i)&1)
                          for l,h,*_ in demands])
    assert len(changes)==upper
    return dict(seconds=time.monotonic()-begin,lower=lower,upper=upper,table=table,
                bank=bank,relaxed=relaxed,strict=strict,checked=checked,peak=peak,
                starts=starts,changes=changes,positions=positions,records=records)


if __name__=='__main__':
    rev=int(sys.argv[1])
    ctrl=run(plant(),rev,random.Random(57312).randrange(256))
    assert ctrl['upper']<=9
    print('control',rev,ctrl['seconds'],ctrl['lower'],ctrl['upper'],flush=True)
    result=run(old.w539.eyes(),rev)
    print(rev,{k:v for k,v in result.items() if k not in ['positions','records']},flush=True)
    (OUT/f'total{rev}.json').write_text(json.dumps(dict(control=ctrl,eyes=result))+'\n')
