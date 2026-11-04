"""Exact positional opening-tree census and canonical natural-verse menus."""
from m74g_1014_common import *
import urllib.request
NODE=(2,[(24,[0,1,2]),(5,[3,(9,[4,(20,[6,7,8])]),5])])

def normalize(s,A):
    return ''.join(c for c in unicodedata.normalize('NFC',s.lower()) if c in ALPH[A])

def fetch(bid):
    p=G/'books'/f'pg{bid}.txt'
    if not p.exists():p.write_bytes(urllib.request.urlopen(f'https://www.gutenberg.org/cache/epub/{bid}/pg{bid}.txt',timeout=40).read())
    return p

def kalevala_segments(path,language):
    lines=Path(path).read_text(encoding='utf-8-sig').splitlines(keepends=True)
    if language=='fi':heads=[i for i,s in enumerate(lines)if re.fullmatch(r'\s*[A-ZÄÖÅ][a-zäöå]+ runo\s*',s)]
    else:heads=[i for i,s in enumerate(lines)if re.fullmatch(r'RUNE [IVXL]+\.\s*',s)]
    assert len(heads)==50,(language,len(heads))
    end=next(i for i,s in enumerate(lines)if s.startswith('*** END OF'))
    if language=='en':end=next(i for i in range(heads[-1]+1,end)if lines[i].strip()=='THE END')
    segments=[]
    for j,h in enumerate(heads):
        e=heads[j+1]if j+1<len(heads)else end;s=h+1
        if language=='en':
            while s<e and(not lines[s].strip()or lines[s].strip().isupper()):s+=1
        segments.append((j+1,[(i+1,lines[i])for i in range(s,e)]))
    return segments

def windows(segments,A):
    rows=[];audit=[]
    for runo,lines in segments:
        chunks=[normalize(s,A)for _,s in lines];text=''.join(chunks);offset=0
        for (line,raw),chunk in zip(lines,chunks):
            if chunk.strip():
                lead=len(chunk)-len(chunk.lstrip(' '));tail=text[offset+lead:]
                if len(tail)>=3:rows.append(dict(line=line,runo=runo,text=tail[:max(L)+1],offset=offset+lead))
            offset+=len(chunk)
        audit.append(dict(runo=runo,characters=len(text),normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),lines=len(lines)))
    return rows,audit

def decoy_segments(path,language):
    lines=Path(path).read_text(encoding='utf-8-sig').splitlines(keepends=True)
    if language=='en':
        heads=[i for i,s in enumerate(lines)if re.fullmatch(r'[IVXL]+\s*',s)]
        assert len(heads)==22
        end=next(i for i in range(heads[-1]+1,len(lines))if lines[i].strip().lower().startswith('vocabulary'))
        return [(j+1,[(i+1,lines[i])for i in range(h+2,heads[j+1]if j+1<len(heads)else end)])for j,h in enumerate(heads)]
    # Exclude the newer songs in the preface; use the three old folk-song books.
    first=max(i for i,s in enumerate(lines)if s.strip()=='ENSIMÄINEN KIRJA')
    end=next(i for i,s in enumerate(lines)if s.startswith('*** END OF'))
    heads=[i for i in range(first,end)if re.match(r'^ {10}\d+\. ',lines[i])]
    out=[]
    for j,h in enumerate(heads):
        e=heads[j+1]if j+1<len(heads)else end
        verse=[(i+1,lines[i])for i in range(h+1,e)if lines[i].startswith('          ')and not re.match(r'^\s*(?:[IVXL]+\.|\d+\.)',lines[i])]
        out.append((j+1,verse))
    assert len(out)>600
    return out

def supported(rows,node=NODE,shape=SHAPES['A4']):
    """Prune only rows proved to belong to no complete positional tuple."""
    if isinstance(node,int):
        ok={r['line']for r in rows if len(r['text'])>=max(shape[node],OPEN[node]+1)}
        return len(ok),{node:ok}
    f,children=node;groups=collections.defaultdict(list);total=0;support=collections.defaultdict(set)
    for r in rows:
        if len(r['text'])>f:groups[r['text'][:f]].append(r)
    for group in groups.values():
        branches=collections.defaultdict(list)
        for r in group:branches[r['text'][f]].append(r)
        chars=list(branches)
        child={(k,c):supported(branches[c],ch,shape)for k,ch in enumerate(children)for c in chars}
        allowed=set()
        for assignment in itertools.permutations(chars,len(children)):
            n=math.prod(child[k,c][0]for k,c in enumerate(assignment))
            total+=n
            if n:allowed.update(enumerate(assignment))
        for k,c in allowed:
            for b,lines in child[k,c][1].items():support[b].update(lines)
    return total,dict(support)

