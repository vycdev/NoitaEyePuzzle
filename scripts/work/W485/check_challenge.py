"""Rebuild edited and unedited observations, including an independent Python scan."""
from common import *
from fractions import Fraction
from challenge import queries

def reconstruct(master,a,b,book_i):
    base,offsets=s.tree_source(book_i,s.derive(master+100000*a,'source'),'P')
    text=restore(book_i,dict(master=master+100000*a,offsets=offsets),s.FULL)
    k=s.key(master+100000*b)
    c=circular(text,k)
    assert s.legal(c) and s.legal(circular(base,k))
    return text,k,c

def final(c,raw):
    windows=margin(raw)
    packet=dict(glyphs=c,n=83,opening_pairs=s.PAIRS,lengths=s.L)
    while True:
        charts=s.law_free(packet,windows)
        if not any(r['conflict_left_clocks'] for r in charts['alignments']):
            return s.ties(windows)
        windows,step=s.choose_trim(packet,windows)
        assert 'conflict' in step

def check_example(example,text,k,c):
    i,x=example['changed']
    e=tuple(example['query'])
    t=[r[:] for r in text]
    assert t[i][x]==example['letters'][0]
    t[i][x]=example['letters'][1]
    d=s.encode(*k,t)
    assert c==s.encode(*k,text)
    assert [(a,j) for a,line in enumerate(c) for j,v in enumerate(line) if v!=d[a][j]]==[(i,x)]
    assert [c[i][x],d[i][x]]==example['glyphs']
    final_sets=[]
    for msg,cipher in ((text,c),(t,d)):
        assert s.legal(cipher) and s.decrypt(cipher,k[1],k[2],k[0])==msg
        raw=list(map(list,s.scan(cipher)))
        assert raw==example['raw']
        final_sets.append(final(cipher,raw))
        rows=s.ties(margin(raw))
        graph=[(z[:2],z[2:]) for z in rows]+[(z[2:],z[:2]) for z in rows]
        via=sorted({y for u,y in graph if u==e[:2] for v,w in graph if v==y and w==e[2:]})
        assert len({a for a,j in via})==2 and via==list(map(tuple,example['middle']))
        assert e in final_sets[-1]
    assert final_sets[0]==final_sets[1] and len(final_sets[0])==example['retained']
    a,x,b,y=e
    assert text[a][x]==text[b][y] and t[a][x]!=t[b][y]

def main():
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    counts=Counter()
    risks=defaultdict(list)
    for shard in range(2):
        data=read(OUT/f'challenge{shard}.json')
        examples={v['index']:v for v in data['examples'].values()}
        for off,(idx,a,b,n,r,z,flags) in enumerate(data['rows']):
            assert idx==720*shard+off
            e=queries[idx//12]
            i,x=(e[:2],e[2:])[idx//6%2]
            text,k,c=reconstruct(BASE+10000+idx,a,b,books[idx%2])
            assert x>max(d for u,v,d in s.PAIRS if i in (u,v))
            assert text[i][x]==z<26
            hist=Counter(sum(c,[]))
            assert len(flags)==25
            legal=[]
            for repl,flag in zip([h for h in range(26) if h!=z],flags):
                row=text[i][:]
                row[x]=repl
                enc=s.encode(*k,[row])[0]
                assert enc[:x]==c[i][:x] and enc[x+1:]==c[i][x+1:] and enc[x]!=c[i][x]
                valid=hist[c[i][x]]>1 and enc[x] not in [enc[x-1],enc[x+1]]
                assert valid==(flag!=-2)
                if valid: legal.append(flag)
                counts['alternatives']+=1
                counts['legal']+=valid
            if legal:
                for cut in (10,11):
                    error=Fraction(sum(g>=cut for g in legal),2*len(legal))
                    risks['all',cut].append(error)
                    risks['clean'+str(n),cut].append(error)
            if idx in examples:
                check_example(examples[idx],text,k,c)
                counts['examples']+=1
    summary=read(OUT/'challenge.json')
    audit={}
    for (group,cut),v in risks.items():
        name='geometry' if cut==10 else 'identical'
        val=mean(v)
        assert abs(val-summary[group]['error'][name])<1e-14
        audit[group+'/'+name]=str(val)
    result=dict(counts=counts,risks=audit,seconds=time.monotonic()-start)
    save(OUT/'check_challenge.json',result)
    print(result)
if __name__=='__main__': main()
