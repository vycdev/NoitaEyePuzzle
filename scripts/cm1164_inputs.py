"""Frozen source plants and copy-preserving parent nulls for this puzzle."""
from cm1164_z83 import *
import copy
from cm1164_measure import independent_detect
defs(ROOT/'scripts/rt1065_controls.py',{'opening','lcp','plaintext'},globals())
COPIES=[(i,54+3*i,j,54+3*j,34) for i,j in itertools.combinations(range(3),2)]+[(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13
TREE=[(i,j,opening(i,j)) for i,j in itertools.combinations(range(9),2)]
defs(ROOT/'scripts/sd1151_common.py',{'union_geometry'},globals())
def pattern(seq):
    seen={};return [seen.setdefault(a,len(seen)) for a in seq]
def random_packet(seed,conditioned=False):
    rng=random.Random(seed)
    if not conditioned:return [[rng.randrange(83) for _ in range(n)] for n in L]
    cc,neq=union_geometry(copies=[]);nb=collections.defaultdict(set)
    for a,b in neq:nb[a].add(b);nb[b].add(a)
    for row in cc:
        for a,b in zip(row,row[1:]):nb[a].add(b);nb[b].add(a)
    vals={}
    for row in cc:
        for x in row:
            if x not in vals:
                banned={vals[y] for y in nb[x] if y in vals};vals[x]=rng.choice([g for g in range(83) if g not in banned])
    return [[vals[x] for x in row] for row in cc]
def parent_null(parent,seed):
    hits=independent_detect(parent);fixed=[set(range(max(opening(min(i,j),max(i,j)) for j in range(9) if j!=i)+1)) for i in range(9)]
    for i in (0,1):fixed[i].update(range(49))
    for h in hits:
        for b,s in ((h['i'],h['s']),(h['j'],h['u'])):fixed[b].update(range(max(0,s-1),min(len(parent[b]),s+h['n']+1)))
    runs=[]
    for i,row in enumerate(parent):
        p=0
        while p<len(row):
            if p in fixed[i]:p+=1;continue
            end=p+1
            while end<len(row) and end not in fixed[i]:end+=1
            if end-p>=5:runs.append((i,p,end))
            p=end
    rng=random.Random(seed);old=pattern(sum(parent,[]));rejections=collections.Counter()
    for trial in range(10000):
        ct=copy.deepcopy(parent)
        for b,s,t in runs:
            blocks=[parent[b][p:min(p+4,t)] for p in range(s,t,4)];rng.shuffle(blocks);ct[b][s:t]=sum(blocks,[])
        changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(ct,[])))
        reason='double' if any(a==b for row in ct for a,b in zip(row,row[1:])) else 'too_few_changes' if changes<30 else 'unchanged_or_rename' if pattern(sum(ct,[]))==old else None
        if reason:rejections[reason]+=1;continue
        checks=dict(lengths=list(map(len,ct))==L,histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(ct,parent)),fixed=all(ct[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),forks=all(lcp(ct[i],ct[j])==lcp(parent[i],parent[j]) for i,j in itertools.combinations(range(9),2)),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==[a==b for a,b in zip(parent[0][:49],parent[1][:49])],isomorphs=all(pattern(ct[h['i']][h['s']:h['t']])==pattern(ct[h['j']][h['u']:h['v']]) for h in hits),not_common_renaming=pattern(sum(ct,[]))!=old,no_doubles=True)
        assert all(checks.values())
        return dict(status='PASS',ciphertext=ct,certificate=dict(seed=seed,trial=trial,checks=checks,changes=changes,detected_windows=len(hits),runs=runs,rejections=dict(rejections),law='1084strict4cellblockshuffle on unlocked runs, original spans/borders and first49 locked; parent actualmask retained, no outcome-conditioned puzzle filtering.'))
    return dict(status='CAPPED',reason='Frozen10000constructiveattempts exhausted',seed=seed,rejections=dict(rejections),runs=runs)
def plants(stage):
    base=1164100000 if stage=='ladder' else 1164400000;nb=1164150000 if stage=='ladder' else 1164450000;count=2 if stage=='ladder' else 4
    books=read(R/'SOURCES1164.json')['books'];rows=[]
    for case in range(count):
        seed=base+case;book=books[(case+(0 if stage=='ladder' else 2))%len(books)];corpus=(ROOT/book['normalized']['path']).read_text()
        pt,windows=plaintext(seed,corpus);key=draw(seed);ct=emit(key,pt);verify(key,pt,ct)
        ap=G/f'answers/{stage}{case}.json';ip=G/f'inputs/{stage}{case}.json';write(ap,dict(key=key,plaintext=pt,windows=windows,seed=seed,book=book['book']));write(ip,dict(ciphertext=ct))
        null=parent_null(ct,nb+case);np=G/f'inputs/{stage}{case}_null.json';write(np,null)
        rows.append(dict(case=case,seed=seed,null_seed=nb+case,book=book['book'],input=pin(ip),answer=pin(ap),null=pin(np),null_status=null['status']))
    write(R/f'{stage.upper()}_INPUT_SEAL1164.json',dict(rows=rows,utc=dt.datetime.now(dt.timezone.utc).isoformat(),before_solving=True,procedural_separation='Inputs and answers separate; same executor. No claim of independent evaluator or OS-level blindness.'))
    return rows
if __name__=='__main__':
    if sys.argv[1]=='plants':plants(sys.argv[2])
    elif sys.argv[1]=='null':write(sys.argv[3],parent_null(read(sys.argv[2])['ciphertext'],int(sys.argv[4])))
