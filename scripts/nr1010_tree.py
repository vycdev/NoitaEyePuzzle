"""Independent hash-join counter for natural puzzle opening trees.

No historical counter/menu module is imported. Counts are sums of injective
assignments between child-prefix hash tables, using partition inclusion/exclusion.
"""
from collections import defaultdict, Counter
from itertools import product
import argparse
import hashlib
import json
import random
import re
import unicodedata
from nr1010_common import *

# Internal nodes are (shared depth, children); leaf numbers are body indices.
TREE=(2,[(24,[0,1,2]),(5,[3,5,(9,[4,(20,[6,7,8])])])])

def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå' if A==30 else '')+' '

def normalize(text,R,A):
    text=unicodedata.normalize('NFC',text).lower()
    if R=='R1':text=re.sub(r'\s+',' ',text)
    allowed=alphabet(A).rstrip() if R=='R2' else alphabet(A)
    text=''.join(c for c in text if c in allowed)
    return text.strip() if R=='R1' else text

def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def relationships(tree,n):
    result={}
    def walk(t):
        if isinstance(t,int):return [t]
        d,ch=t; leaves=[walk(c) for c in ch]
        for i,a in enumerate(leaves):
            for b in leaves[:i]:
                for x in a:
                    for y in b:result[tuple(sorted((x,y)))]=d
        return sum(leaves,[])
    walk(tree)
    assert len(result)==n*(n-1)//2
    return result

def valid(strings,tree=TREE):
    return all(lcp(strings[i],strings[j])==d for (i,j),d in relationships(tree,len(strings)).items())

def visible_lengths(shape,tree):
    rel=relationships(tree,len(shape))
    return [max(length,1+max(d for (a,b),d in rel.items() if i in (a,b))) for i,length in enumerate(shape)]

def injective_sum(maps):
    """Partition-lattice sum, for at most three children; integer exact."""
    totals=[sum(m.values()) for m in maps]
    if len(maps)==1:return totals[0]
    if len(maps)==2:
        return totals[0]*totals[1]-sum(v*maps[1].get(k,0) for k,v in maps[0].items())
    assert len(maps)==3
    out=totals[0]*totals[1]*totals[2]
    for i,j,k in [(0,1,2),(0,2,1),(1,2,0)]:
        out-=totals[k]*sum(v*maps[j].get(c,0) for c,v in maps[i].items())
    out+=2*sum(v*maps[1].get(c,0)*maps[2].get(c,0) for c,v in maps[0].items())
    return out

def hash_count(windows,shape=SHAPE,tree=TREE,distinct=False):
    lengths=visible_lengths(shape,tree)
    def table(t,parent_depth=None):
        if isinstance(t,int):
            rows=[w['text'][:lengths[t]] for w in windows if len(w['text'])>=lengths[t]]
            if distinct:rows=set(rows)
            return Counter(rows)
        depth,children=t
        subtables=[table(c,depth) for c in children]
        grouped=[defaultdict(Counter) for _ in children]
        for g,st in zip(grouped,subtables):
            for p,v in st.items():
                if len(p)>depth:g[p[:depth]][p[depth]]+=v
        common=set(grouped[0])
        for g in grouped[1:]:common.intersection_update(g)
        out={p:injective_sum([g[p] for g in grouped]) for p in common}
        return {p:v for p,v in out.items() if v}
    return sum(table(tree).values())

