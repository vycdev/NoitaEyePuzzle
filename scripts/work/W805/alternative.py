"""Exact same-pattern alternatives for every allowed single edit of each copy."""
from common import *
from ctypes import CDLL, c_int, c_char_p, create_string_buffer
from time import perf_counter

native = CDLL(str(TMP/"alternative.dylib")).alternatives
native.argtypes=[c_char_p,c_int,c_int,c_char_p,c_char_p,c_int,c_char_p,c_char_p,c_char_p,c_char_p]
native.restype=c_int


def alternatives(key,start,base,obs):
    abc=len(key["slots"])
    n=len(obs)
    nopt=24*(abc-1)
    words=create_string_buffer(nopt*n)
    flags=create_string_buffer(nopt)
    assert native(bytes(base),n,start,bytes(W.D),bytes(key["slots"]),abc,
                  b"".join(map(bytes,key["Ulist"])),obs,words,flags)==nopt
    words=words.raw
    for i,yes in enumerate(flags.raw):
        if yes:
            j,x=divmod(i,abc-1)
            t=start+j+10
            yield t,x+int(x>=base[t]),words[n*i:n*(i+1)]


def veto_index(rows,q):
    lookup={}
    for p,s in enumerate(rows):
        if q!=p:
            for i in range(len(s)-24):
                k=s[i:i+25]
                if lookup.setdefault(k,i)!=i:
                    lookup[k]=-1
    return lookup


def clash(tab,s):
    return any(tab.get(s[i:i+25],i)!=i for i in range(len(s)-24))


def incidence(edges,tx):
    bad=0
    neighbors=defaultdict(list)
    for p,a,q,b in edges:
        u,v=tx[p][a-1],tx[q][b-1]
        bad+=u!=v
        neighbors[p,a-1].append(v)
        neighbors[q,b-1].append(u)
    return bad,neighbors


def trial(lang,law,i):
    (tx,clean,raw),key,plants,draws,retries=sample(lang,law,i)
    rows=encode(law,key,tx)
    hits=scan(rows)
    sets=dict(zip(("plain","interior"),choose(rows,hits)))
    info={k:incidence(es,tx) for k,es in sets.items()}
    packet=Counter(packets=1)
    states=set()
    example=None
    for p,a,q,b,j in draws:
        bag=Counter(copies=1,choices=24*(len(key["slots"])-1))
        start=b-1
        old=start+j
        seq=clean[q]
        obs=rows[q]
        tab=veto_index(rows,q)
        skip=clash(tab,obs)
        bag["veto_original"]=int(skip)
        offsets=set()
        actual=0
        events=set()
        for t,x,word in alternatives(key,start,seq,obs):
            bag["pattern"]+=1
            if (t,x)==(old,tx[q][old]):
                assert word==obs
                actual+=1
            if skip or clash(tab,word):
                continue
            bag["kept"]+=1
            offsets.add(t)
            if t==old:
                continue
            for name,(bad,neighbors) in info.items():
                diff=0
                flip=False
                for pos,new in ((old,seq[old]),(t,x)):
                    for v in neighbors.get((q,pos),()):
                        before,after=tx[q][pos]!=v,new!=v
                        diff+=int(after)-int(before)
                        flip|=before!=after
                assert bad+diff>=0
                if flip:
                    events.add(name+"_tie")
                if bool(bad+diff)==bool(bad):
                    continue
                tag=name+("_wrong_to_clean" if bad else "_clean_to_wrong")
                events.add(tag)
                if name=="interior" and example is None:
                    alt=[s[:] for s in tx]
                    alt[q][old]=seq[old]
                    alt[q][t]=x
                    newrows=encode(law,key,alt,True)
                    assert newrows[q]==word
                    assert selection.pattern(word)==selection.pattern(obs)
                    newhits=scan(newrows)
                    assert newhits==hits and choose(newrows,newhits)==tuple(sets.values())
                    assert selection.lags(rows)==selection.lags(newrows)
                    for k,es in sets.items():
                        assert score(es,alt,masks([], "none"))["wrong"]==incidence(es,alt)[0]
                    assert incidence(sets[name],alt)[0]==bad+diff
                    example=dict(packet=i,copy=[NAMES[p],a,NAMES[q],b],initial_offset=j,
                                 other_offset=t-start,other_letter=W.TEXT[lang][1][x],wrong=[bad,bad+diff],
                                 glyph_changes=sum(u!=v for u,v in zip(word,obs)),runs=list(I.runs(sets[name])))
        assert actual==1
        if not skip:
            assert old in offsets
        bag["offsets"]+=len(offsets)
        if len(offsets)>1:
            events.add("moved")
        for e in events:
            bag[e+"_copies"]+=1
        states.update(events)
        packet.update(bag)
    for e in states:
        packet[e+"_packets"]+=1
    assert (example is not None)==any(t in states for t in ("interior_wrong_to_clean","interior_clean_to_wrong"))
    return packet,example


def run():
    start=perf_counter()
    results={}
    for lang,law in CELLS:
        t=perf_counter()
        stats=Counter()
        examples={}
        for i in range(1000):
            bag,ex=trial(lang,law,i)
            stats.update(bag)
            if ex:
                examples.setdefault("wrong" if ex["wrong"][0] else "clean",ex)
        results[lang+"-"+law]=dict(counts=stats,examples=examples,seconds=round(perf_counter()-t,3))
        print(lang,law,round(perf_counter()-t,3),stats,flush=True)
    save("alternative.json",dict(cases=results,seconds=round(perf_counter()-start,3)))


if __name__=="__main__":
    run()
