"""Small-puzzle full naming oracles and historical negative controls."""
from nf1138_circuit import *

def reduced_input(seed,i,fresh=False):
    rng=random.Random(seed);nm=list(range(5));rng.shuffle(nm)
    pt=[[rng.randrange(2)for _ in range(6+i%3)],[rng.randrange(2)for _ in range(5+i%2)]]
    if fresh:pt[1][:3]=pt[0][:3]
    return literal_encode('STABLE_EXTRACT',i%4,nm,pt,5,2)

def compare(seed,i,fresh=False):
    ct=reduced_input(seed,i,fresh);expected={(k,tuple(nm))for k in range(4)for nm in itertools.permutations(range(5))if literal_decode('STABLE_EXTRACT',k,nm,ct,5,2)is not None};counts=[];blocks=[]
    for on in [False,True]:
        actual=set();bs=0
        for k in range(4):
            o=solve('STABLE_EXTRACT',k,ct,f'control_{seed}_{int(on)}_{k}',30,5,2,on,False)
            assert o['complete_key_set'],('FAILED_CONTROL_CAPPED',seed,k,on)
            actual.update((k,nm)for w in o['keys']for nm in expand_family(w,5));bs+=o['table_blocks']
        assert actual==expected,('FAILED_CONTROL',seed,on,len(actual),len(expected))
        counts.append(len(actual));blocks.append(bs)
    write(G/f'inputs/control_{seed}.json',dict(ciphertext=ct))
    return dict(seed=seed,case=i,fresh1138=fresh,exhaustive_comparisons=480,legal=len(expected),table_off_on_counts=counts,table_blocks=blocks,input_sha256=hashlib.sha256(json.dumps(ct).encode()).hexdigest())

def main():
    clock('stage1_before');rows=[]
    for base,num,fresh in [(1136120000,8,False),(1130120000,6,False),(1138120000,6,True)]:
        for i in range(num):rows.append(compare(base+i,i,fresh))
    neg=[];cert=read(ROOT/'results/rejoin93_1130_20261106/FREE_CERTIFICATES1130.json')
    for old in cert['rows'][:2]:
        ct=read(ROOT/f'generated/rj1130/inputs/{old["label"]}.json')['ciphertext']
        for s in old['settings']:
            clipped=[row[:last+1]for row,last in zip(ct,s['core_prefix_last_clock'])];k=s['mechanical']
            o=solve('STABLE_EXTRACT',k,clipped,f'negative_{len(neg)}',90,first=False)
            assert o['complete_key_set']and not o['keys'],('FAILED_CONTROL_NEGATIVE',k,o['status'])
            neg.append(dict(parent=old['label'],mechanical=k,observations=sum(map(len,clipped)),status='UNSAT',seconds=o['seconds'],conflicts=o['conflicts']))
    faults=[]
    for j,ct in enumerate([[[0,0]],[[g]for g in range(28)]]):
        statuses=[]
        for k in range(4):
            o=solve('STABLE_EXTRACT',k,ct,f'fault_{j}_{k}',30,first=False)
            assert o['complete_key_set']and not o['keys'],('FAILED_CONTROL_FAULT',j,k)
            statuses.append(o['solver_status'])
        faults.append(dict(case=j,statuses=statuses,proof='reserve/read disjointness'if j==0 else'28 reset glyphs/27 readers pigeonhole'))
    mutant=solve('STABLE_EXTRACT',0,[[0,0]],'mutant_equality_disabled',30,disable_equality=True)
    assert mutant['keys'],'FAILED_CONTROL_MUTANT'
    banks=[]
    for m in MODELS:
        if m=='PREFIX_FOLD':continue
        for k in range(4):
            rs,cs=table(m,k);U=actions(m,k)
            for a,b,e,c in rs:
                # Independent origin PUSH replay, not composition indexing.
                pos=list(range(83));pos=[U[a].index(x)for x in pos]
                assert pos.index(b)==e
                pos=[U[b].index(x)for x in pos]
                assert tuple(pos.index(s)for s in range(83))==cs[c]
            out=G/f'tables/{m}_{k}.json';write(out,dict(rows=rs,transport=cs))
            banks.append(dict(model=m,mechanical=k,rows=len(rs),boundary_decks=len(cs),file=pin(out)))
    write(R/'PREFIXTABLE1138.json',dict(status='PASS',blocks=2,banks=banks,relation='(first reader, second reader, second emitted relative origin, composed boundary transport); incoming origin variables and shared glyph injection join blocks exactly.',scope='Compositional factorization of all shared unary prefix chains, not a materialized exponential global row product. Fork nodes and unshared suffixes retain exact1136Element constraints.',soundness='Each row is exactly one pair of legal reader actions. First emission is incoming[first_reader]; second incoming[relative_origin]. Naming bijection is imposed globally. All boundary deck sites equal composed pull transport; arbitrary-origin relabeling commutes with every row.',global_product_growth='27^24 naive reader paths at the 24-clock shared node. No bounded subset is substituted for the full relation.',optional_passagecore='Disabled. No nonzero unconditional copy floor has been proved; maximal detected isomorph windows cannot certify plaintext equality under all namings. TABLE+PASSAGECORE with certified floor0 is formula-identical and reuses TABLE calls; no extra power claimed.'))
    write(R/'CONTROLS1138.json',dict(status='PASS',reduced=rows,packets=len(rows),complete_tuple_comparisons=sum(r['exhaustive_comparisons']for r in rows),historical14_comparisons=6720,fresh6_comparisons=2880,historical_negative_settings=neg,independent_faults=faults,table_off_mutant='Reproduces complete1136naming sets on all14historical packets',equality_disabled_fault_accepted=True,table_row_push_checks=sum(b['rows']for b in banks),failed_controls=0))
    clock('stage1_complete');checkpoint('stage1 compositional prefix table and exhaustive soundness')
if __name__=='__main__':main()
