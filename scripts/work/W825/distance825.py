"""Fresh matched Hamming distances on the nearer word ending at -1."""
from collections import Counter
from local825 import OUT
from data815 import CELLS, stream
from search import cap
from run import Timer
from packets import SEED, Case, Pool, book
from screen import save
from cross import diagnose, fields
from audit import exact

N = 1000
ARMS = (2,3,4,5,'free','shared')
SECTION = f'{SEED}/distance'


def pools(b):
    labels = b.lex.labels
    choices = {}
    counts = Counter()
    for r in b.roots[5].ids:
        word = labels[r]
        lists = {k:[] for k in ARMS[:-1]}
        for z in b.all[5].ids:
            target = labels[z]
            if target[-1]==word[-1]:
                continue
            lists['free'].append(z)
            d = sum(x!=y for x,y in zip(word,target))
            if d>1:
                lists[d].append(z)
        for k,lst in lists.items():
            counts[k]+=len(lst)>=3
        if min(map(len,lists.values()))>=3:
            choices[r] = {k:Pool(v,b.wt) for k,v in lists.items()}
    roots = Pool(sorted(choices),b.wt)
    return roots,choices,dict(available=counts,common=len(roots.ids),mass=roots.mass)


def samples(case,roots,choices,check):
    r = roots.draw(stream(*case.args,'conditioned'))
    b = case.b
    space = bytes([case.K-1])
    for arm in ARMS:
        if arm=='shared':
            ids = [r]*4
        else:
            pool = choices[r][arm]
            rng = stream(*case.args,'distance',arm)
            ids = []
            for _ in range(3):
                ids.append(pool.draw(rng,ids))
            if check:
                g = stream(*case.args,'distance',arm)
                options = [z for z in b.all[5].ids for _ in range(b.wt[z])
                          if b.lex.labels[z][-1]!=b.lex.labels[r][-1] and
                          (arm=='free' or sum(x!=y for x,y in zip(b.lex.labels[r],b.lex.labels[z]))==arm)]
                for z in ids:
                    assert g.choice(options)==z
                    options = [i for i in options if i!=z]
            ids.insert(0,r)
        segs = [space+x[:5]+b.lex.words[z]+x[11:38] for x,z in zip(case.segs['related'],ids)]
        ds = [sum(x!=y for x,y in zip(segs[0][6:11],s[6:11])) for s in segs[1:]]
        assert (arm=='shared')==all(s[10]==segs[0][10] for s in segs)
        assert arm=='free' or ds==[0 if arm=='shared' else arm]*3
        assert arm=='shared' or len(set(ids))==4
        yield arm,segs,ds


def run():
    t = Timer()
    cells = {}
    support = {}
    for lang in ('EN','FI'):
        roots,choices,support[lang] = pools(book(lang))
        print(lang,support[lang],flush=True)
        if not roots.mass:
            continue
        for act in (50,100):
            label = lang+str(act)
            stats = {k:Counter() for k in ARMS}
            flags = []
            pairs,counts = Counter(),Counter()
            for i in range(N):
                case = Case(lang,act,i,SECTION)
                bits = []
                outcomes = {}
                for k,segs,ds in samples(case,roots,choices,i<25):
                    d = diagnose(case,segs,i)
                    stats[k].update(d)
                    outcomes[k] = d['hard']
                    bits.append(sum((1<<j)*d[f] for j,f in enumerate(fields)))
                    if k=='free':
                        counts.update(ds)
                pairs[str(int(outcomes[2]))+str(int(outcomes['free']))]+=1
                flags.append(bits)
                if (i+1)%200==0:
                    print(label,i+1,[v['hard'] for v in stats.values()],t.end(),flush=True)
            test = exact(pairs['10'],pairs['01'])
            ok = stats['shared']['hard']<=20
            low = stats[2]['hard']<=20 and stats['free']['hard']>=100 and ok and test['passes']
            cells[label] = dict(stats=stats,pairs=pairs,test=test,low=low,
                        high=stats[2]['hard']>=100 and ok,free_distances=counts,flags=flags)
            save('distance',dict(fields=fields,arms=ARMS,support=support,cells=cells,timing=t.end()))


if __name__=='__main__':
    cap()
    run()
