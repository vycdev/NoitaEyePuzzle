"""One-letter challenges across the entire two-witness geometry."""
from common import *

geometry=s.ties(margin(s.FULL))
assert paths(geometry)==boolean(geometry)
queries=sorted(e for e,n in paths(geometry).items() if n==2)
assert len(queries)==120

def prepare(index,books):
    master=BASE+10000+index
    e=queries[index//12]
    side=(index//6)%2
    i,x=e[2*side:2*side+2]
    for a in range(10000):
        base,offs=s.tree_source(books[index%2],s.derive(master+100000*a,'source'),'P')
        text=s.project(base,s.FULL)
        if text[i][x]!=26: break
    else: raise RuntimeError('source cap')
    assert text==s.graph_copy(base,s.FULL)
    for b in range(10000):
        k=s.key(master+100000*b)
        c=s.encode(*k,text)
        if s.legal(c) and s.legal(s.encode(*k,base)): break
    else: raise RuntimeError('key cap')
    assert circular(text,k)==c and s.decrypt(c,k[1],k[2],k[0])==text
    return e,i,x,text,k,c,a,b

def score(e,raw):
    edges=s.ties(margin(raw))
    if e not in edges: return -1
    neighbors=defaultdict(set)
    for f in edges:
        if (f[0],f[2])==(e[0],e[2]): continue
        neighbors[f[:2]].add(f[2:])
        neighbors[f[2:]].add(f[:2])
    return len({a for a,t in neighbors[e[:2]]&neighbors[e[2:]]})

def trial(index,books,det,alt,examples):
    e,i,x,text,k,c,a,b=prepare(index,books)
    raw=list(map(list,det(c)))
    assert alt(c)==raw
    n=score(e,raw)
    assert boolean(s.ties(margin(raw))).get(e,-1)==n
    original,_=direct(c,margin(raw))
    letter=text[i][x]
    assert letter==text[e[0]][e[1]]==text[e[2]][e[3]]
    # Materialize the deck at the marked cell once.
    bank,deck,moves=k
    for ch in text[i][:x]:
        deck=[deck[(u+1)%83] for u in moves[ch]]
    assert deck[bank[letter]]==c[i][x]
    out=[]
    for z in range(26):
        if z==letter: continue
        changed=c[:]
        changed[i]=c[i][:]
        changed[i][x]=deck[bank[z]]
        assert changed[i][x]!=c[i][x]
        line=text[i][:]
        line[x]=z
        assert circular([line],k)==[changed[i]]
        if not s.legal(changed):
            out.append(-2)
            continue
        now=list(map(list,det(changed)))
        assert alt(changed)==now
        if now!=raw:
            out.append(score(e,now))
            continue
        repaired,_=direct(changed,margin(now))
        identical=repaired==original
        out.append(11 if identical else 10)
        if identical and n==2 and e in repaired:
            key=str(index%2)+'/'+str((index//6)%2)
            if key not in examples:
                mid=[]
                for j,t in [(j,t) for j in range(9) for t in range(s.L[j])]:
                    edges=s.ties(margin(now))
                    if all(min(u,(j,t))+max(u,(j,t)) in edges for u in (e[:2],e[2:])):
                        mid.append((j,t))
                examples[key]=dict(index=index,query=e,changed=[i,x],middle=mid,
                                   glyphs=[c[i][x],changed[i][x]],letters=[letter,z],
                                   raw=raw,retained=len(repaired))
    return [index,a,b,n,int(e in original),letter,out]

def run(shard):
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    det=s.Detector(WORK)
    s.WORK=WORK/f"shard{shard}"
    s.WORK.mkdir(exist_ok=True)
    alt=distance_detector()
    out=[]
    examples={}
    for i in range(720*shard,720*(shard+1)):
        if time.monotonic()-start>2300: break
        out.append(trial(i,books,det,alt,examples))
        if len(out)%60==0: print(shard,len(out),time.monotonic()-start,flush=True)
    save(OUT/f'challenge{shard}.json',dict(examples=examples,rows=out,seconds=time.monotonic()-start))
    print(len(out),time.monotonic()-start)

def summarize(rows):
    counts=Counter()
    errors=defaultdict(list)
    for index,a,b,n,retained,letter,out in rows:
        counts['packets']+=1
        counts['clean_present']+=n>=0
        counts['clean_retained']+=retained
        counts['any_identical']+=11 in out
        counts['any_retained_identical']+=int(retained and 11 in out)
        counts['any_geometry']+=max(out)>=10
        legal=[x for x in out if x!=-2]
        counts['legal']+=len(legal)
        if not legal: continue
        counts['eligible']+=1
        for z in legal:
            v=n if z>=10 else z
            counts['edited_present']+=v>=0
            counts['lower' if v<n else 'same' if v==n else 'higher']+=1
            counts['geometry']+=z>=10
            counts['identical']+=z==11
            counts['edited_two']+=v==2
        for flag,cut in [('geometry',10),('identical',11)]:
            errors[flag].append(.5*sum(z>=cut for z in legal)/len(legal))
    return dict(counts=counts,error={k:mean(v) for k,v in errors.items()})

def summary():
    rows=sum([read(OUT/f'challenge{shard}.json')['rows'] for shard in range(2)],[])
    data=defaultdict(list)
    for r in rows:
        i,a,b,n,retained,letter,out=r
        for prefix in ['all',f'clean{n}']:
            for suffix in ['',f'/side{i//6%2}',f'/lang{i%2}',f'/retained{retained}']:
                data[prefix+suffix].append(r)
    result={k:summarize(v) for k,v in data.items()}
    save(OUT/'challenge.json',result)
    for k,v in result.items():
        if '/' not in k: print(k,v)

if __name__=='__main__':
    if sys.argv[1]=='summary': summary()
    else: run(int(sys.argv[1]))
