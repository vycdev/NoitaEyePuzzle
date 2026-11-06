"""LETTER_TICK puzzle geometry, with no shared module side effects."""
from tt1111_common import *
defs(ROOT/'scripts/lt1105_model.py',{'member','charts','sites','encode','inverse','census','all_members'},globals())
defs(ROOT/'scripts/lt1105_facts.py',{'tick_masks','dilate','fact_domain','fact_schedule'},globals())

def physical(m,text,naming):
    """Independent literal emitted-site construction for the controls."""
    out=[];traces=[]
    for b,row in enumerate(text):
        p=list(range(m['n']));fixed={(x+m['switch'])%m['n']for x in m['bank']}
        route=sorted(set(range(m['n']))-fixed,key=lambda x:((x*x+(b+1)*x)%m['n'],x))
        if b:
            for i,x in enumerate(route):p[x]=route[(i+7*b+1)%len(route)]
        T=0;obs=[];trace=[]
        for t,a in enumerate(row):
            x=(m['bank'][a]+t+T)%m['n']
            obs.append(naming[p[x]if t>=m['switch']else x]);trace.append(T)
            T+=int(a in m['R'])
        out.append(obs);traces.append(trace)
    return out,traces

def naming_oracle(m,ct):
    """Enumerate every naming and independently decode its unique tick path."""
    n=m['n'];w=[]
    # Cache literal source words, not the production clock implementation.
    words=[]
    for b,row in enumerate(ct):
        table={}
        for text in itertools.product(range(m['A']),repeat=len(row)):
            packet,tr=physical(m,[[]]*b+[text],list(range(n)))
            table[tuple(packet[b])]=(text,tr[b])
        words.append(table)
    for sig in itertools.permutations(range(n)):
        inv=[sig.index(g)for g in range(n)];txt=[];tr=[]
        for b,row in enumerate(ct):
            entry=words[b].get(tuple(inv[g]for g in row))
            if entry is None:break
            txt.append(list(entry[0]));tr.append(entry[1])
        else:w.append(dict(naming=list(sig),text=txt,ticks=tr))
    return w

def word_oracle(m,ct):
    """Second exhaustive axis: source words imply tick words and partial naming."""
    count=0;texts=set();ticks=set();cells=sum(map(len,ct))
    for flat in itertools.product(range(m['A']),repeat=cells):
        text=[];at=0
        for row in ct:text.append(list(flat[at:at+len(row)]));at+=len(row)
        emitted,tr=physical(m,text,list(range(m['n'])));f={};rev={};okay=True
        for x,g in zip(sum(emitted,[]),sum(ct,[])):
            if x in f and f[x]!=g or g in rev and rev[g]!=x:okay=False;break
            f[x]=g;rev[g]=x
        ticks.add(tuple(int(a in m['R'])for a in flat))
        if okay:count+=1;texts.add(tuple(map(tuple,text)))
    return dict(legal_source_words=count,texts=texts,binary_tick_words=len(ticks),source_words=m['A']**cells)
