"""Direct complete small worlds, nontrivial colliding paths, supplied-text plants."""
from collections import Counter
import itertools
from random import Random
import re
import time
from common import decks, L, Q, ROOT, P, G, DM, FB, run, job, save


def brute(row, stats):
    p,g,f,h,n,*flat=row
    e,w=flat[:h+n],flat[h+n:]
    counts=[[0]*(2*n+1) for _ in DM]
    for s in range(1,p):
        x=y=s
        seq=[]
        end=h+n
        for t,(a,b) in enumerate(zip(e,w)):
            u,v=g*x%p,g*y%p
            x=(u+a,u+g*a,u*a)[f]%p
            y=(v+b,v+g*b,v*b)[f]%p
            if t>=h:
                seq.append((round(81*u/p)==round(81*v/p),u%82==v%82))
            if not x or not y:
                end=t
                break
        stats['starts']+=1
        stats['early_faults' if end<h else 'late_faults' if end<h+n else 'legal']+=1
        if end<h: continue
        for rule,c in enumerate(counts):
            if seq[0][rule]: c[0]+=1
            for j in range(end-h):
                if not seq[j][rule]: break
                c[1+j]+=1
                if end==h+n: c[1+n+j]+=1
                else: stats['discarded_prefix_hits']+=1
    return counts[0]+counts[1]


def tiny(rng):
    tests=[]
    primes=(89,127,257,1009,8191)
    for p,fb,i in itertools.product(primes,FB,range(16)):
        g=rng.randrange(1,p)
        h,n=(13,12) if i<8 else (rng.randrange(1,7),rng.randrange(1,9))
        x,y=[[rng.randint(1,83) for _ in range(h+n)] for j in range(2)]
        if i%4!=3: y[h-1:]=x[h-1:]
        if i%4==0: y=x[:]
        if i%4==1 and h>2 and fb=='mul': y[0:2]=x[1::-1]
        tests.append(job([x,y],fb,h,p,g))
    stats=Counter()
    ref=[brute(t,stats) for t in tests]
    for prog in ('forward','reverse'):
        result,_=run(prog,tests)
        for k,(a,b) in enumerate(zip(result,ref)):
            assert a==b,(prog,k,a,b)
    assert min(stats.values()) and stats['discarded_prefix_hits']>0
    return dict(primes=primes,tests=len(tests),counts_checked_per_route=sum(map(len,ref)),**stats)


def forged(rng):
    # Find unequal legally labelled words with equal base-G polynomial value.
    cache={}
    for _ in range(500000):
        z=rng.sample(range(1,84),12)
        k=0
        for a in z: k=(G*k+a)%P
        if k in cache and cache[k][0]!=z[0] and cache[k][-1]!=z[-1]:
            left,right=cache[k],z
            break
        cache[k]=z
    else: raise AssertionError('no additive collision')
    result={}
    for fb in FB:
        a,b=(left,right) if fb!='mul' else (left,left[::-1])
        seq=rng.sample([j for j in range(1,84) if j not in a+b],13)
        x=y=L.S
        for i,(l,r) in enumerate(zip(a+seq,b+seq)):
            assert x and y
            u,v=G*x%P,G*y%P
            if i>=12:
                assert u==v and all(L.dval(u,d)==L.dval(v,d) for d in DM)
            x,y=L.nxt(u,l,fb),L.nxt(v,r,fb)
            if i==0: assert x!=y
        assert x==y!=0
        result[fb]=[a,b,seq]
    # Reverse from an exact zero after a specified event. Every earlier state
    # must be nonzero so rejection is actually tested at the intended event.
    zero=0
    for fb,i in itertools.product(FB[:2],range(25)):
        z=list(range(1,26))
        s=0
        for k in z[i::-1]:
            s=(s-(G if fb=='addG' else 1)*k)*pow(G,-1,P)%P
            assert s
        try:
            L.decode([a-1 for a in z],82,list(range(83)),s,'lin','R',1,'c',fb)
        except L.ZeroState as err:
            assert err.args==(i+1,)
            zero+=1
        else: raise AssertionError()
    edge=0
    for k in range(1,82):
        q=((2*k-1)*P+161)//162
        for u,want in ((q-1,k-1),(q,k)):
            assert L.R(82,u)==Q.rounded(82,u)==want
            edge+=1
    wrap=0
    for z in range(1,84):
        for u in (1,82,83,P-1,P-z,P-G*z,P-G*z+1):
            for fb in FB:
                assert L.nxt(u,z,fb)==Q.advance(u,z,fb)
                wrap+=1
    # A full-size split can agree immediately on both bins without merging.
    x=1
    y=x+82
    assert x!=y and all(L.dval(x,d)==L.dval(y,d) for d in DM)
    # A common draw 2, then add z=1 versus z=83. The next
    # draws differ by 82*G and both lie in bin zero.
    u=2
    v,w=[G*L.nxt(u,z,'add')%P for z in (1,83)]
    assert v!=w and all(L.dval(v,d)==L.dval(w,d) for d in DM)
    return dict(merger_words=result,zero_caught=zero,edges=edge,wrap_checks=wrap,
                distinct_equal_bin_draws=[v,w])


