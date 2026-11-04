"""Separate arithmetic census: terminal triples, then bottom-up weighted joins."""
from m72_1002_common import *

def census(rows,shape=SHAPES['A4']):
    texts=[r['text']for r in rows]
    left=collections.Counter();middle=collections.Counter();right=collections.Counter()
    def triple(length,minlen):
        groups=collections.defaultdict(collections.Counter)
        for text in texts:
            if len(text)>=minlen:groups[text[:length]][text[length]]+=1
        out={}
        for prefix,cs in groups.items():
            n=sum(cs.values());out[prefix]=n**3-3*n*sum(v*v for v in cs.values())+2*sum(v**3 for v in cs.values())
        return {p:n for p,n in out.items()if n}
    triples24=triple(24,max(shape[0],25));triples20=triple(20,max(shape[6],21))
    for p,n in triples24.items():left[p[:3]]+=n
    c10=collections.Counter(t[:10]for t in texts if len(t)>=max(shape[4],10))
    c9=collections.Counter()
    for p,n in c10.items():c9[p[:9]]+=n
    for p,n in triples20.items():
        choices=c9[p[:9]]-c10[p[:10]]
        if choices:middle[p[:6]]+=n*choices
    c6=collections.Counter(t[:6]for t in texts if len(t)>=max(shape[3],6));c5=collections.Counter();squares=collections.Counter()
    for p,n in c6.items():c5[p[:5]]+=n;squares[p[:5]]+=n*n
    for p,n in middle.items():
        a=c6[p];s=c5[p[:5]]-a;choices=s*s-(squares[p[:5]]-a*a)
        if choices:right[p[:3]]+=n*choices
    right2=collections.Counter()
    for p,n in right.items():right2[p[:2]]+=n
    total=sum(n*(right2[p[:2]]-right[p])for p,n in left.items())
    return dict(total=total,triples24=triples24,triples20=triples20,left=dict(left),middle=dict(middle),right=dict(right),obstruction='No admitted 9-fork E3/E4 continuation under any required20-fork triple'if not middle else'No admitted5-fork W2/W3 siblings around the9/20 subtree'if not right else'No distinct2-fork E1/W2 child branches with the same2-letter root'if not total else None)

def main():
    clock('tree_recount_before');out=[]
    for lang,A,kind in [('fi',30,'real'),('en',27,'real'),('fi',27,'audit'),('en',30,'audit'),('fi',30,'decoy'),('en',27,'decoy')]:
        p=G/(f'decoy_windows_{lang}_{A}.json'if kind=='decoy'else f'windows_{lang}_{A}.json');rows=read(p)
        x=census(rows);same=sum(census([r for r in rows if r['runo']==k])['total']for k in sorted({r['runo']for r in rows}))
        x.update(language=lang,A=A,kind=kind,same_runo=same)
        out.append(x);print(lang,A,kind,x['total'],same,x['obstruction'],flush=True)
    m=read(R/'MENU1000.json')
    for arm in m['arms']:
        for kind in ['real','decoy']:
            x=next(x for x in out if x['language']==arm['language']and x['A']==arm['A']and x['kind']==kind)
            assert x['total']==arm['counts'if kind=='real'else'decoy_counts']['total']
            assert x['same_runo']==0 # proves both ordered and arbitrary single-runo tiers empty
    for arm in m['arms']:
        menu=read(G/f'menu_{arm["language"]}_{arm["A"]}.json');lookup={r['line']:r for r in read(G/f'windows_{arm["language"]}_{arm["A"]}.json')}
        lines=[]
        for e in menu['real']:
            assert e['prefixes']==[lookup[i]['text'][:n]for i,n in zip(e['lines'],SHAPES['A4'])]
            for i,j,f in TREE:assert e['prefixes'][i][:f]==e['prefixes'][j][:f]and e['prefixes'][i][f]!=e['prefixes'][j][f]
            assert len(set(e['lines']))==9;lines.append(e['lines'])
        assert lines==sorted(lines)
        assert len({tuple(e['prefixes'])for e in menu['real']})==len(menu['real'])
    write(R/'TREE_RECOUNT1000.json',dict(passed=True,rows=out,independent_algorithm='terminal triple inclusion-exclusion; 9,5,2 prefix weighted joins; independent of production recursion',menus_checked=True))
    clock('tree_recount_checkpoint',passed=True)
if __name__=='__main__':main()