def tuples(rows,shape=SHAPES['A4'],increasing=False):
    n,support=supported(rows,shape=shape)
    if not n:return
    lookup={r['line']:r for r in rows}
    domains=[frozenset(support.get(b,set()))for b in range(9)]
    compat={}
    def next_domain(b,c,row):
        f=next(f for i,j,f in TREE if(i,j)==(b,c));sig=(c,f,row['text'][:f+1])
        if sig not in compat:
            compat[sig]=frozenset(i for i in domains[c]if lookup[i]['text'][:f]==row['text'][:f]and lookup[i]['text'][f]!=row['text'][f])
        return compat[sig]
    def grow(b,ds,chosen):
        if b==9:yield chosen;return
        for line in sorted(ds[b]):
            if increasing and chosen and line<=chosen[-1]:continue
            nd=ds.copy();ok=True
            for c in range(b+1,9):
                nd[c]=ds[c]&next_domain(b,c,lookup[line])
                if increasing:nd[c]=frozenset(i for i in nd[c]if i>line)
                if not nd[c]:ok=False;break
            if ok:yield from grow(b+1,nd,chosen+[line])
    yield from grow(0,domains,[])

def census(rows,shape=SHAPES['A4']):
    total=all_count(rows,shape=shape);same=0;ascending=0
    for runo in sorted({r['runo']for r in rows}):
        rs=[r for r in rows if r['runo']==runo];v=all_count(rs,shape=shape);same+=v
        if v:ascending+=sum(1 for _ in tuples(rs,shape,True))
    return dict(A=ascending,B=same-ascending,C=total-same,total=total,bits={k:(math.log2(v)if v else None)for k,v in [('A',ascending),('B',same-ascending),('C',total-same),('total',total)]})

def prefix(rows,cap,shape=SHAPES['A4']):
    stats=census(rows,shape);lookup={r['line']:r for r in rows};entries=[];seen=set();visited=0
    if not stats['total']:return entries,stats,visited
    def tier(t):
        if t in ['A','B']:
            # Merge positional generators to retain global lexicographic order.
            import heapq
            gens=[]
            for r in sorted({r['runo']for r in rows}):
                rr=[x for x in rows if x['runo']==r]
                if all_count(rr,shape=shape):gens.append(tuples(rr,shape,t=='A'))
            for ls in heapq.merge(*gens):
                if t=='B'and ls==sorted(ls):continue
                yield ls
        else:
            for ls in tuples(rows,shape):
                if len({lookup[i]['runo']for i in ls})>1:yield ls
    for t in ['A','B','C']:
        if not stats[t]:continue
        for ls in tier(t):
            visited+=1;strings=[lookup[i]['text'][:n]for i,n in zip(ls,shape)];sig=tuple(strings)
            if sig in seen:continue
            seen.add(sig)
            entry=dict(id=f'{t}:{":".join(map(str,ls))}',tier=t,lines=ls,runos=[lookup[i]['runo']for i in ls],prefixes=strings)
            entries.append(entry)
            if len(entries)>=cap:return entries,stats,visited
    return entries,stats,visited

