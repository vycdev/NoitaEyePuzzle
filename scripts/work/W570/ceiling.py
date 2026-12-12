"""Exact false ties on legal supplied-title bilingual plants. No Eye input."""
import json, time, itertools
from fractions import Fraction
import trial570 as t
import replay, power, bounds, count

def events(packet,k,tag):
    letters=sorted(set(k))
    m=len(k)
    patterns=[]
    chars=bounds.sets[tag]
    valid=bounds.allowed(chars)
    forward=[{(a+t.A.index(c))%83 for a in valid} for c in letters]
    for b in t.routes:
        masks=[(1<<len(letters))-1]*m
        phases=[set() for _ in k]
        for x in packet:
            for i,j in enumerate(t.inverse(len(x),b)):
                masks[i%m]&=sum(1<<l for l,c in enumerate(letters) if t.A[(x[j]-ord(c)+65)%83] in chars)
            for c,i in zip(x,t.route(len(x),b)):
                phases[i%m].add(c)
        assert masks==[sum(1<<l for l,reach in enumerate(forward) if col<=reach) for col in phases]
        if all(masks):
            patterns.append(masks)
    return patterns

def hit(w,letters,patterns):
    return any(all(a>>letters.index(c)&1 for a,c in zip(p,w)) for p in patterns)

def analyze(packet,tag,menus):
    decisions=[False]*len(menus)
    miss=Fraction(1)
    exact=[]
    for j,k in enumerate(t.keys):
        letters=sorted(set(k))
        patterns=events(packet,k,tag)
        n=count.live_dp(k,patterns)[0]
        if len(k)==6:
            assert n==sum(hit(w,letters,patterns) for w in itertools.permutations(k))
        total=count.number([k.count(c) for c in letters])
        original=int(hit(k,letters,patterns))
        exact.append([n,total,original,n-original])
        miss*=Fraction(total-n,total)
        for i,menu in enumerate(menus):
            decisions[i]|=hit(menu[j],letters,patterns)
    return dict(counts=exact,p=float(1-miss),draws=[i for i,y in enumerate(decisions) if y])

def main():
    before=time.monotonic()
    menus=[replay.draw([],'Title',i)[1] for i in range(199)]
    report=[]
    for lang,v in power.texts():
        for key,b in itertools.product(t.keys,t.routes):
            starts,xs=power.make(v,key,b)
            row=dict(lang=lang,key=key,kind=b)
            for tag in ['L','U']:
                for name,packet in [('one',[max(xs,key=len)]),('all',xs)]:
                    result=analyze(packet,tag,menus)
                    assert result['counts'][t.keys.index(key)][2]
                    row[tag+name]=result
            report.append(row)
    result=dict(rows=report,seconds=time.monotonic()-before)
    for attr in ['Lone','Lall','Uone','Uall']:
        a=[d[attr]['p'] for d in report]
        print(attr,min(a),max(a),sum(p>.05 for p in a))
    print(result['seconds'])
    (t.out/'ceiling.json').write_text(json.dumps(result)+'\n')

def verify():
    a=json.loads((t.out/'plants.json').read_text())['rows']
    b=json.loads((t.out/'ceiling.json').read_text())['rows']
    assert len(a)==len(b)==32
    for d,e in zip(a,b):
        assert all(d[key]==e[key] for key in ('key','kind','lang'))
        assert d['Title']==e['Lone']['draws']
        print(d['lang'],d['key'],d['kind'],len(d['N1']),len(d['Title']),d['pass'],
              *(round(e[z]['p'],6) for z in ('Lone','Lall','Uone','Uall')))

if __name__=='__main__':
    main()
    verify()
