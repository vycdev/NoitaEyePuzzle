"""Full packets with legal spacers and changed orders."""
import json
from collections import Counter
import time
from screen import OUT, ORDERS, FACT, IDEA, DIR, IDS, NAMES, read, rng, score, shuffle

ALPHABET=[n for n in range(83) if n not in IDS]
VALUE=dict(zip(DIR,IDS))


def check(p):
    assert set().union(*p.values())==set(range(83))
    for x in p.values():
        assert x[0]==66 and all(a!=b for a,b in zip(x,x[1:]))


def plant(lengths,o,i):
    r=rng('positive'+o,i)
    p={}
    for k,n in lengths.items():
        slots=sorted(r.sample(range(24,n),8))
        x=[66]
        for j in range(1,n):
            if j in slots:
                x.append(VALUE[o[slots.index(j)%4]])
            else:
                x.append(r.choice([v for v in ALPHABET if v!=x[-1]]))
        p[k]=x
    check(p)
    return p


def local(lengths):
    for h,o in enumerate(ORDERS):
        p={}
        for k,n in lengths.items():
            seq=[66]+[v for v in range(83) if v!=66]
            head=seq[:22]+[seq[VALUE[d]] for d in o]+seq[22:]
            p[k]=(head+[40,41]*n)[:n]
        check(p)
        assert score(p)['local0/return'][2]==9
        d={}
        score(p,d)
        assert d['local0/return']['counts'][h]==9
        p['E1'][22],p['E1'][23]=p['E1'][23],p['E1'][22]
        check(p)
        d={}
        score(p,d)
        assert d['local0/return']['counts'][h]==8
    return 24


def assess(p,o):
    ss=score(p)
    return [int(ss['literal'+str(c)+'/'+end][int(o==IDEA)]==9)
            for c in (0,24) for end in ('intro','return','stream')]


def main():
    start=time.monotonic()
    lengths={k:len(x) for k,x in read().items()}
    report=dict(local=local(lengths))
    for o in (FACT,IDEA):
        rows={k:[0]*6 for k in ('positive','both','second','negative')}
        hist=[Counter() for _ in range(3)]
        for i in range(24):
            p=plant(lengths,o,i)
            packets={'positive':p,'negative':shuffle(p,rng('negative'+o,i))}
            name=NAMES[i%9]
            for arm,rounds in [('both',[0,4]),('second',[4])]:
                q={k:x.copy() for k,x in p.items()}
                x=q[name]
                idx=[a for a,v in enumerate(x) if v in IDS]
                for b in rounds:
                    u,v=idx[b],idx[b+1]
                    x[u],x[v]=x[v],x[u]
                check(q)
                packets[arm]=q
            for key,packet in packets.items():
                rows[key]=[x+y for x,y in zip(rows[key],assess(packet,o))]
            # With exactly two copies per rank and none in prefix, the two
            # frames coincide. Count fixed-order successes directly.
            for j in range(999):
                q=shuffle(p,rng(f'cal{o}-{i}',j))
                words=[''.join(IDS[v] for v in x if v in IDS) for x in q.values()]
                intro=sum(''.join(dict.fromkeys(w))==o for w in words)
                ret=sum(''.join(sorted(DIR,key=w.rindex))==o for w in words)
                stream=words.count(o*2)
                for c,z in zip(hist,(intro,ret,stream)):
                    c[z]+=1
                if j==0:
                    assert [intro,ret,stream]==[score(q)['literal0/'+end][int(o==IDEA)] for end in ('intro','return','stream')]
        assert min(rows['positive'])>=18 and max(rows['negative']+rows['both'])<=2
        assert rows['second']==[24,0,0]*2
        report[o]=dict(logical=rows,hist=hist)
        print(o,rows,hist,flush=True)
    (OUT/'plants.json').write_text(json.dumps(report,indent=2)+'\n')
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
