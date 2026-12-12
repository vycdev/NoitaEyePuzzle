"""Condition on singleton supply and independently reconstruct vacuous hits."""
from power import *


def minimum(row):
    counts=[0]*128
    d=0
    m=3
    for i,x in enumerate(row):
        if i>=30:
            y=row[i-30]
            counts[y]-=1
            d-=counts[y]==0
        d+=counts[x]==0
        counts[x]+=1
        if i>=29:
            m=min(m,30-d)
            if not m:
                return 0
    return m


def conditional(rows,mins,k):
    r=rng("min",k)
    out=[]
    attempts=[]
    for row,n in zip(rows,mins):
        for trial in range(1,100001):
            a=list(row[24:])
            r.shuffle(a)
            x=row[:24]+tuple(a)
            if any(u==v for u,v in zip(x[23:],x[24:])) or minimum(x)!=n:
                continue
            assert Counter(row)==Counter(x)
            assert min(3,min(30-len(set(x[s:s+30])) for s in range(len(x)-29)))==n
            out.append(x)
            attempts.append(trial)
            break
        else:
            raise RuntimeError("no draw")
    return tuple(out),attempts


def runs(row):
    # Longest distinct suffix ending immediately before each boundary.
    left=0
    seen={}
    out={}
    for end,x in enumerate(row,1):
        left=max(left,seen.get(x,0))
        seen[x]=end
        if end-left>=30:
            out[end]=end-left
    return out


def reconstruct(packet):
    candidates=list(map(runs,packet))
    total=0
    hits=[]
    for (i,j),cut in cuts(packet).items():
        a,b=packet[i],packet[j]
        left=[k for k in candidates[i] if k>=cut+30]
        right=[k for k in candidates[j] if k>=cut+30]
        total+=len(left)*len(right)
        for e,f in product(left,right):
            n=min(candidates[i][e],candidates[j][f],e-cut,f-cut)
            s,t=e-n,f-n
            # A fresh glyph has role -1; an old one has its unique index.
            def role(seq,start,pos):
                try:
                    return seq.index(seq[pos],start,start+n)-start
                except ValueError:
                    return -1
            if s>cut and t>cut and role(a,s,s-1)==role(b,t,t-1):
                continue
            if e<len(a) and f<len(b) and role(a,s,e)==role(b,t,f):
                continue
            hits.append((i,s,j,t,n))
    return total,sorted(hits)


def main():
    start=time.monotonic()
    rows=load_corpus()
    rep=Replay()
    mins=list(map(minimum,rows))
    print(mins,flush=True)
    observed=score(rep.check(rows)[1])
    power=json.loads((OUT/"power.json").read_text())["data"]
    result=dict(minima=mins)
    for arm in ["min","N",*power]:
        table=[]
        attempts=[]
        for k in range(999 if arm in ("N","min") else 256):
            if arm=="min":
                packet,tries=conditional(rows,mins,k)
                attempts.append(tries)
            elif arm=="N":
                packet=draw(rows,arm,k)
            else:
                packet=plant(rows,arm,k)[0]
            hits=rep.check(packet)[1]
            seeds,zero=reconstruct(packet)
            assert zero==[h for h in hits if screens(packet,h)[0]==0]
            total,deleted=score(hits)
            if arm in power:
                assert power[arm][k][3:5]==[total,deleted]
            table.append([total,deleted,seeds,len(zero),total-len(zero)])
        result[arm]=dict(means=list(map(statistics.mean,zip(*table))),
                         ge5=sum(a>=5 for a,*_ in table),
                         ge5_nonzero=sum(row[-1]>=5 for row in table),
                         any_seeds=sum(row[2]>0 for row in table))
        if arm=="min":
            result["tests"]=tails(observed,table)
            result["attempts"]=[[sum(a),max(a)] for a in zip(*attempts)]
            print(result["tests"],result["attempts"])
        print(arm,result[arm],flush=True)
    rep.close()
    result["seconds"]=time.monotonic()-start
    (OUT/"vacuous.json").write_text(json.dumps(result)+"\n")
    print(result["seconds"])


if __name__=="__main__":
    main()
