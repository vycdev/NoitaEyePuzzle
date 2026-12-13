from profiles import *
d=read_json(BULK/'shapes.json')
b=csv_bodies()
t=time.monotonic()
rng=random.Random(595423)
heavy={x:{i for i,w in enumerate(b) if w.count(x)>2} for x in range(83)}
forced=[x for x in range(83) if any(w.count(x)>4 for w in b)]
other=sorted(set(range(83))-set(forced))
for p,w,f,u in d['records']:
    if p[0]<len(forced) or u:continue
    sizes=lengths(p)[len(forced):]
    for trial in range(1000):
        rng.shuffle(other)
        bins=[[] for _ in sizes]
        blocks=[set() for _ in sizes]
        for x in sorted(other,key=lambda a:-len(heavy[a])):
            opts=[j for j,k in enumerate(sizes) if len(bins[j])<k and (k<=2 or not heavy[x]&blocks[j])]
            if not opts:break
            j=min(opts,key=lambda i:(len(bins[i])/sizes[i],rng.random()))
            bins[j].append(x)
            blocks[j]|=heavy[x]
        else:
            cover=[[x] for x in forced]+bins
            certify(cover,b,universal,True)
            u=cover
            break
    print(p,trial,bool(u))
    if u:
        d['records'][profiles().index(tuple(p))][3]=u
        d['totals']['universal']+=1
d['universal_seconds']=time.monotonic()-t
save('complete_shapes',d)
