"""Audit whether the word completions actually diverge and the split-anchor multiplicities."""
from source import *
from replay import read,csv_rows,check,flag
from lexicon import candidate,join
from itertools import product

def main():
    t0=time.perf_counter()
    _,_,d,_=roster()
    x=physical()[0]
    v=defaultdict(list)
    for z in sorted({s for _,a in d.values() for s in a}):v[len(z)].append(z)
    coords=json.loads((OUT/'lexicon.json').read_text())['examples']
    held={''.join(a) for chapter in read(True) for i,a in chapter}
    legalWords={s for chapter in read(True) for i,a in chapter for s in a}
    out=[];distinct=set()
    for (i,p,q,whole,a,s,t,b,u,z),_,_,n,_ in coords:
        if not n:continue
        assert i==1857 and p==12 and q==0 and s==u==0
        w=''.join(d[i][1])
        prefix=w[:p]
        left=candidate(w,p,q,a,s,t,x,v)
        right=candidate(w,p,q,b,u,z,x,v)
        accepted={(g,h) for g,h,_,_ in join(left,right)}
        assert len(accepted)==n
        # Independently trim a trie branch at the first pair conflict.
        root={}
        for word in sorted(legalWords):
            node=root
            for c in word:node=node.setdefault(c,{})
            node['']=True
        found=set()
        def visit(node,part,text,ranks,panel,previous):
            for c,child in node.items():
                if not c:
                    if previous is None:visit(root,'',text+flag(prefix+part),ranks+x[panel][:p+len(part)],b,part)
                    elif part!=previous:found.add((previous,part))
                    continue
                new=part+c
                letters=text+flag(prefix+new)
                data=ranks+x[panel][:p+len(new)]
                if check(letters,data)==len(letters):visit(child,new,text,ranks,panel,previous)
        visit(root,'','',b'',a,None)
        assert accepted==found
        distinct.update(found)
        out.append([a,b,len(found)])
    sizes=Counter((len(g),len(h)) for g,h in distinct)
    contrast=sum(not (g.startswith(h) or h.startswith(g)) for g,h in distinct)
    tokens={z for pair in distinct for z in pair}
    raw=csv_rows()
    R=defaultdict(set)
    for i,p,t in [(1464,8,39),(2680,7,35)]:
        for j,s in [(i,1),(i+1,t)]:
            for c,z in zip(''.join(d[j][1]),raw[p][s:]):R[c].add(z)
    assert sum(map(len,R.values()))==len(set.union(*R.values()))
    report=dict(counts=out,types=len(tokens),ordered=len(distinct),sizes=[[a,b,n] for (a,b),n in sorted(sizes.items())],
        diverge=contrast,deleted=w[p:] in tokens,book=sum(prefix+c in held for c in tokens),
        split={c:len(s) for c,s in sorted(R.items())},seconds=time.perf_counter()-t0)
    print(report,flush=True)
    save('divergence',report)
if __name__=='__main__':main()
