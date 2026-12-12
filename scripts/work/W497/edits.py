"""Binary-mask relaxation and explicit sharp examples, no text prior."""
import random
from running import ROOT, LENGTHS, clock, ranks, census, emit
from model import read, write, packet_shape, hamming
import replay497 as audit

def cost(d,x):
    return int((x+d)%82 >= 29)-int(x%82 >= 29)

BASE, AFTER, ANY = [[min(cost(d,x) for x in pool) for d in range(82)]
                    for pool in (range(29),range(-1,30),range(82))]


def bound(s,cap):
    # A and B store min gap with previous position intact or edited, by edit count.
    a = [0]+[9999]*cap
    for n in LENGTHS:
        b = [9999]*(cap+1)
        for t in s[:n-1]:
            q,r,p = BASE[t],AFTER[t],ANY[t]
            a,b = ([min(x+q,y+r) for x,y in zip(a,b)],
                   [9999]+[min(x,y)+p for x,y in zip(a,b)][:cap])
        a = list(map(min,a,b))
    return a


def lower(s):
    # Ignore overlaps. One changed glyph gets credit for both affected ranks.
    margin = 0
    gains = []
    for n in LENGTHS:
        for i,d in enumerate(s[:n-1]):
            margin += BASE[d]
            gain = BASE[d]-ANY[d]
            if i+2<n:
                t = s[i+1]
                gain += BASE[t]-AFTER[t]
            gains.append(gain)
    total = 0
    for i,g in enumerate(sorted(gains,reverse=True),1):
        total += g
        if total >= margin:
            return margin,i


def certificate():
    # Check relaxed local tables against literal predecessor and successor changes.
    changes = {audit.CHART[a].index(c)-audit.CHART[b].index(c)
               for a in range(83) for b in range(83) for c in range(83)
               if c!=a and c!=b and a!=b}
    assert changes == {-1,0,1}
    for d in range(82):
        rivals = {(x-d)%82 for x in range(29)}
        assert BASE[d] == int(not rivals.intersection(range(29)))
        assert ANY[d] == -int(d!=0)
        assert AFTER[d] == (-1 if rivals.intersection([81,29]) else min(BASE[d],0))
    data = read(ROOT/'results/work/W497/margin.json')[1]
    result = []
    # 32 is a candidate upper bound, validated by construction below.
    for j in range(1,6724):
        k = divmod(j,82)
        s = audit.shift(k)
        m = sum(sum(BASE[t] for t in s[:n-1]) for n in LENGTHS)
        if m>4*32:
            continue
        assert lower(s)[0]==m
        a = bound(clock(*k),32)
        assert a[31]>0 and lower(s)[1]>=32
        result.append(dict(delta=k,margin=m,relax31=a[31],relax32=a[32],independent=lower(s)[1]))
    assert min(r['relax32'] for r in result)==0 and data['margin']==96
    return result


def emit_one(prev,term,x):
    return audit.CHART[prev][(term+x)%82]


def build(key,diff,rng):
    s = clock(*key[:2])
    old,new = [],[]
    changes = 0
    for n in LENGTHS:
        a,b = [66],[66]
        while len(a)<n:
            i = len(a)-1
            d = diff[i]
            p = a[-1]
            assert p==b[-1]
            options = []
            if BASE[d] and changes<32 and i+2<n:
                e = diff[i+1]
                x = 0 if e<=29 else 28
                for l in range(29):
                    w = emit_one(p,s[i],l)
                    c = emit_one(w,s[i+1],x)
                    for r in range(29):
                        z = emit_one(p,s[i],r-d)
                        if c!=z and cost(e,audit.CHART[z].index(c)-s[i+1])==-1:
                            options.append((w,z,c))
            if options:
                w,z,c = rng.choice(options)
                a += [w,c]
                b += [z,c]
                changes += 1
            else:
                x = rng.choice([l for l in range(29) if cost(d,l)==BASE[d]])
                w = emit_one(p,s[i],x)
                a.append(w)
                b.append(w)
        old.append(a)
        new.append(b)
    return old,new,changes


def check(old,new,key,rival):
    packet_shape(old)
    packet_shape(new)
    assert max(sum(audit.invert(old,key),[]))<29
    assert audit.forward(audit.invert(old,key),key)==old
    for k in (key,rival):
        assert emit(audit.invert(new,k),k)==new
    costs = census(ranks(new))
    assert costs==audit.other_counts(new)
    minima = [divmod(i,82) for i,x in enumerate(costs) if x==min(costs)]
    assert tuple(key[:2]) in minima and tuple(rival[:2]) in minima
    return dict(old=old,new=new,key=key,rival=rival,minimum=min(costs),pairs=minima,
                wire_edits=hamming(old,new),rank_edits=hamming(ranks(old),ranks(new)))


def witness():
    rng = random.Random(497)
    diff = clock(26,66)
    for trial in range(1,6725):
        u,v = divmod(trial-1,82)
        key = [u,v,0]
        rival = [(u-26)%82,(v-66)%82,0]
        a,b,n = build(key,diff,rng)
        if n==32 and all(len(set(sum(w,[])))==83 for w in [a,b]):
            return dict(trial=trial,**check(a,b,key,rival))
    raise RuntimeError('No witness')


def direct():
    w = read(ROOT/'results/work/W497/margin.json')[1]['witness']
    key,rival = w['key'],w['rival']
    old = emit(w['plain'],key)
    text = audit.invert(old,key)
    count = 0
    for a,b in zip(text,audit.invert(old,rival)):
        for i,x in enumerate(b):
            if x>=29 and count<48:
                a[i] = (a[i]-x)%82
                count += 1
    return check(old,emit(text,key),key,rival)


if __name__=='__main__':
    data = dict(bounds=certificate(),wire=witness(),rank=direct())
    print(len(data['bounds']),[r for r in data['bounds'] if r['relax32']<=0])
    for name in ['wire','rank']:
        print(name,{k:v for k,v in data[name].items() if k not in ('old','new')})
    write(ROOT/'results/work/W497/edits.json',data)
