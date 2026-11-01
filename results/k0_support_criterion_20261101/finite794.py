print('794_FINITE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import itertools,math
from collections import Counter
import criterion794 as C
from observer794 import reachable,observe

def sites(n,mask):return [i for i in range(n) if mask>>i&1]
def independent_branch_pairs(F,N,WF,WN):
    out=set()
    for x in WF+WN:
        own=WF if x in F else WN
        other=WN if x in F else WF
        for pool in (own,other):
            for y in pool:
                if y!=x:out.add((x,y))
    return out

def oracle_tables(n):
    tables={};branch_configs=0;transitions=0;endpoints=0
    for wm in range(1<<n):
        W=sites(n,wm)
        # New physical breadth layers are independent of the closed-form test.
        pairs=[(x,y) for x in W for y in W if x!=y]
        layer,counts=reachable(n,pairs,8)
        masks=[]
        for t in range(n):
            mask=0
            for perm in layer:mask|=1<<perm.index(t)
            masks.append(mask)
        tables[wm]=(masks,counts,len(layer))
        transitions+=sum(counts[:-1])*len(pairs)
        endpoints+=len(layer)
        # Rebuild the local move alphabet through both ACTUAL branch choices,
        # for every region/support configuration, including empty pools.
        for fm in range(1<<n):
            F=sites(n,fm);N=sites(n,((1<<n)-1)^fm)
            WF=[p for p in W if p in F];WN=[p for p in W if p in N]
            assert independent_branch_pairs(F,N,WF,WN)==set(pairs)
            branch_configs+=1
    return tables,dict(branch_configurations=branch_configs,
                       breadth_transitions=transitions,final_permutation_endpoints=endpoints)

def run(domain,outdir):
    assert read(D/'FINAL_CONTROL_SEAL.json')['status']=='PASS'
    assert not (D/'FAILED_CONTROL.json').exists()
    outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    started=time.monotonic();total=Counter();byN={};mutants={};examples={}
    h=hashlib.sha256();csv=outdir/'verdicts.csv'
    with csv.open('w') as f:
      f.write('N,permutation,read_mask,F_mask,W_mask,possible_letter_mask,all_possible\n')
      for n in domain:
        tables,oreceipt=oracle_tables(n);counts=Counter();full=(1<<n)-1
        subset={m:sites(n,m) for m in range(1<<n)}
        for pi,S in enumerate(itertools.permutations(range(n))):
          inv=[S.index(r) for r in range(n)]
          for rm,R in subset.items():
            for fm,F in subset.items():
              if rm & ~fm:continue
              N=subset[full^fm]
              for wm,W in subset.items():
                WF=[p for p in W if p in F];WN=[p for p in W if p in N]
                x=dict(id=f'finite_{n}_{pi}_{rm}_{fm}_{wm}',S=list(S),read=R,
                       regionF=F,regionN=N,WF=WF,WN=WN,steps=8,cap=100000)
                x=C.parse(canonical(x))
                row=C.decide(x);masks=tables[wm][0]
                expected=[bool(masks[inv[r]] & (full^rm)) for r in R]
                assert [v['possible'] for v in row['letters']]==expected
                assert row['proposal_language_possible']==all(expected)
                gotmask=sum(1<<a for a,v in enumerate(expected) if v)
                value=f'{n},{pi},{rm},{fm},{wm},{gotmask},{int(all(expected))}\n'
                f.write(value);h.update(value.encode())
                counts['frames']+=1;counts['letters']+=len(R)
                counts['possible_frames' if all(expected) else 'impossible_frames']+=1
                counts['total_defined_frames' if row['total_generator_defined'] else 'degenerate_language_frames']+=1
                counts['possible_letters']+=sum(expected)
                for v in row['letters']:
                  if v['possible']:
                    phys=observe(S,v['tape'])
                    assert phys['action']==v['action'] and phys['inverse']==v['inverse']
                    assert phys['inverse'][v['target']] not in R
                    assert len(v['tape'])==8 and all(p!=q and p in W and q in W for p,q in v['tape'])
                    counts['positive_tapes_replayed']+=1
                  else:
                    counts['obstruction_'+v['certificate']]+=1
                    examples.setdefault(v['certificate'],dict(input=x,letter=v))
                # Intentionally omit each additional reachability condition.
                P={p for p in R if S[p] in R}
                naive=P<=set(W)
                if naive and not all(expected):
                    counts['fixed_preimage_only_false_positives']+=1
                    if len(W)==2 and set(W)-set(R) and P and P<=set(W):
                        mutants.setdefault('omitted_parity',dict(input=x,oracle=expected))
                    if len(W)>=2 and P and not set(W)-set(R):
                        mutants.setdefault('omitted_escape',dict(input=x,oracle=expected))
                    if len(W)<2 and R:
                        mutants.setdefault('omitted_nonempty_language',dict(input=x,oracle=expected))
          if pi%24==0:heartbeat()
        counts.update(oreceipt)
        assert counts['frames']==math.factorial(n)*6**n
        byN[str(n)]=dict(counts);total.update(counts)
        print('794_FINITE_N_COMPLETE',n,counts['frames'],flush=True)
    result=dict(domain=domain,totals=dict(total),by_N=byN,agreement=True,
       omitted_constraint_witnesses=mutants,obstruction_examples=examples,
       verdicts_path=str(csv.relative_to(ROOT)),verdicts_sha256=sha(csv),
       verdict_value_digest=h.hexdigest(),elapsed_s=time.monotonic()-started,
       language_scope_only=True,literal_PRNG_exhausted=False)
    write(outdir/'summary.json',result)
    return result

def pilot():
    checkpoint('stage3_pilot_before')
    result=run(list(range(5)),G/'pilot')
    need={'omitted_parity','omitted_escape','omitted_nonempty_language'}
    forecast=result['elapsed_s']*965599/result['totals']['frames']*5
    result['forecast_full_s_conservative']=forecast
    result['passed']=bool(result['totals']['possible_frames'] and result['totals']['impossible_frames']
        and need<=result['omitted_constraint_witnesses'].keys() and forecast<1500
        and time.time()-START+forecast<9300)
    write(D/'PILOT.json',result)
    checkpoint('stage3_pilot_complete',passed=result['passed'],forecast_s=forecast,
               frames=result['totals']['frames'])
    return result

def full(outdir=None):
    assert read(D/'PILOT.json')['passed']
    checkpoint('stage3_exhaustive_before')
    result=run(list(range(6)),G/'finite' if outdir is None else outdir)
    assert result['totals']['frames']==965599
    assert result['totals']['letters']==1598018
    if outdir is None:write(D/'FINITE.json',result)
    checkpoint('stage3_exhaustive_complete',frames=result['totals']['frames'],letters=result['totals']['letters'])
    return result

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='pilot':pilot()
    elif mode=='full':full(Path(sys.argv[2]) if len(sys.argv)>2 else None)
    else:raise ValueError(mode)