def finish_menu():
    clock('stage1_menu_before');out=[]
    for j,lang,A in [(0,'fi',30),(1,'en',27)]:
        rows=read(G/f'windows_{lang}_{A}.json');real,stats,visited=prefix(rows,1000)
        bid=7078 if lang=='fi'else 19;dp=fetch(bid);dr,da=windows(decoy_segments(dp,lang),A)
        write(G/f'decoy_windows_{lang}_{A}.json',dr)
        dc=census(dr);decoy,dstats,dvisited=prefix(dr,math.ceil(len(real)/10))if real else([],dc,0)
        write(G/f'menu_{lang}_{A}.json',dict(real=real,decoy=decoy))
        write(G/f'decoy_segments_{lang}_{A}.json',da)
        item=dict(arm=f'{lang}_A{A}',A=A,language=lang,counts=stats,decoy_counts=dc,real_entries=len(real),decoy_entries=len(decoy),required_decoys=math.ceil(len(real)/10),real_positional_visits=visited,decoy_positional_visits=dvisited,menu_sha256=sha(G/f'menu_{lang}_{A}.json'),decoy_book=dict(book=bid,url=f'https://www.gutenberg.org/ebooks/{bid}',raw_sha256=sha(dp)),decoy_segments=dict(count=len(da),characters=sum(x['characters']for x in da),inventory_sha256=sha(G/f'decoy_segments_{lang}_{A}.json')),label='READY'if real and len(decoy)>=math.ceil(len(real)/10)else'TREE_INCOMPATIBLE'if not real else'DECOY_SHORTAGE')
        out.append(item);print(canon({k:v for k,v in item.items()if k!='decoy_segments'}),flush=True)
    # The fallback keeps original positional tuples, and cannot resurrect a
    # source whose less restrictive 188-letter tree has no tuple.
    fr=read(G/'windows_fi_30.json');fallback_shape=[max(a,b)for a,b in zip(SHAPES['A4'],SHAPES['A1'])]
    fallback=census(fr,fallback_shape)
    write(R/'MENU1000.json',dict(arms=out,fallback_A1_A30=dict(counts=fallback,label='TREE_INCOMPATIBLE'if not fallback['total']else'ELIGIBLE'),rule_sha256=sha(R/'MENU_RULE1000.md'),eye_access=False))
    clock('stage1_menu_checkpoint')

# Nodes are (shared-prefix length, children), leaves are body indices.
NODE=(2,[(24,[0,1,2]),(5,[3,(9,[4,(20,[6,7,8])]),5])])

def all_count(rows,node=NODE,shape=SHAPES['A4']):
    if isinstance(node,int):return sum(len(r['text'])>=max(shape[node],OPEN[node]+1)for r in rows)
    f,children=node;by_prefix=collections.defaultdict(list)
    for r in rows:
        if len(r['text'])>f:by_prefix[r['text'][:f]].append(r)
    total=0
    for rs in by_prefix.values():
        branches=collections.defaultdict(list)
        for r in rs:branches[r['text'][f]].append(r)
        weights=[[all_count(v,ch,shape)for v in branches.values()]for ch in children]
        # Injective assignment of next letters to distinct child subtrees.
        if len(children)==2:
            a,b=weights;total+=sum(a)*sum(b)-sum(x*y for x,y in zip(a,b))
        elif all(isinstance(ch,int)for ch in children):
            ws=weights[0];e1=e2=e3=0
            for w in ws:e3+=e2*w;e2+=e1*w;e1+=w
            total+=6*e3
        else:
            # Children leaf3, complex9, leaf5. Their candidate counts agree.
            a,b,c=weights;sa=sum(a)
            total+=sum(bi*((sa-ai)**2-(sum(x*x for x in a)-ai*ai))for ai,bi in zip(a,b))
    return total

def viable(rows):
    diagnostics=[]
    for f,k in [(24,3),(20,3),(9,2),(5,3),(2,2)]:
        groups=collections.defaultdict(set)
        for r in rows:
            if len(r['text'])>f:groups[r['text'][:f]].add(r['text'][f])
        good={p:sorted(v)for p,v in groups.items()if len(v)>=k}
        diagnostics.append(dict(prefix=f,required_next_letters=k,qualifying_prefixes=len(good),examples=list(good.items())[:5]))
    return diagnostics

def main():
    clock('stage1_enumeration_before')
    assert (R/'MENU_RULE1000.md').exists()
    audit=[]
    for lang,path in [('fi',ROOT/'data/reference_texts/kalevala_finnish_pg7000.txt'),('en',ROOT/'data/reference_texts/kalevala_english_pg5186.txt')]:
        for A in [30,27]:
            rows,segs=windows(kalevala_segments(path,lang),A)
            write(G/f'windows_{lang}_{A}.json',rows)
            d=viable(rows);n=all_count(rows)
            same=sum(all_count([r for r in rows if r['runo']==k])for k in range(1,51))
            item=dict(language=lang,A=A,line_windows=len(rows),total_tuples=n,same_runo=same,multiple_runo=n-same,necessary_subtrees=d,segments=segs)
            audit.append(item);print(canon({k:v for k,v in item.items()if k!='segments'}),flush=True)
    write(R/'ENUM_DIAGNOSTIC1000.json',dict(rows=audit,rule_sha256=sha(R/'MENU_RULE1000.md')))
    clock('stage1_enumeration_diagnostic_checkpoint')
if __name__=='__main__':finish_menu()if'--finish'in sys.argv else main()
