"""Finite conditional ending controls. Deduplicate identical partitions."""
import itertools,subprocess,io,time,json
from collections import Counter
from compact import layouts,packet
from signs import C,base,OUT
from padding import choices
from selection import choose


def permutations(w):
    return sorted(set(''.join(z) for z in itertools.permutations(w)))


def compatible(row,x):
    _,t,pos,m = row
    bank = {c:choices(t,pos,x,c) for c in dict.fromkeys(t)}
    return choose(bank,list(bank)) is not None


def main():
    start = time.monotonic()
    xs = base.inputs()
    # All placements of a successful full pattern must have appeared
    # among the training hits leaving one slot per unmarked ending letter.
    allowed = set()
    for k,t,pos,m,stages in json.loads((OUT/'padding.json').read_text()):
        for p,(tag,path) in enumerate(stages[0]):
            if tag=='yes':
                allowed.add((k,t[:m],tuple(pos[:m]),p))
    partition,groups = {},{}
    counts = [0,0]
    for j,c in enumerate(C):
        words = c.split()
        cases = []
        for perm in itertools.product(*(permutations(w) for w in words)):
            hits = set()
            for row in layouts(dict(zip(words,perm))):
                k,t,pos,m = row
                if k[-2]!=str(j):
                    continue
                counts[j]+=1
                for p in range(9):
                    if (k,t[:m],tuple(pos[:m]),p) not in allowed:
                        continue
                    ident = p,tuple(base.code(t)),tuple(pos)
                    if ident not in partition:
                        partition[ident]=(len(partition)+1,row)
                    q = partition[ident][0]
                    hits.add((q,p==4 and t[:m]=='SEeKTHEeNDTELEPORT'))
            cases.append((perm,sorted(hits)))
        groups[c]=cases
    buf = io.StringIO()
    for (p,_,_),(q,row) in partition.items():
        packet(buf,q,[xs[p]],[row])
    print(counts,len(partition),time.monotonic()-start,flush=True)
    raw = subprocess.check_output(['generated/work_W601/compact'],input=buf.getvalue(),text=True)
    results = {}
    for line in raw.splitlines():
        q,n,h,span,gap = map(int,line.split())
        assert n==1
        results[q]=(h,span,gap)
    checks = Counter()
    for (p,_,_),(q,row) in partition.items():
        h,span,gap = results[q]
        if h or q%101==1:
            assert compatible(row,xs[p])==bool(h)
            checks[h]+=1
    reports = {}
    for name,cases in groups.items():
        table = Counter()
        actual = None
        for perm,links in cases:
            anyhit = any(results[q][0] for q,_ in links)
            e3 = any(results[q][0] and local for q,local in links)
            strong = any(results[q][1]<=130 for q,_ in links)
            tight = any(results[q][2]<=15 for q,_ in links)
            key = ''.join(str(int(v)) for v in [anyhit,e3,strong,tight])
            table[key]+=1
            if ' '.join(perm)==name:
                actual = key
        reports[name]=[actual,table]
    print(reports,checks,time.monotonic()-start)
    (OUT/'rewards.json').write_text(json.dumps(dict(menu=counts,partitions=len(partition),checks=checks,reports=reports)))


if __name__=='__main__':
    main()
