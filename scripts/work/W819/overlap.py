"""Minimum number of positions used again by a different compatible diagonal."""
from joint import *
from operator import itemgetter
Y=ct.CDLL(str(TMP/'join.dylib'))
Y.consistent.argtypes=[ct.c_char_p,ct.c_char_p,ct.c_int,ct.c_char_p,ct.c_int]

def consistent(body,first,opts):
    return bool(Y.consistent(body,SIZES,first,b''.join(map(bytes,opts)),len(opts)))

def occ(v):
    p,a,q,b,_=v
    return {p:a,q:b}

def common(values):
    same=set.intersection(*(set(v) for v in values))
    return sum(max(0,44+min(v[p] for v in values)-max(v[p] for v in values)) for p in same)

def mask(v):
    return sum(((1<<44)-1)<<(p*160+a) for p,a in occ(v).items())

def weight(values):
    cells={(p,a+t) for v in values for p,a in occ(v).items() for t in range(44)}
    return 88*len(values)-len(cells)

def test(data,body,first,opts,where,ref,timeout):
    n=len(opts)
    dirs=[diag(v) for v in opts]
    panels=len({x[:2] for x in dirs})
    data['panel_pairs'][panels]+=1
    valid_node=[consistent(body,first,[x]) for x in opts]
    assert sum(valid_node)==ref['single']
    bits=[mask(v) for v in opts]
    loc=[occ(v) for v in opts]
    adj=[set() for _ in opts]
    joint=[set() for _ in opts]
    costs={}
    def minimum(name,k,items):
        if k<data[name][0]:
            assert weight(items)==k
            data[name]=[k,where,items]
    for i,j in combinations(range(n),2):
        if dirs[i]==dirs[j]:continue
        adj[i].add(j)
        k=common([loc[i],loc[j]])
        assert k==176-bin(bits[i]|bits[j]).count('1')
        costs[i,j]=k
        items=[opts[i],opts[j]]
        minimum('pairs',k,items)
        if valid_node[i] and valid_node[j] and consistent(body,first,items):
            joint[i].add(j)
            minimum('joint_pairs',k,items)
    assert sum(map(len,joint))==ref['pairs']
    data['pair_trials']+=len(costs)
    # Triple reuse = sum of pair overlaps minus the common intersection.
    # Since a triple intersection cannot exceed any pair overlap, the
    # largest two pair overlaps already lower-bound the cost.
    exists=False
    for i,neighbors in enumerate(adj):
        if time.perf_counter()>timeout:raise TimeoutError()
        for j in sorted(neighbors):
            jk=joint[i]&joint[j] if j in joint[i] else set()
            for k in sorted(neighbors&adj[j]):
                data['triple_trials']+=1
                eligible=k in jk and (not exists or data['joint_triples'][0]>0)
                a,b,c=costs[i,j],costs[i,k],costs[j,k]
                bound=a+b+c-min(a,b,c)
                if bound>=data['triples'][0] and (not eligible or (exists and bound>=data['joint_triples'][0])):
                    continue
                count=a+b+c-common([loc[i],loc[j],loc[k]])
                assert count==264-bin(bits[i]|bits[j]|bits[k]).count('1') and count>=bound
                items=[opts[i],opts[j],opts[k]]
                minimum('triples',count,items)
                if eligible and (not exists or count<data['joint_triples'][0]) and consistent(body,first,items):
                    exists=True
                    minimum('joint_triples',count,items)
    assert exists==bool(ref['triple_example'])
    data['triple_settings']+=exists

def stats0():
    return dict(pairs=[999],joint_pairs=[999],triples=[999],joint_triples=[999],
                panel_pairs=Counter(),pair_trials=0,triple_trials=0,triple_settings=0)

def replay_control():
    total=0
    for lang,law in C.CELLS:
        for i in range(24):
            r,tx,key,size=from_key(lang,law,i,'W819-joint')
            p,*rest=r.sample(range(9),4)
            a=r.randrange(50,L[p]-42)
            opts=[]
            for q in rest:
                b=r.randrange(50,L[q]-42)
                while a==b:b=r.randrange(50,L[q]-42)
                seq=tx[p][a-1:a+43]
                z=r.randrange(11,35)
                seq[z-1]=(seq[z-1]+r.randrange(1,size))%size
                tx[q][b-1:b+43]=seq
                opts.append([p,a,q,b,z] if p<q else [q,b,p,a,z])
            body=b''.join(C.encode(law,key,tx,True))
            assert consistent(body,1,opts) and weight(opts)==88
            total+=1
    return total

if __name__=='__main__':
    t=time.perf_counter()
    meta=dict(controls=replay_control(),full=stats0(),late=stats0())
    wire=b''.join(map(bytes,I.E))
    seen=json.loads((OUT/'compiled.json').read_text())['settings']
    sources=json.loads((OUT/'candidates.json').read_text())['data']
    assert len(seen)==len(sources)==256
    for index,((mode,delay,opts),(m,d,a,b)) in enumerate(zip(sources,seen)):
        assert (mode,delay)==(m,d)
        body=b''.join(bodies(decode(wire,mode,delay)))
        narrow=[v for v in opts if min(v[1],v[3])>=50 and (not v[4] or 11<=v[4]<=34)]
        for tag,o,ref in [('full',opts,a),('late',narrow,b)]:
            test(meta[tag],body,mode[1],o,[mode,delay],ref,t+360)
        if index%64==0:print(index,time.perf_counter()-t,flush=True)
    for tag in ('full','late'):
        for name in ('pairs','triples','joint_pairs','joint_triples'):
            record=meta[tag][name]
            if record==[999]:
                meta[tag][name]=None
                continue
            cost,(mode,delay),items=record
            rows=bodies(decode(wire,mode,delay))
            assert cost==weight(items)
            if name.startswith('joint'):
                assert valid(prepare(rows,mode[1]),items)
    meta['seconds']=time.perf_counter()-t
    save('overlap.json',meta)
    print(meta)
