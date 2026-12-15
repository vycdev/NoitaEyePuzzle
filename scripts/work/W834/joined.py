"""Small obstruction when the same correction must work in many banks."""
from collections import defaultdict
from itertools import combinations
from time import monotonic
from graph import diff, values
from model834 import prepare, Packet, cell, P, save
from periods import clock_lists


def proof(jobs,n):
    choices = defaultdict(list)
    for cid,d in jobs.items():
        a,b = d.graph(n)
        if not all(b.values()):
            return dict(status='edge',cid=cid)
        for key,row in clock_lists(a).items():
            for i,j in combinations(sorted(row),2):
                allowed = diff(row[j],row[i],30)
                direct = {delta for delta in range(30)
                          if any((u+delta)%30 in b[key,j] for u in b[key,i])}
                assert direct==set(values(allowed))
                if len(direct)<30:
                    choices[i,j].append((cid,key,allowed))
    for (i,j),arr in sorted(choices.items()):
        arr.sort(key=lambda t:bin(t[2]).count('1'))
        allowed=(1<<30)-1
        used=[]
        for cid,key,mask in arr:
            if allowed&mask!=allowed:
                allowed&=mask
                used.append([cid,key,list(values(mask))])
        if allowed:
            continue
        # Directly enumerate the correction on j when i is zero, from printed output lists.
        for delta in range(30):
            for cid,key,digits in used:
                d=jobs[cid]
                found=False
                for h in range(30):
                    if all(d.wires[p][d.c.frame+t] in d.lists[key[0]][(h+d.K[t]+
                              (delta if (t%n if n else t)==j else 0))%30]
                           for p,t,other,_ in d.raw if key==other and (t%n if n else t) in (i,j)):
                        found=True
                        break
                assert found==(delta in digits)
                if not found:
                    break
            else:
                raise AssertionError(delta)
        return dict(status='no',i=i,j=j,proof=used)
    return dict(status='open')


if __name__=='__main__':
    wall=monotonic()
    w,_=prepare(True)
    jobs={cid:Packet(cell(cid),w) for cid in P.IDS}
    results={str(n or 'clock'):proof(jobs,n) for n in list(range(2,13))+[None]}
    print(results)
    save('joined',dict(wall=monotonic()-wall,results=results))
