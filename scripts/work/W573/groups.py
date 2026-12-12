"""Minimum number of different tables at 27. No coupling except the read bank."""
from states import old, time, sys, json, OUT, TMP, subprocess, witness
from collections import Counter


def digits(x,b,n):
    return [x//(b**i)%b for i in range(n)]


def solve(reps,rev):
    if rev:
        costs=[10]*512
        costs[0]=0
        for need in range(1,512):
            costs[need]=1+min(costs[need&~v] for v in reps if v&need)
        return costs[-1]
    path={0:[]}
    for v in range(512):
        if v not in path:
            continue
        for b in reps:
            if v|b not in path or len(path[v|b])>len(path[v])+1:
                path[v|b]=path[v]+[b]
    return path[511]


def run(packet,rev,bank=None):
    data = ''.join(' '.join(map(str,[len(row)]+list(row)))+'\n' for row in packet)
    begin = time.monotonic()
    cmd=[str(TMP/'groups'),'3','27',str(rev)]
    if bank is not None:
        cmd.append(str(bank))
    raw=subprocess.check_output(cmd,input=data,text=True,timeout=600)
    records,counts,levels={},Counter(),{}
    result={}
    best=None
    for line in raw.splitlines():
        code,*values=line.split()
        v=list(map(int,values))
        if code=='D':
            result['stages']=v
        if code=='L':
            levels[v[0]]=v[1]
        if code!='B':
            continue
        k=v[0]
        reps={mask:(digits(c,6,6),digits(s,3,9)) for mask,c,s in zip(v[1::3],v[2::3],v[3::3])}
        seq=solve(reps,False)
        assert len(seq)==solve(reps,True)
        sides=all(any(b&g==g for b in reps) for g in [341,170])
        numbers=all(any(b&g==g for b in reps) for g in [3,12,48,192,256])
        counts[old.pop(k),len(seq),sides,numbers]+=1
        records[k]=sorted(reps)
        if best is None or (len(seq),old.pop(k),k)<best:
            best=len(seq),old.pop(k),k
            choices=[next(v for v in seq if v>>p&1) for p in range(9)]
            reads=[]
            for p,b in enumerate(choices):
                tab,s=reps[b]
                reads.extend(witness([packet[p]],k,tab,[s[p]]))
            result.update(bank=k,rules={v:reps[v] for v in seq},choice=choices,positions=reads)
    assert best
    result.update(seconds=time.monotonic()-begin,levels=levels,
                  histogram=[[*k,v] for k,v in sorted(counts.items())])
    return result,records


if __name__=='__main__':
    packet=old.w539.eyes()
    plant,_,_,_,bank=old.plant(2)
    k=sum(1<<d for d in {min(j,82-j) for j in bank})
    reports=[]
    for rev in (0,1):
        ctrl,_=run(plant,rev,k)
        assert len(ctrl['rules'])==1
        result,records=run(packet,rev)
        print(rev,result['seconds'],result['stages'],result['levels'],result['histogram'],flush=True)
        if not rev:
            first=records
        else:
            assert first==records
        result['control_seconds']=ctrl['seconds']
        reports.append(result)
    (OUT/'groups.json').write_text(json.dumps(dict(results=reports,panels=records))+'\n')
