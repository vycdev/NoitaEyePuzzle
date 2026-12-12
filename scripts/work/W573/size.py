"""Variable deck-size boundaries. Require independent replay of every winner."""
from states import old, time, sys, json, OUT, TMP, subprocess, random
from screen573 import trace


def run(packet,rev):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    ans = subprocess.check_output([str(TMP/'size'),str(rev)],input=data,text=True,timeout=300)
    result = {}
    for line in ans.splitlines()[:-1]:
        n,r,c,j,*settings=map(int,line.split())
        if j>=0:
            parts = []
            for p,row in enumerate(packet):
                records = trace(row,old.TABLES[j],settings[9+p],p,settings[p],True)[0]
                parts.append(old.reduce_rows(records))
            assert old.score(parts)[1]==c
        result[n]=[r,c,j,settings]
    return dict(seconds=time.monotonic()-begin,results=result,
                branches=list(map(int,ans.splitlines()[-1].split())))


if __name__=='__main__':
    report = []
    packet=old.w539.eyes()
    for rev in (0,1):
        # Supplied absolute positions fold to a legal shared 27-bank.
        plant,sites,table,starts,bank=old.plant(2)
        assert max(map(lambda x:len(set(x)),plant))>=41
        trial=run(plant,rev)
        assert trial['results'][-1][1]<=trial['results'][83][1]<=27
        result=run(packet,rev)
        assert result['results'][83][1]==33
        result['control_seconds']=trial['seconds']
        report.append(result)
        print(rev,result['seconds'],result['results'][-1],result['branches'],flush=True)
    a,b=report
    assert {n:v[:2] for n,v in a['results'].items()}=={n:v[:2] for n,v in b['results'].items()}
    print([(n,v[:2]) for n,v in a['results'].items()])
    (OUT/'size.json').write_text(json.dumps(report)+'\n')