def plants(rng):
    sources={}
    for tag,file,extra in [('EN','english_pg5186',''),('FI','finnish_pg7000','ÅÄÖ')]:
        letters='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+extra
        raw=(ROOT/f'data/reference_texts/kalevala_{file}.txt').read_text().upper()
        sources[tag]=(re.sub('[^'+letters+']+',' ',raw).strip(),letters+' ')
    stats={k:Counter() for k in sources}
    for (name,(B,s0)),fs,sgn,code,dm,fb,lang,rep in itertools.product(
            decks().items(),(1,3),(1,-1),('label','slot'),DM,FB,sources,range(16)):
        cnt=stats[lang]
        text,alpha=sources[lang]
        j=rng.randrange(len(text)-80)
        xs=[alpha.index(x) for x in text[j:j+80]]
        ys=xs[:]
        ys[25-fs]=(ys[25-fs]+rng.randrange(1,len(alpha)))%len(alpha)
        lists=L.lists_for(B,'lin')
        pos={a:i for i,a in enumerate(B)}
        pair=[]
        for j,word in enumerate((xs,ys)):
            prev=B[74+j] if fs==1 else 5
            s=s0
            path=[]
            for t,x in enumerate(word,fs):
                u=G*s%P
                d=L.dval(u,dm)
                # Select c1 at list index 0 in both panels, below both
                # external cards. Avoid the different-card artifact in W699.
                bias=(-xs[0]-sgn*d) if t==1 else 7*t+13*prev
                c=lists[prev][(x+bias+sgn*d)%82]
                assert c!=prev
                z=1+(c if code=='label' else pos[c])
                ns=L.nxt(u,z,fb)
                assert ns
                path.append((prev,c,d,s))
                # Separate slot extraction and decryption of supplied plants.
                v=Q.step(s)
                k=pos[c]-int(pos[c]>pos[prev])
                assert (k-sgn*Q.drawd(v,dm)-bias)%82==x
                assert Q.glyph(B,pos,prev,k,'lin')==c
                assert Q.advance(v,1+(c if code=='label' else B.index(c)),fb)==ns
                s,prev=ns,c
                cnt['events']+=1
            pair.append(path)
        a,b=pair
        assert next(i for i,(v,w) in enumerate(zip(a,b),fs) if v[1]!=w[1])==25
        cnt['pairs']+=1
        for v,w in zip(a[26-fs:],b[26-fs:]):
            cnt['suffix']+=1
            cnt['different_offsets']+=v[2]!=w[2]
            if v[:2]==w[:2]:
                assert v[2]==w[2]
                cnt['same_previous_and_output']+=1
            if v[1]==w[1] and v[2]!=w[2]: cnt['same_output_different_offset']+=1
    assert all(c['different_offsets'] and c['same_previous_and_output'] for c in stats.values())
    return stats


if __name__=='__main__':
    start=time.monotonic()
    rng=Random(707)
    out=dict(tiny=tiny(rng),forged=forged(rng),plants=plants(rng))
    out['seconds']=round(time.monotonic()-start,4)
    print(out)
    save('controls',out)
