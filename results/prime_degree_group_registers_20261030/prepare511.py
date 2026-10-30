"""Source-independent legal affine cells and exact public-source preparation."""
from common511 import *
import collections, math, random, re
from ortools.sat.python import cp_model
N=83
GROUPS={'C83':1,'D83':82,'F83_41':4,'AGL83':2}
DOSES=('two','four','eight','majority')
def order(a):
    v=1
    for k in range(1,83):
        v=v*a%83
        if v==1:return k
def seed(*tags):return int.from_bytes(hashlib.sha256(json.dumps([511000000,*tags]).encode()).digest()[:4],'little')
def legal_cell(group,A,dose):
    alpha=GROUPS[group];r=random.Random(seed(group,A,dose))
    m={'two':2,'four':4,'eight':8,'majority':2}[dose]
    sizes=([A-1,1] if dose=='majority' else [A//m+(j<A%m) for j in range(m)])
    attempts=[]
    for attempt in range(8):
        betas=r.sample(range(83),m)
        model=cp_model.CpModel()
        X=[[model.NewBoolVar(f'x{i}_{j}') for j in range(m)] for i in range(83)]
        B=[model.NewBoolVar(f'b{i}') for i in range(83)]
        for i in range(83):model.Add(sum(X[i])==B[i])
        for j,size in enumerate(sizes):model.Add(sum(X[i][j] for i in range(83))==size)
        inv=pow(alpha,-1,83)
        for i in range(83):
            for j in range(m):model.Add(X[i][j]+B[(inv*(i-betas[j]))%83]<=1)
        solver=cp_model.CpSolver();solver.parameters.num_search_workers=1
        solver.parameters.max_time_in_seconds=12;solver.parameters.random_seed=seed(group,A,dose,attempt)%2147483647
        status=solver.Solve(model);attempts.append(dict(betas=betas,status=solver.StatusName(status)))
        if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):break
    else:raise RuntimeError(('cell construction cap',group,A,dose,attempts))
    blocks=[[i for i in range(83) if solver.Value(X[i][j])] for j in range(m)]
    pairs=[(i,betas[j]) for j,b in enumerate(blocks) for i in b];r.shuffle(pairs)
    read=[p[0] for p in pairs];beta=[p[1] for p in pairs]
    assert len(set(read))==A
    assert all((alpha*y+beta[x])%83!=read[x] for x in range(A) for y in read)
    # Two distinct translations of a common multiplier generate its whole affine group.
    assert len(set(beta))>=2 and order(alpha)=={'C83':1,'D83':2,'F83_41':41,'AGL83':82}[group]
    return dict(id=group+'_'+dose,group=group,A=A,alpha=alpha,beta=beta,read=read,initial=[1,0],collision_sizes=sizes,collision_uniform_unequal_numerator=sum(s*(s-1) for s in sizes),collision_uniform_unequal_denominator=A*(A-1),generated_order=83*order(alpha),construction_attempts=attempts)
def main():
    clock('stage1_classification_before');save('PRIORITY.json',dict(result=priority()))
    ks=[];rows=[]
    for group in GROUPS:
        k=order(GROUPS[group]);assert k=={'C83':1,'D83':2,'F83_41':41,'AGL83':82}[group]
        for A in (27,30):
            count=math.prod(range(83-A+1,84))*(k*(83-A))**A*(83*k)
            rows.append(dict(group=group,A=A,order=83*k,reader_tuples=math.prod(range(83-A+1,84)),legal_updates_per_letter=k*(83-A),legal_mechanical_tuples=str(count),mechanical_bits=math.log2(count),initial_state_bits=math.log2(83*k)))
    # Exhaust all integer q candidates after bounding d<=6; q=82 is not a prime power.
    solutions=[(q,d) for d in range(2,7) for q in range(2,83) if sum(q**i for i in range(d))==83]
    assert solutions==[(82,2)]
    save('CLASSIFICATION.json',dict(status='PASS_CFSG_DEPENDENT',transitive_groups=['C83','D83','C83:C41','AGL(1,83)','A83','S83'],integer_projective_solutions=solutions,prime_power_projective_solutions=[],sporadic_degrees=[11,23],key_counts=rows,sources=[dict(title='Dobson and Witte, Transitive Permutation Groups of Prime-Squared Degree, Theorems1 and2 (2002)',url='https://deductivepress.ca/dmorris/papers/Permp2.pdf'),dict(title='Jones and Zvonkin, Primes in geometric series and finite permutation groups',url='https://www.labri.fr/perso/zvonkin/Research/Projective-primes.pdf')]))
    clock('stage1_classification_checkpoint');clock('stage2_cell_freeze_before')
    for group in GROUPS:
        for dose in DOSES:
            for A in (27,30):
                ks.append(legal_cell(group,A,dose))
                print('constructed',ks[-1]['id'],A,flush=True)
    save('CELLS.json',dict(seed_namespace=511000000,selection='source-independent four collision partitions, homogeneous multiplier; not exhaustive over all keys',cells=ks))
    clock('stage2_cell_freeze_checkpoint');clock('stage2_source_prepare_before')
    natural=json.loads((ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json').read_text());books=[]
    for b in natural['books']:
        p=ROOT/b['path'];raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==b['sha256']
        s=raw.decode('utf8');m=re.search(r'\*\*\* START OF (?:THE|THIS) PROJECT GUTENBERG[^\n]*\n',s,re.I)
        if m:s=s[m.end():]
        m=re.search(r'\*\*\* END OF (?:THE|THIS) PROJECT GUTENBERG',s,re.I)
        if m:s=s[:m.start()]
        lang=b['language'];s=re.sub('[^A-Z]+' if lang=='en' else '[^A-ZÄÖÅ]+',' ',s.upper()).strip()
        abc='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+('ÄÖÅ' if lang=='fi' else '')+' '
        encoded=bytes(abc.index(c)+1 for c in s);out=GEN/f"book{b['book']}.bin";out.write_bytes(encoded)
        assert hashlib.sha256(encoded).hexdigest()==b['normalized_encoded_pin']['sha256']
        books.append(dict(book=b['book'],language=lang,A=len(abc),source_pin=pin(p),encoded_pin=pin(out),eligible_fork_pairs=b['eligible_fork_pairs'],histogram=b['histogram']))
    save('BOOKS.json',books)
    with (GEN/'config.txt').open('w') as f:
        f.write(str(len(ks))+'\n')
        for k in ks:f.write(' '.join(map(str,[k['id'],k['A'],k['alpha'],*k['beta'],*k['read']]))+'\n')
    save('STAGE2_FREEZE.json',dict(files=[pin(D/x) for x in ('SCOPE.json','CELLS.json','BOOKS.json','prepare511.py','common511.py')],source_laws=['complete empirical natural paired occurrence paths','absorbed natural episode: original unequal pair path until first agreement K, then use earlier occurrence as shared suffix','duration-matched uniform unequal pairs until K, shared uniform letters thereafter','K=1 uniform unequal fork and common suffix'],caution='Only exact conditional expectations in the finite cell menu; no global maxima or exclusions from this menu.'))
    clock('stage2_source_prepare_checkpoint')
if __name__=='__main__':main()
