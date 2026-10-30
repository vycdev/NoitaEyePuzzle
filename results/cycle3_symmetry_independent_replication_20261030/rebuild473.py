import json,sys,itertools,time,hashlib
from pathlib import Path
from collections import defaultdict
from independent473 import *
from controller473 import digest,dump
R=Path(__file__).resolve().parent; G=R/'generated'; F=G/'rebuild'; F.mkdir(exist_ok=True)
sys.path.insert(0,str(G/'reference')); import experiment as ref
start=time.monotonic(); summaries=[]
for n,words in [(4,[[0,1],[1,0]]),(5,[[0],[1]])]:
    p={'n':n,'reads':[0,2],'shuffle':list(range(1,n))+[0],'words':words,'cipher':[]}; f=defaultdict(set)
    for d in itertools.permutations(range(n)):
        for ts in itertools.product(*(actions(n,r,[0,2]) for r in [0,2])):
            f[tuple(itertools.chain.from_iterable(physical(p,(d,ts))))].add((d,ts))
    rows=json.loads((G/f'finite_n{n}.json').read_text()); counts=[]
    for row in rows:
        p['cipher']=row['cipher']; key=tuple(itertools.chain.from_iterable(p['cipher'])); raw=f[key]; canonical_set={(canonical(d,unseen(p)),ts) for d,ts in raw}
        assert raw=={(tuple(x[0]),tuple(map(tuple,x[1]))) for x in row['physical']}
        assert canonical_set=={(tuple(x[0]),tuple(map(tuple,x[1]))) for x in row['canonical']}
        # Rebuild all four finite CNFs; searches are not repeated.
        own=[Encoding(p,False),Encoding(p,True)]; reference=[ref.engine(p,a,build_only=True) for a in ['baseline','variant']]
        counts.append([len(e.cnf) for e in own]+[len(e['clauses']) for e in reference])
    dump(F/f'n{n}_counts.json',counts); summaries.append({'n':n,'packets':len(rows),'physical_keys':sum(map(len,f.values())),'canonical':sum(len({(canonical(d,unseen({'n':n,'cipher':[list(code[:len(words[0])]),list(code[len(words[0]):])] })),ts) for d,ts in ks}) for code,ks in f.items())})
case_summary=[]
for mode,seeds in [('pilot',[473010003,473010004,473010005]),('main',list(range(473100000,473100004)))]:
    folder=G/mode
    if not folder.exists(): continue
    seals=json.loads((folder/'OUTPUT_SEAL.json').read_text()); aud=json.loads((folder/'AUDIT.json').read_text())
    for name,h in seals.items(): assert digest(folder/'outputs'/name)==h
    for seed in seeds:
        n,a=(8,3) if seed==473010003 else (20,6); p,k=make(seed,n,a)
        assert p==json.loads((folder/'solver'/f'{seed}.json').read_text())
        answer=json.loads((folder/'evaluator'/f'{seed}.json').read_text()); assert list(k[0])==answer['deck'] and [list(x) for x in k[1]]==answer['actions']
        for arm in ['own_base','own_sym','reference_base','reference_sym']:
            o=json.loads((folder/'outputs'/f'{seed}_{arm}.json').read_text()); supplied=k if mode=='pilot' and seed==473010004 else None
            if o['status']=='SAT':
                got=(tuple(o['key']['deck']),tuple(map(tuple,o['key']['actions']))); assert physical(p,got)==p['cipher']
                assert next(x for x in aud if x['seed']==seed and x['arm']==arm)['valid']
                if arm.startswith('own'): e=Encoding(p,arm.endswith('sym'),supplied); clauses=len(e.cnf); variables=e.top
                else:
                    sk={'deck':list(k[0]),'actions':[list(x) for x in k[1]]} if supplied else None
                    e=ref.engine(p,'variant' if arm.endswith('sym') else 'baseline',sk,build_only=True); clauses=len(e['clauses']); variables=e['pool'].top
                assert clauses==o['clauses'] and variables==o['variables']; del e
            case_summary.append({'seed':seed,'arm':arm,'status':o['status']})
dump(R/'REBUILD.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_s':time.monotonic()-start,'finite':summaries,'cases':case_summary,'all_finite_cnfs_rebuilt':True,'saved_search_outputs_preserved':True})
print('rebuild pass',summaries,flush=True)
