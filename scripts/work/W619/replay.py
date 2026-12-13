"""Recompute W619 without using the primary selection, scoring, or encoding functions."""
from transfer import SPANS, L, OUT, PAIRS, K, verse
import collections, ctypes, hashlib, itertools, json, random, re, sys, time, unicodedata
from pathlib import Path
C=ctypes
lib=C.CDLL('generated/work_W619/replay.so')
lib.regenerate.argtypes=[C.POINTER(C.c_uint32),C.c_char_p,C.POINTER(C.c_int),C.c_void_p]
lib.regenerate.restype=None
steps=[j for spans in SPANS for j in [*itertools.chain.from_iterable(spans),-1]]
geometry=(C.c_int*len(steps))(*steps)
edges=[(sum(L[:p])+j,sum(L[:p])+j+1) for p,s in enumerate(SPANS) for a,b in s for j in range(a,b-1)]
assert len(edges)==429

def corpus(lang):
    en=lang=='EN'
    file='english_pg5186' if en else 'finnish_pg7000'
    chunks=[]
    for line in Path('data/reference_texts/kalevala_'+file+'.txt').read_text('utf-8-sig').splitlines():
        if line=='EPILOGUE' if en else line.startswith('*** END OF THE PROJECT GUTENBERG'): break
        if re.fullmatch('RUNE [IVXL]+[.]' if en else ' {2,4}[A-ZÄÖÅ][a-zäöå]+ runo',line.rstrip()):
            chunks.append([])
        elif chunks and line.strip(): chunks[-1].append(line)
    book=[''.join(c for c in unicodedata.normalize('NFC',''.join(lines[int(en):])).upper()
                  if c.isalpha()) for lines in chunks]
    freq=collections.Counter(''.join(book[:16]))
    letters=sorted(set(''.join(book)))
    counts={c:2 for c in letters}
    for _ in range(83-2*len(letters)):
        best=letters[0]
        for c in letters:
            if freq[c]*(1+counts[best])>freq[best]*(1+counts[c]): best=c
        counts[best]+=1
    assert (book,counts)==verse.book(lang)
    return book,counts

def seed(arm,i):
    return int(hashlib.sha256(('W619|%s|%d'%(arm,i)).encode()).hexdigest(),16)

def packet(lang,mode,i,book,sizes,letter):
    tag='main-'+lang
    r=random.Random(seed(tag+('-other' if letter=='C' else '-key'),i))
    names=r.sample(range(83),k=83)[::-1]
    pool={}
    for c,n in sizes.items():
        pool[c]=names[:n]
        names=names[n:]
    alias={tuple(sorted(pair)) for group in pool.values() for pair in itertools.combinations(group,2)}
    w=random.Random(seed(tag+('-A' if letter=='A' else '-B'),i))
    gen=random.Random(seed(tag+'-'+mode+'-'+letter,i))
    wire=[]
    for n,k in zip(L,w.sample(list(range(16,50)),9)):
        pos=w.randint(0,len(book[k])-n+1)
        panel=[66]
        if mode=='cycle':
            wheels={}
            for c,g in pool.items():
                j=gen.randint(0,len(g)-1)
                wheels[c]=collections.deque(g[j:]+g[:j])
        for c in book[k][pos:pos+n-1]:
            if mode=='cycle':
                x=wheels[c]
                while x[0]==panel[-1]: x.rotate(-1)
                panel.append(x[0])
                x.rotate(-1)
            else:
                g=pool[c][:]
                if panel[-1] in g: g.remove(panel[-1])
                panel.append(gen.choice(g))
        assert len(panel)==n and all(u!=v for u,v in zip(panel,panel[1:]))
        wire.extend(panel)
    return bytes(wire),alias

def twin(wire,arm,i):
    gen=random.Random(seed(arm,i))
    w=bytearray(wire)
    k=0
    for s,n in zip(SPANS,L):
        free=[k+j for a,b in s for j in range(a,b)]
        bag=[wire[j] for j in free]
        while True:
            gen.shuffle(bag)
            for x,j in zip(bag,free): w[j]=x
            if all(w[j-1]!=w[j] for j in range(k+1,k+n)): break
        k+=n
    return bytes(w)

def draws(wire,arm,i):
    big=seed(arm,i)
    words=(C.c_uint32*8)(*[big>>s & 0xffffffff for s in range(224,-1,-32)])
    out=C.create_string_buffer(199*1027)
    lib.regenerate(words,wire,geometry,out)
    return map(bytes,zip(*[iter(out.raw)]*1027))

def score(w,pairs=PAIRS):
    left=[set() for _ in K]
    right=[set() for _ in K]
    for j,k in edges:
        left[w[k]].add(w[j])
        right[w[j]].add(w[k])
    return [len(left[a]&left[b])+len(right[a]&right[b]) for a,b in pairs]

def totals(w,tag,i):
    obs=score(w)
    ref=[score(z) for z in draws(w,tag+'-base',i)]
    return dict(zip(PAIRS,obs)),{p:199*a-sum(col) for p,a,col in zip(PAIRS,obs,zip(*ref))}

def replay(row,book,sizes,lang):
    i=row['i']
    tag='main-'+lang+'-'+row['mode']
    data={name:packet(lang,row['mode'],i,book,sizes,name) for name in 'ABC'}
    for t,b in zip('UV','AB'):
        w,alias=data[b]
        data[t]=twin(w,tag+'-twin'+b,i),alias
    selected={}
    result={}
    for j,field in zip('AU',['first','shuffled']):
        w,alias=data[j]
        obs,r=totals(w,tag+'-'+j,i)
        top=sorted(PAIRS,key=lambda p:(-r[p],p))[:34]
        selected[j]=top
        end=r[top[-1]]
        assert row[field]==[len(alias.intersection(top)),sum(r[p] for p in top),end,list(r.values()).count(end)]
        assert top==[PAIRS[q] for q in row['lists'][int(j=='U')]]
    for j,field in zip('BCV',['shared','changed','twin']):
        top=selected['U' if j=='V' else 'A']
        w,alias=data[j]
        name=tag+'-'+j
        obs,r=totals(w,name,i)
        y=sum(obs[p] for p in top)
        x=sum(r[p] for p in top)
        ge=sum(sum(score(z,top))>=y for z in draws(w,name+'-test',i))
        keep=alias.intersection(top)
        overlap=len(set(top).intersection(sorted(PAIRS,key=lambda p:(-r[p],p))[:34]))
        assert row[field]==[ge,y,x,len(keep),sum(r[p] for p in keep),overlap]
        gen=random.Random(seed(name+'-graph',i))
        excess=0
        names=[a for a in K if a!=66]
        for _ in range(999):
            gen.shuffle(names)
            h=names[:66]+[66]+names[66:]
            excess+=sum(r[tuple(sorted((h[a],h[b])))] for a,b in top)>=x
        result[field]=excess
    return result

def run(lang):
    start=time.monotonic()
    book,sizes=corpus(lang)
    out=[]
    rows=json.loads((OUT/(lang+'.json')).read_text())['rows']
    assert len(rows)==128
    for row in rows:
        out.append(dict(i=row['i'],mode=row['mode'],**replay(row,book,sizes,lang)))
        if len(out)%16==0: print(lang,len(out),time.monotonic()-start,flush=True)
    (OUT/('replay_'+lang+'.json')).write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=out))+'\n')
    for mode in ('cycle','iid'):
        print(lang,mode,[sum(row[k]<50 for row in out if row['mode']==mode)
                         for k in ('shared','changed','twin')])
if __name__=='__main__':
    for lang in sys.argv[1:]: run(lang)
