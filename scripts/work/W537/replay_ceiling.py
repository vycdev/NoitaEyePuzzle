"""Re-enumerate the tested C prefix. Use backward card reads for the entire frame."""
from fractions import Fraction
from itertools import combinations,permutations,chain
from math import factorial,comb
from time import process_time
from unittest.mock import patch
from screen import G,R,read,write,utc,packets
from audit import shape_legal,apply_key
from ceiling import NS


def generate(plain,w,label,attempt):
    for k in range(1,attempt+1):
        key,raw,_=packets.draw_cipher(plain,NS,label+'/'+str(k),w,align_glyph=False)
        valid=len(set(chain.from_iterable(raw)))==83
        assert valid==(k==attempt)
    x=raw[0][0]
    def swap(g):
        return 66 if g==x else x if g==66 else g
    key['physical']=list(map(swap,key['physical']))
    return key,[list(map(swap,t)) for t in raw]


def paths(plain,key,h):
    used=set()
    for line in plain:
        for i,t in enumerate(line[:h]):
            pos=key['sites'][t]
            for j in range(i-1,-1,-1):
                if line[j]==26:
                    used.add(pos)
                    pos=key['row'][pos]
                pos=(pos+1)%83
    return set(range(83))-used


def independent_count(free,key):
    # Compute the rencontres numbers by a polynomial: coefficient k in
    # sum_j binom(d,j) (x-1)^j (n-j)!, after assigning the forbidden output.
    row,sites=key['row'],key['sites']
    src=set(map(row.__getitem__,free))
    ban=(sites[-1]-1)%83
    nfix=sum(row[i]==i for i in free)
    if ban in src:
        pairs=[(free-{i},src-{ban},nfix-int(i==ban)) for i in free if i not in sites]
    else:
        pairs=[(free,src,nfix)]
    total=0
    for dest,source,k in pairs:
        d=len(dest&source)
        if k>=0:
            total+=sum(comb(d,j)*factorial(len(dest)-j)*comb(j,k)*(-1)**(j-k) for j in range(k,d+1))
    return total


def candidates(free,key):
    row=key['row']
    source=set(map(row.__getitem__,free))
    n=sum(row[i]==i for i in free)
    for kept in combinations(sorted(free&source),n):
        slots=sorted(free-set(kept))
        # Lexicographic permutations with illegal placements pruned on the fly.
        values=sorted(source-set(kept))
        alt=row[:]
        for x in kept:
            alt[x]=x
        if not slots:
            yield alt
            continue
        masks=[sum(1<<j for j,v in enumerate(values) if v!=d and
                    (d not in key['sites'] or v!=(key['sites'][-1]-1)%83)) for d in slots]
        stack=[(0,(1<<len(slots))-1)]
        while stack:
            depth,remaining=stack.pop()
            if depth<0:
                pos,j=divmod(-depth-1,83)
                alt[slots[pos]]=values[j]
                depth=pos+1
            if depth==len(slots):
                yield alt[:]
                continue
            legal=masks[depth]&remaining
            while legal:
                j=legal.bit_length()-1
                stack.append((-1-depth*83-j,remaining^(1<<j)))
                legal^=1<<j


def verify_class(plain,key,wire,h,stored):
    free=paths(plain,key,h)
    assert len(free)==stored[0]
    total=independent_count(free,key)
    assert total==stored[1]
    tried=admitted=1
    seen={tuple(key['row'])}
    if total>1:
        for alt in candidates(free,key):
            if alt==key['row']:
                continue
            assert tuple(alt) not in seen
            seen.add(tuple(alt))
            assert shape_legal(83,alt,key['sites'],[sum(i!=x for i,x in enumerate(key['row']))])
            output=apply_key(key['physical'],alt,key['sites'],plain)
            assert all(x[:h]==y[:h] for x,y in zip(wire,output))
            tried+=1
            admitted+=packets.frame_ok(output)
            if admitted==128 or tried==10000:
                break
        else:
            assert tried==total
    assert stored[2:]==[tried,admitted,admitted+total-tried]
    return tried-admitted


def main():
    start=process_time()
    texts={}
    for name,root in [('primary',G),('repeat',G/'repeat')]:
        for a in read(root/'reveal.json')['answers'].values():
            if a['role']=='plant':
                texts[name,a['group']]=a['plain']
    raw=read(R/'ceiling.json')
    observed=set()
    reject=[0,0]
    with patch('cd2089_run.check',lambda:None):
        for i,(name,group,w,j,attempt,short,long) in enumerate(raw['rows']):
            plain=texts[name,group]
            observed.add((name,group,w,j))
            key,wire=generate(plain,w,f'{name}/{group}/{w}/{j}',attempt)
            assert apply_key(key['physical'],key['row'],key['sites'],plain)==wire
            reject[0]+=verify_class(plain,key,wire,24,short)
            reject[1]+=verify_class(plain,key,wire,30,long)
            if i%144==143:
                print(utc(),i+1,process_time()-start,flush=True)
    assert observed=={(name,g,w,j) for name,g in texts for w in range(8,17) for j in range(8)}
    for w in [None]+list(range(8,17)):
        results=raw['widths'][str(w)] if w else raw['overall']
        rows=[r for r in raw['rows'] if not w or r[2]==w]
        for h,k in [(24,5),(30,6)]:
            for m in (1,8):
                limits=results[str(h)]['limits'][str(m)]
                for idx,p in zip([4,3],limits):
                    exact=sum(min(Fraction(m,r[k][idx]),1) for r in rows)/len(rows)
                    assert abs(float(exact)-p)<1e-14
    write(R/'ceiling_replay.json',dict(utc=utc(),cases=len(observed),cpu=process_time()-start,
          frame_failures=reject,verified_limits=80))


if __name__=='__main__':
    main()
