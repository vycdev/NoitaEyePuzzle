"""Descriptive attribution of short matches, including non-book matter."""
from collections import Counter
import json
from functools import lru_cache
import time

from inputs806 import W, ALPHA, OUT, eyes, packets, slots, source, save
from ordered import primary, second, replay
from practice import check
from compare import native
from screen import index_filter
from ordinal_index import joins


def types(events,g,s,sizes):
    feasible=[]
    if g>=0:
        choices=range(len(sizes))
    else:
        choices=[None]
    for owner in choices:
        p,_=primary(sizes,events,g,s,'pause',owner)
        q=second(sizes,events,g,s,'pause',owner)
        assert (p is None)==(q is None)
        if p is None:
            continue
        profiles=[]
        for book in (p,q):
            if g>=0:
                assert book[g]==owner
            replay(book,sizes,events,g,s,'pause')
            a=b=c=0
            for w,t in events:
                for i,x in enumerate(t):
                    if sizes[x]==1:
                        a+=1
                    elif sizes[x]==2 and x==(t[i-1] if i else owner):
                        b+=1
                        c+=i==0
            profiles.append((a,b,c))
        assert profiles[0]==profiles[1]
        feasible.append(profiles[0])
    assert feasible
    flags = []
    for i,name in enumerate(('singleton','two','initial')):
        if min(p[i] for p in feasible):
            flags.append(name+'_forced')
        elif max(p[i] for p in feasible):
            flags.append(name+'_optional')
    if not flags:
        flags.append('no_pause')
    if check(sizes,events,g,s,'always')=='ok':
        flags.append('also_always')
    return flags


def main():
    before,wall=time.process_time(),time.monotonic()
    data,starts,sizes,_=source()
    raw=W.dpath('kalevala_finnish_pg7000.txt').read_text(encoding='utf-8')
    pre,other=raw.split('*** START OF THE PROJECT GUTENBERG EBOOK KALEVALA ***')
    inner,tail=other.split('*** END OF THE PROJECT GUTENBERG EBOOK KALEVALA ***')
    pre=W.normalize_text(pre+' START OF THE PROJECT GUTENBERG EBOOK KALEVALA',ALPHA)
    inner=W.normalize_text(inner,ALPHA)
    tail=W.normalize_text('END OF THE PROJECT GUTENBERG EBOOK KALEVALA '+tail,ALPHA)
    lo=len(pre)+1
    end=lo+len(inner)
    assert ' '.join((pre,inner,tail))==''.join(ALPHA[x] for x in data)
    assert data.find(bytes(ALPHA.index(c) for c in inner))==lo
    source_rows,decks,_=eyes()
    original=json.loads((OUT/'boundary.json').read_text())
    target={(x['packet'],x['deck'],x['frame']):x['pause'] for x in original['cells']}
    assert len(target)==102

    @lru_cache(None)
    def candidates(f,k,n):
        group=Counter(data[i:i+n] for i in starts)
        w=source_rows[k*6][f:f+n]
        valid=index_filter(w,group,sizes,0)[0]
        inside=Counter(data[i:i+n] for i in starts if lo<=i and i+n<=end)
        return valid,inside

    output=[]
    one=[]
    for packet,rr,dd in packets(source_rows,decks):
        for d,(B,s) in dd.items():
            for f in (1,3):
                ref=target[packet,d,f]
                n=ref['maximum']
                wires,g=slots(rr,B,f)
                sides=tuple(w[:n] for w in wires)
                hits=[]
                inside=[]
                for k,w in enumerate(sides):
                    texts,yes=candidates(f,k,n)
                    bits=native(sizes,[w+bytes([g%256])],list(texts),s)
                    hits.append({t:texts[t] for t,b in zip(texts,bits) if b&1})
                    inside.append(yes)
                counts=Counter()
                categories=Counter()
                tried=0
                for a,b in joins(sides,hits,g,s,sizes,'pause',0):
                    tried+=1
                    events=list(zip(sides,(a,b)))
                    if check(sizes,events,g,s,'pause')!='ok':
                        continue
                    flags=types(events,g,s,sizes)
                    weight=hits[0][a]*hits[1][b]
                    within=inside[0][a]*inside[1][b]
                    counts['distinct']+=1
                    counts['weight']+=weight
                    counts['both_inside']+=within
                    for flag in flags:
                        counts[flag]+=weight
                    categories['+'.join(flags)]+=weight
                assert tried==ref['last']['tested']
                assert counts['distinct']==ref['last']['distinct'] and counts['weight']==ref['last']['joint']
                output.append(dict(packet=packet,deck=d,frame=f,length=n,counts=counts,types=categories))
                if packet=='eyes' and f==3:
                    texts,yes=candidates(f,1,20)
                    w=wires[1][:20]
                    for t,z in texts.items():
                        events=[(w,t)]
                        if check(sizes,events,g,s,'pause')=='ok':
                            one.append([d,z,yes[t],types(events,g,s,sizes)])
                if time.process_time()-before>1490:
                    raise TimeoutError('CPU')
        print(packet,round(time.process_time()-before,3),flush=True)
    assert len(one)==3
    print(one,output[:6],flush=True)
    save('attribution.json',dict(inside=[lo,end],single=one,cells=output,
                                 cpu=time.process_time()-before,wall=time.monotonic()-wall))


if __name__=='__main__':
    main()
