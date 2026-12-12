"""Generate identity-only, position-only and joint counterfactuals."""
from transfer import *

def variant(p,codes,r,kind):
    if kind=='T':
        rows,count=matched.twin(p,codes,r)
    else:
        count=0
        rows=[]
        for row,mask in zip(p,s.MASK):
            v=row.copy()
            for l,h in mask:
                where=[j for j in range(l,h) if row[j] in codes]
                signs=[row[j] for j in where]
                if not where:continue
                for attempt in range(1,100001):
                    if kind=='I':
                        r.shuffle(signs)
                        for j,x in zip(where,signs):v[j]=x
                    else:
                        seen=set(r.sample(range(l,h),len(where)))
                        a=iter(signs)
                        b=iter(x for x in row[l:h] if x not in codes)
                        v[l:h]=[next(a) if j in seen else next(b) for j in range(l,h)]
                    u=v[max(0,l-1):h+1]
                    if all(x!=y for x,y in zip(u,u[1:])):break
                else:raise RuntimeError('twin cap')
                count=max(count,attempt)
            rows.append(v)
    for (j,a),(_,b) in zip(segments(p),segments(rows)):
        assert Counter(a)==Counter(b)
        assert [x for x in a if x not in codes]==[x for x in b if x not in codes]
        if kind=='I':assert [x in codes for x in a]==[x in codes for x in b]
        if kind=='J':assert [x for x in a if x in codes]==[x for x in b if x in codes]
    for v,z,idx in zip(rows,p,s.FREE):
        assert all(x!=y for x,y in zip(v,v[1:]))
        outside=set(range(len(v)))-set(idx)
        assert all(v[i]==z[i] for i in outside)
    return rows,count

def iid(key,r,seqs,orig):
    pool={c:key['order'][7+i::len(key['letters'])] for i,c in enumerate(key['letters'])}
    result=[]
    for seq,p in zip(seqs,orig):
        packet=[]
        for text,row in zip(seq,p):
            v=[66]
            for c,x in zip(text,row):
                v.append(x if c.isdigit() else r.choice([i for i in pool[c] if i!=v[-1]]))
            assert all(x!=y for x,y in zip(v,v[1:]))
            packet.append(v[1:])
        result.append(packet)
    return result

def direct(lang):
    t=time.perf_counter()
    first,last=halves(lang)
    tag=lang+'direct'
    worst=0
    eq=[Counter(),Counter()]
    with (TMP/(lang+'Direct.bin')).open('wb') as f:
        f.write(bytes([int(c in ('AEIOU' if lang=='EN' else 'AEIOUYÄÖ')) for c in first.letters]+[0]*(28-len(first.letters))))
        for i in range(7168):
            b=first if i<5120 else last
            r=rng(tag,i)
            _,seq=b.draw(r)
            key,packets=s.encode(b,r,seq)
            types=[28]*83
            for j,x in enumerate(key['order'][7:]):types[x]=b.letters.index(key['letters'][j%len(b.letters)])
            for j,mode in enumerate([''] if i<5120 else ['','iid']):
                q=packets if not mode else iid(key,rng(tag+mode,i),seq,packets)
                out=q[:2]
                for kind in ('T' if i<5120 else 'TIJ'):
                    v,a=variant(q[0],set(key['reserved']),rng(tag+kind+mode,i),kind)
                    worst=max(worst,a)
                    if i>=5120:eq[j][kind]+=int(v==q[0])
                    out.append(v)
                if i>=5120:out.append(q[2])
                for packet in out:f.write(bytes(types+sum(packet,[])))
    return dict(equal=eq,worst=worst,seconds=time.perf_counter()-t)

if __name__=='__main__':
    lang=sys.argv[1]
    result=direct(lang)
    print(result)
    (OUT/('directData'+lang+'.json')).write_text(json.dumps(result)+'\n')
