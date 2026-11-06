"""Verbatim prose windows under a prospectively fixed phase-palette law.

The known copy geometry and no-double condition are source-construction
assumptions. Dials and books are drawn once. Window acceptance never consults
recovery, key-domain size, language likelihood, or the Eye ciphertext.
"""
from m96_1141_models import *
def source(d,key,corpus,seed):
    offsets=[sum(L[:b]) for b in range(9)];parent=list(range(sum(L)))
    def root(x):
        while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
        return x
    def join(x,y):parent[root(y)]=root(x)
    for i,j,f in TREE:
        for t in range(f):join(offsets[i]+t,offsets[j]+t)
    for i,s,j,t,n in COPIES:
        for k in range(n):join(offsets[i]+s+k,offsets[j]+t+k)
    for t in [*range(28,32),*range(36,49)]:join(t,offsets[1]+t)
    loc=collections.defaultdict(list)
    for b,n in enumerate(L):
        for t in range(n):loc[root(offsets[b]+t)].append((b,t))
    neq=collections.defaultdict(set)
    for i,j,f in TREE:
        a,b=root(offsets[i]+f),root(offsets[j]+f);assert a!=b;neq[a].add(b);neq[b].add(a)
    for t in [*range(24,28),*range(32,36)]:
        a,b=root(t),root(offsets[1]+t);assert a!=b;neq[a].add(b);neq[b].add(a)
    values={};windows=[];draws=0;rng=random.Random(seed)
    B=bank(d['bank_recipe']);emissions={}
    for b,n in enumerate(L):
        for t in range(n):emissions[b,t]=tuple(glyph(d,key,b,t,a) for a in range(27))
    def valid(proposal,seq):
        for r in seq:
            a=proposal[r]
            if any(q in proposal and proposal[q]==a for q in neq[r]):return False
            for b,t in loc[r]:
                g=emissions[b,t][a]
                for u in [t-1,t+1]:
                    if 0<=u<L[b]:
                        q=root(offsets[b]+u)
                        if q in proposal and emissions[b,u][proposal[q]]==g:return False
        return True
    # Longest possible union-consistent verbatim window at each first visit.
    # Its exact offset domain is traversed by one seeded coprime permutation.
    for b,n in enumerate(L):
        t=0
        while t<n:
            r=root(offsets[b]+t)
            if r in values:t+=1;continue
            seq=[r]
            while t+len(seq)<n:
                k=len(seq);q=root(offsets[b]+t+k)
                if q in values or q in seq or loc[q]!=[(j,s+k) for j,s in loc[r]]:break
                seq.append(q)
            count=len(corpus)-len(seq)+1;start=rng.randrange(count);stride=rng.randrange(1,count+1)
            while math.gcd(stride,count)!=1:stride=stride%count+1
            found=False
            for trial in range(count):
                pos=(start+trial*stride)%count;letters=[ABC.index(c) for c in corpus[pos:pos+len(seq)]];proposal=values|dict(zip(seq,letters));draws+=1
                if valid(proposal,seq):found=True;break
            if not found:return None,dict(status='EXACT_FINITE_WINDOW_DOMAIN_EMPTY',body=b,clock=t,length=len(seq),domain=count,seed=seed,windows=windows,draws=draws)
            values.update(zip(seq,letters))
            for bb,tt in loc[r]:windows.append(dict(body=bb,start=tt,length=len(seq),offset=pos,trials=trial+1))
            t+=len(seq)
    pt=[[values[root(offsets[b]+t)] for t in range(n)] for b,n in enumerate(L)];ct=encode(d,key,pt)
    assert all(pt[w['body']][w['start']:w['start']+w['length']]==[ABC.index(c) for c in corpus[w['offset']:w['offset']+w['length']]] for w in windows)
    assert not any(a==b for row in ct for a,b in zip(row,row[1:]))
    assert all(lcp(ct[i],ct[j])==f for i,j,f in TREE)
    assert [a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK
    assert all(pattern(ct[i][s:s+n])==pattern(ct[j][t:t+n]) for i,s,j,t,n in COPIES)
    return pt,dict(status='WITNESS',seed=seed,windows=windows,draws=draws,law='One book/key draw. Verbatim normalized windows, artificial joins, known36forks/18copylayout and E1/W1mask. Exact seeded offset traversal accepts only source inequalities and no adjacent equal emitted glyphs. No recovery/selector/domain-size/flatness conditioning. Public post49phasealignment at the knowncopy starts is part of the design prior.')
def fetch_books(required=6):
    import urllib.request,unicodedata
    res=read(R/'RESERVATIONS1141.json');eligible=[];attempts=[]
    for bid in res['reserved_ids']:
        if len(eligible)==required:break
        url=f'https://www.gutenberg.org/ebooks/{bid}.txt.utf-8'
        try:
            raw=urllib.request.urlopen(url,timeout=20).read();text=raw.decode('utf-8-sig');meta=text.split('*** START')[0]
            if not re.search(r'Language:\s*English',meta,re.I):attempts.append(dict(book=bid,status='NON_ENGLISH'));continue
            title=next((s[6:].strip() for s in meta.splitlines() if s.startswith('Title:')),'')
            if re.search(r'poem|poetry|sonnet|verse|dictionary|catalogue|index|dramatic|comedy|tragedy|play in',title,re.I):attempts.append(dict(book=bid,status='NON_PROSE_TITLE',title=title));continue
            body=re.split(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG EBOOK.*?\*\*\*',text,flags=re.S|re.I)[-1];body=re.split(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG EBOOK',body,flags=re.I)[0]
            lines=[s for s in body.splitlines() if s.strip()];fraction=sum(len(s)>55 for s in lines)/max(1,len(lines))
            normalized=re.sub('[^a-z]+',' ',unicodedata.normalize('NFKD',body).encode('ascii','ignore').decode().lower()).strip()
            if len(normalized)<30000 or fraction<.45:attempts.append(dict(book=bid,status='SHORT_OR_LOW_PROSE_LINE_FRACTION',characters=len(normalized),fraction=fraction));continue
            rp=G/f'books/PG{bid}.txt';rp.write_bytes(raw);p=G/f'books/A27_{bid}.txt';p.write_text(normalized)
            eligible.append(dict(book=bid,title=title,url=url,characters=len(normalized),longline_fraction=fraction,raw=pin(rp),normalized=pin(p)))
        except Exception as e:attempts.append(dict(book=bid,status='FETCH_FAILED',error=str(e)))
    assert len(eligible)==required,('PUBLIC_BOOK_FETCH_INCOMPLETE',attempts)
    res['used_ids']=[b['book'] for b in eligible];write(R/'RESERVATIONS1141.json',res);write(R/'SOURCES1141.json',dict(books=eligible,attempts=attempts,selection='First6accessible reserved English prose books>=30000normalizedcharacters and>.45longlinefraction; disjoint accessible prior IDs, no author/continuous-fiction guarantee. Pilotbooks0/1; ownergatebooks2..5.'))
    return eligible