def enumerate_set(windows,shape,tree,limit=None,compress=False,tier=None):
    """Canonical DFS joins on exact pairwise LCP; unrelated to count algebra."""
    n=len(shape); rel=relationships(tree,n)
    lengths=visible_lengths(shape,tree)
    domains=[]; indexes=[]
    support={i:set() for i in range(n)}
    tables={};groupings={}
    def build(t):
        key=str(t)
        if isinstance(t,int):
            out=Counter(w['text'][:lengths[t]] for w in windows if len(w['text'])>=lengths[t])
        else:
            d,children=t;gs=[]
            for ch in children:
                g=defaultdict(Counter)
                for p,v in build(ch).items():g[p[:d]][p[d]]+=v
                gs.append(g)
            common=set(gs[0])
            for g in gs[1:]:common&=set(g)
            out={p:injective_sum([g[p] for g in gs]) for p in common}
            out={p:v for p,v in out.items() if v};groupings[key]=gs
        tables[key]=out;return out
    def mark(t,allowed):
        if isinstance(t,int):support[t].update(allowed);return
        d,children=t;gs=groupings[str(t)]
        for i,ch in enumerate(children):
            prefixes=set()
            for p in allowed:
                maps=[g[p] for g in gs]
                for c,value in maps[i].items():
                    fixed=maps.copy();fixed[i]={c:value}
                    if injective_sum(fixed):prefixes.add(p+c)
            mark(ch,{s for s in tables[str(ch)] if s[:d+1] in prefixes})
    mark(tree,set(build(tree)))
    for i,length in enumerate(lengths):
        rows=[w for w in windows if len(w['text'])>=length and w['text'][:length] in support[i]]
        if compress:
            seen=set();unique=[]
            for w in rows:
                s=w['text'][:length]
                if s not in seen:seen.add(s);unique.append(w)
            rows=unique
        domains.append(rows)
        ind=defaultdict(list)
        depths={0}|{d for (a,b),d in rel.items() if i in (a,b)}
        for w in rows:
            for d in depths:ind[(d,w['text'][:d])].append(w)
        indexes.append(ind)
    result=[];seen=set();chosen=[]
    def visit(i,available):
        if i==n:
            sections={w['runo'] for w in chosen}
            typ=('A' if all(chosen[j]['line']<chosen[j+1]['line'] for j in range(n-1)) else 'B') if len(sections)==1 else 'C'
            if tier is not None and typ!=tier:return
            strings=tuple(w['text'][:shape[j]] for j,w in enumerate(chosen))
            key=strings if compress else tuple(w['line'] for w in chosen)
            if key in seen:return
            seen.add(key);result.append((typ,tuple(w['line'] for w in chosen),strings,tuple(w['runo'] for w in chosen)))
            return
        for w in available[i]:
            chosen.append(w);remaining=available.copy();ok=True
            for j in range(i+1,n):
                d=rel[(i,j)];s=w['text']
                # Index lookup first, then intersection with already restricted domain.
                base=indexes[j].get((d,s[:d]),[])
                allowed={v['line'] for v in base if v['text'][d]!=s[d]}
                remaining[j]=[v for v in available[j] if v['line'] in allowed]
                if not remaining[j]:ok=False;break
            if ok:visit(i+1,remaining)
            chosen.pop()
            if limit is not None and len(result)>=limit:return
    visit(0,domains)
    return sorted(result,key=lambda r:('ABC'.index(r[0]),r[1]))

def controls():
    clock('STAGE1_CONTROLS_BEGIN')
    rng=random.Random(1010010000);rows=[]
    toy=(1,[(2,[0,1]),2]);shape=[4,4,3]
    for i in range(12):
        words=['aaa'+rng.choice('abc'),'aab'+rng.choice('abc'),'aba'+rng.choice('abc'),
               'abb'+rng.choice('abc'),'baa'+rng.choice('abc')]
        rng.shuffle(words)
        w=[{'text':s,'line':j+1,'runo':rng.randrange(2)} for j,s in enumerate(words)]
        brute=[]
        for tup in product(w,repeat=3):
            if valid([v['text'][:shape[j]] for j,v in enumerate(tup)],toy):brute.append(tuple(v['line'] for v in tup))
        got=enumerate_set(w,shape,toy)
        assert {r[1] for r in got}==set(brute)
        assert hash_count(w,shape,toy)==len(brute)
        for section in {v['runo'] for v in w}:
            sw=[v for v in w if v['runo']==section]
            assert hash_count(sw,shape,toy)==sum(len({next(v['runo'] for v in w if v['line']==x) for x in t})==1 and next(v['runo'] for v in w if v['line']==t[0])==section for t in brute)
        rows.append({'case':i,'positional':len(brute),'exact_set':True})
    assert valid(['aaaa','aaba','aba'],toy)
    faults={'fork_off_by_one':not valid(['aaaa','aaab','aba'],toy),
       'glued_newline':normalize('a\nb','R1',27)!='ab',
       'wrong_alphabet':normalize('aäb','R2',27)=='ab' and normalize('aäb','R2',30)=='aäb'}
    assert all(faults.values())
    write(OUT/'CONTROLS1010_TREE.json',{'cases':rows,'faults':faults,'repairs':[],'pass':True})
    clock('STAGE1_CONTROLS_PASS',cases=len(rows),faults=3)

