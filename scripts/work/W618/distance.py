from test import *

def audit(run,s,q):
    blocks=[]
    offset=-s
    for line in run:
        if offset>=len(q):break
        end=offset+len(line)
        if end>0:
            blocks.append([[c in V for c in stream([line],a)][max(0,-offset):len(q)-offset] for a in (0,2)])
        offset=end
    scores=[]
    for selected in itertools.product(*blocks):
        x=sum(selected,[])
        assert len(x)==len(q)
        pairs=[]
        for v in set(q):
            a,b=([i for i,h in enumerate(q) if h==v and x[i]==t] for t in (0,1))
            pairs.extend(zip(a,b))
        scores.append((len(pairs),pairs))
    return min(scores,key=lambda a:a[0])

def main():
    rows=[list(map(int,x.split())) for x in (B/'distance.out').read_text().splitlines()]
    assert len(rows)==900
    runs=books();_,qs=base.eyes()
    out=[]
    for l in range(2):
        for p,q in enumerate(qs):
            group=[x for x in rows if x[0]==l and x[2]==p]
            best=min(x[3] for x in group)
            wins=[x for x in group if x[3]==best]
            ties=sum(x[4] for x in wins)
            r,s=wins[0][1],wins[0][5]
            k,pairs=audit(runs[50*l+r-1],s,q)
            assert k==best
            out.append(dict(lang=['EN','FI'][l],panel=base.names[p],exceptions=k,ties=ties,runo=r,start=s,pairs=pairs))
            print(l,p,k,ties,r,s)
    (O/'distance.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
