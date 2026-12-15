"""Last-letter constraint for a shared core starting with a space."""
from collections import Counter, defaultdict
from itertools import permutations, product
from fractions import Fraction
from math import perm
from local825 import OUT
from packets import Case, book, insert, SEED
from eyes import links, pattern
from data815 import L, CORE, EDGES, CELLS, model, physical, stream
from search import direct_pair, table, extract
from charts import minimum
from coincident import feasible
from screen import save
from run import Timer

CUTS = (-1,5,5,5)
KINDS = (-1,0,1,2)


def endings(b):
    roots = b.roots[5]
    cnt = Counter()
    mass = Fraction()
    by_prefix = defaultdict(set)
    for i in b.all[5].ids:
        by_prefix[b.lex.words[i][:4]].add(i)
    for i in roots.ids:
        pool = b.near[i]
        w = b.lex.words[i]
        wt = b.wt
        ids = [j for j in pool.ids if b.lex.words[j][:4]==w[:4]]
        assert set(ids)==by_prefix[w[:4]]-{i}
        for j in pool.ids:
            assert sum(x!=y for x,y in zip(w,b.lex.words[j]))==1
        cnt['eligible']+=1
        cnt['all_triples']+=perm(len(pool.ids),3)
        cnt['passing_triples']+=perm(len(ids),3)
        if len(ids)<3:
            continue
        cnt['eligible_ends']+=1
        cnt['tokens']+=wt[i]
        conditional = Fraction()
        for x,y,z in permutations(ids,3):
            conditional += Fraction(wt[x]*wt[y]*wt[z],
                    pool.mass*(pool.mass-wt[x])*(pool.mass-wt[x]-wt[y]))
        # Independent recursion deletes one neighbor at a time.
        def prob(opts,k):
            if k==0:
                return Fraction(1)
            den = sum(wt[j] for j in opts)
            return sum(Fraction(wt[j],den)*prob(opts-{j},k-1) for j in opts if j in ids)
        assert conditional==prob(set(pool.ids),3)
        mass += Fraction(wt[i],roots.mass)*conditional
    cnt['families'] = sum(len(v)>=4 for v in by_prefix.values())
    assert cnt['passing_triples']==sum(perm(len(v),4) for v in by_prefix.values())
    return dict(counts=cnt,fraction=str(mass),probability=float(mass))


def test(rows):
    details = []
    for i,j in EDGES:
        a,b = rows[i],rows[j]
        ok = pattern(a[:5])==pattern(b[:5]) and pattern(a[6:])==pattern(b[6:])
        conflict = (a[5],b[5]) in zip(a[:5],b[:5])
        cost = minimum(set(zip(a[:5],b[:5])),set(zip(a[6:],b[6:]))) if ok else None
        status = 0 if not ok or conflict else (1 if cost>2 else 2)
        assert status==direct_pair(a,b,5,-1)
        for alt in (0,1):
            assert table(a,b,alt)[6*(len(a)+1)]==status
        details.append(dict(pair=[i,j],intact=ok,conflict=conflict,cost=cost,status=status))
    joint = feasible(rows,CUTS,KINDS)
    passes = all(r['status']==2 for r in details)
    assert not joint or passes
    return dict(pairs=details,joint=joint,all_pairs=passes)


def run():
    t = Timer()
    vocab = {lang:endings(book(lang)) for lang in ('EN','FI')}
    controls = {}
    loc = tuple((p,c-6) for p,c in CORE)
    for lang,act in CELLS:
        counts = Counter()
        b = book(lang)
        legal = [i for i in b.roots[5].ids if sum(
            b.lex.words[j][:4]==b.lex.words[i][:4] for j in b.near[i].ids)>=3]
        for i in range(50):
            case = Case(lang,act,i,f'{SEED}/endings')
            rng = stream(*case.args,'letters')
            # If unsupported, use artificial endings as a positive map check only.
            s = bytes([case.K-1])
            if legal:
                root = rng.choice(legal)
                close = [j for j in b.near[root].ids if b.lex.words[j][:4]==b.lex.words[root][:4]]
                alts = [b.lex.words[j] for j in [root]+rng.sample(close,3)]
            else:
                alts = [case.template[5:9]+bytes([x])+s for x in rng.sample(range(case.K-1),4)]
            segs = [s+r[:5]+w+case.template[11:38] for r,w in zip(case.segs['related'],alts)]
            tx = insert(case.base,segs)
            ct = physical(tx,case.key)
            assert ct==model.encode(tx,case.key)
            obs = test(extract(ct,loc,34))
            assert obs['all_pairs'] and obs['joint'] is not None
            counts.update(n=1,dictionary=bool(legal),three=len(set(links(ct)))>=3)
        controls[lang+str(act)] = counts
    sig = links(L.EYES)
    choices = []
    for pos in product(range(5),repeat=3):
        # Distinct spellings under one substitution from E3. At every
        # shared change site the replacement letters must be different.
        col = (0,*(r+1 if j==4 else 0 for r,j in enumerate(pos)))
        if all(col[i]!=col[j] or sig[i]==sig[j] for i,j in EDGES):
            choices.append(pos)
    assert choices==[(4,4,4)]
    result = test(extract(L.EYES,loc,34))
    save('endings',dict(vocab=vocab,positions=choices,starts=loc,eye=result,
                        controls=controls,timing=t.end()))
    print(vocab,controls,result,t.end())


if __name__=='__main__':
    run()