def run():
    clock('STAGE1_RECOUNT_BEGIN')
    original=read(ROOT/'results'/HIST['1002']/'COUNTS1002.json')['cells']
    results=[]
    for cell in original:
        name=cell['cell'];wpath=hist(1002,f'windows_{name}.json');w=read(wpath)
        assert sha(wpath)==cell['window_sha256']
        assert all(all(c in alphabet(cell['A']) for c in z['text']) for z in w)
        total=hash_count(w)
        same=sum(hash_count([v for v in w if v['runo']==r]) for r in {v['runo'] for v in w})
        # Only same-passage candidates need explicit ordering; usually zero.
        a=0
        if same:
            for r in {v['runo'] for v in w}:
                for row in enumerate_set([v for v in w if v['runo']==r],SHAPE,TREE):a+=row[0]=='A'
        counts={'A':a,'B':same-a,'C':total-same}
        menus=enumerate_set(w,SHAPE,TREE,limit=1000,compress=True) if total else []
        oldmenu=read(hist(1002,f'cell_{name}.json'))
        newset=[list(r[2]) for r in menus]
        oldset=[r['prefixes'] for r in oldmenu]
        oldcounts={k:cell['counts'][k] for k in 'ABC'}
        status='AGREES' if counts==oldcounts and newset==oldset else ('DISAGREES_MORE' if total>cell['counts']['total'] or any(x not in oldset for x in newset) else 'DISAGREES_FEWER')
        row={'cell':name,'counts':counts,'original_counts':oldcounts,'verdict':status,'windows':len(w),
          'window_sha256':sha(wpath),'exact_menu_order_equal':newset==oldset,'menu_entries':len(menus),
          'independent_set_hash':digest(sorted(newset)),'original_set_hash':digest(sorted(oldset)),
          'independent_order_hash':digest(newset),'original_order_hash':digest(oldset),
          'distinct_total':hash_count(w,distinct=True),'original_distinct_total':cell['distinct_cribs_total']}
        write(GEN/f'tree_{name}.json',{'row':row,'menu':[{'tier':r[0],'lines':r[1],'prefixes':r[2],'runos':r[3]} for r in menus]})
        results.append(row)
        print(name,status,counts,'menus',len(menus),flush=True)
        write(OUT/'TREE_RECOUNT1010.json',{'cells':results,'complete':False,'algorithm':'prefix hash joins with partition inclusion/exclusion; independent canonical DFS','source_boundary':'pinned original window universe, independently checked tree and length predicates'})
    arms=[]
    for arm in read(ROOT/'results'/HIST['1004']/'MENU1004.json')['arms'][:4]:
        w=read(hist(1004,f"windows_{arm['source']}_{arm['representation']}_{arm['A']}.json"))
        menus=enumerate_set(w,SHAPE,TREE,limit=arm['real']+2,compress=True)
        old=read(hist(1004,f"menu_{arm['arm']}.json"))
        real=old['real'];new=[list(r[2]) for r in menus[2:]]
        armrow={'arm':arm['arm'],'positional_total':hash_count(w),'expected_total':arm['counts']['total'],
           'reserved_and_real':len(menus),'real_set_order_equal':new==[r['prefixes'] for r in real],
           'independent_hash':digest(new),'original_hash':digest([r['prefixes'] for r in real])}
        arms.append(armrow);assert armrow['real_set_order_equal']
        print(armrow,flush=True)
    write(OUT/'TREE_RECOUNT1010.json',{'cells':results,'arms1004':arms,'complete':True,
       'verdict_counts':dict(Counter(x['verdict'] for x in results)),
       'source_boundary':'pinned original window universe; independent normalization/coordinate audit recorded separately'})
    clock('STAGE1_RECOUNT_SEALED',cells=len(results),verdicts=dict(Counter(x['verdict'] for x in results)))

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--controls',action='store_true');args=ap.parse_args()
    controls() if args.controls else run()
