"""Synthetic Eye-fact screen. Reads committed summary prose, never Eye arrays."""
from c1k1_eye_common933 import *
from c1k1_eye_models933 import encode,draw_key
from c1k1_eye_source933 import natural,Book,BOOKS

def pattern(a):
    seen={}
    return tuple(seen.setdefault(x,len(seen)) for x in a)

def summary(a):
    a=sorted(a)
    def q(p):
        z=(len(a)-1)*p;i=int(z)
        return a[i]+(a[min(i+1,len(a)-1)]-a[i])*(z-i)
    return dict(min=a[0],q025=q(.025),median=q(.5),q975=q(.975),max=a[-1])

def flat(packet):
    def ioc(a):
        c=collections.Counter(a);n=len(a)
        return 83*sum(v*(v-1) for v in c.values())/(n*(n-1))
    a=flatten(packet);c=collections.Counter(a);n=len(a)
    return dict(labels=len(c),entropy=-sum(v/n*math.log2(v/n) for v in c.values()),
        pooled_normalized_ioc=ioc(a),body_normalized_ioc=[ioc(b) for b in packet],
        max_frequency=max(c.values())/n)

def screen_packet(i):
    source=natural(98,933010100+i)
    pt=source['plaintext'];rng=random.Random(933011100+i)
    bk=BOOKS[98];witnesses=[];seams=[]
    # Two post-opening repeated blocks; all 3+15=18 pairs have nonzero offsets.
    for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
        text,w=bk.choose(34,False,rng,())
        passage=[ABC.index(c) for c in text]
        for b,s in zip(group,starts):
            pt[b][s:s+34]=passage
            seams.append(dict(body=b,target_start=s,**w))
        for ix,b in enumerate(group):
            for jx in range(ix+1,len(group)):
                witnesses.append((b,starts[ix],group[jx],starts[jx],34))
    validate_framing(pt)
    return pt,witnesses,dict(base=source['windows'],overwritten_repeat_windows=seams)

def analyze(model,encoder,drawer):
    rows=[];allmetrics=collections.defaultdict(list);doubles=0;adjacent=0
    length_hits=collections.Counter();strong_hits=collections.Counter()
    for i in range(16):
        pt,witnesses,provenance=screen_packet(i)
        key=drawer(model,random.Random(933012100+100*(['C1','K1','M1','A3','C3'].index(model))+i))
        ct=encoder(model,key,pt);validate_framing(ct)
        d=sum(a==b for body in ct for a,b in zip(body,body[1:]));doubles+=d;adjacent+=1018
        metrics=flat(ct)
        for k in ['labels','entropy','pooled_normalized_ioc','max_frequency']:allmetrics[k].append(metrics[k])
        allmetrics['body_normalized_ioc'].extend(metrics['body_normalized_ioc'])
        counts=collections.Counter();strengths=collections.Counter();details=[]
        for b,s,c,t,n in witnesses:
            matches=[]
            for length in range(25,35):
                hits=[]
                for offset in range(35-length):
                    x=ct[b][s+offset:s+offset+length];y=ct[c][t+offset:t+offset+length]
                    if pattern(x)==pattern(y):
                        strength=length-len(set(x));literal=sum(u==v for u,v in zip(x,y))/length
                        hits.append(dict(within_passage_start=offset,strength=strength,literal_fraction=literal,
                            strong=strength>=3 and literal<=.25))
                if hits:counts[length]+=1;length_hits[length]+=1
                if any(h['strong'] for h in hits):strengths[length]+=1;strong_hits[length]+=1
                matches.extend(dict(length=length,**h) for h in hits)
            details.append(dict(body_pair=[b,c],starts=[s,t],nonzero_offset=t-s,
                equality_isomorph=bool(matches),strong_isomorph=any(h['strong'] for h in matches),matches=matches))
        differences=sorted({(b-a)%83 for body in ct for a,b in zip(body,body[1:])})
        if model=='C1':assert set(differences)<=set((key[-2]*d)%83 for d in range(1,28))
        rows.append(dict(index=i,key=key,plaintext_sha256=digest(pt),ciphertext_sha256=digest(ct),
            metrics=metrics,doubles=d,strong_pairs=sum(d['strong_isomorph'] for d in details),
            equality_pairs=sum(d['equality_isomorph'] for d in details),passages=details,
            consecutive_difference_support=len(differences),source_provenance=provenance))
    return dict(model=model,random_keys=16,characters=16432,adjacent_pairs=adjacent,
        adjacent_doubles=doubles,adjacent_double_rate=doubles/adjacent,
        adjacent_double_impossible=True,proof='C1 increments are1..27 mod83; W models skip the previous internal label; affine naming is bijective.',
        repeated_passage_pair_trials=288,equality_pair_hits=sum(r['equality_pairs'] for r in rows),
        strong_pair_hits=sum(r['strong_pairs'] for r in rows),
        pairs_with_some_window_by_length=dict(length_hits),strong_pairs_by_length=dict(strong_hits),
        flatness={k:summary(v) for k,v in allmetrics.items()},rows=rows)

