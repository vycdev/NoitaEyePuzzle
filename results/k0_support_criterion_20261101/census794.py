print('794_CENSUS_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import math
from collections import Counter,defaultdict
import criterion794 as C
from observer794 import observe
from frameio794 import project_key,manifest_entries,orbit_order

def distribution(xs):
    xs=sorted(xs)
    if not xs:return dict(n=0,minimum=None,maximum=None)
    n=len(xs)
    return dict(n=n,minimum=xs[0],maximum=xs[-1],mean=sum(xs)/n,
       median=(xs[(n-1)//2]+xs[n//2])/2,
       q025=xs[math.floor(.025*(n-1))],q975=xs[math.ceil(.975*(n-1))],
       histogram={str(v):k for v,k in sorted(Counter(xs).items())})

def structural(x):
    R=set(x['read']);W=set(x['WF']+x['WN'])
    P={p for p in R if x['S'][p] in R}
    blocked=sorted(P-W)
    assert len(x['WF'])>=2 and len(x['WN'])>=2
    verdict='STRUCTURALLY_IMPOSSIBLE' if blocked else 'POSSIBLE_LANGUAGE_SEEDED_UNRESOLVED'
    certificates=[dict(p=p,target=x['S'][p],letter=x['read'].index(x['S'][p])) for p in blocked]
    return dict(classification=verdict,blocked=certificates,
       feasible_language=not blocked,seeded_cap_feasible=False if blocked else None)

def validate_minimum(k,WF,WN):
    x=dict(k,id='minimum_witness',WF=WF,WN=WN,steps=8,cap=100000)
    row=C.decide(C.parse(canonical(x)))
    assert row['proposal_language_possible'] and row['total_generator_defined']
    tapes=[]
    for v in row['letters']:
        phys=observe(k['S'],v['tape'])
        assert phys['action']==v['action'] and phys['inverse']==v['inverse']
        assert phys['inverse'][v['target']] not in k['read']
        assert len(v['tape'])==8 and all(p!=q and p in WF+WN and q in WF+WN for p,q in v['tape'])
        tapes.append(v['tape'])
    return tapes

def run(outdir=None):
    checkpoint('stage4_census_before')
    started=time.monotonic()
    assert read(D/'FINITE.json')['agreement'] and read(D/'PILOT.json')['passed']
    assert not (D/'FAILED_CONTROL.json').exists()
    for name,h in read(D/'FINAL_CONTROL_SEAL.json')['hashes'].items():assert sha(D/name)==h
    outdir=G/'census' if outdir is None else Path(outdir)
    outdir.mkdir(parents=True,exist_ok=True)
    entries=manifest_entries();meta=read(H/'K0_FRAME_CENSUS.json')
    path=ROOT/meta['path']
    assert sha(path)==meta['sha256']
    counts=Counter();strata=defaultdict(Counter);cycle_counts=Counter();values=defaultdict(list)
    inputfiles=[];seen=set();rowpath=outdir/'frames.jsonl';tapes_count=0;obstructions=0;missing=[]
    with rowpath.open('w') as dest,path.open() as source:
      for line in source:
        if time.monotonic()-started>2100 or time.time()-START>9300:
            missing.append(dict(reason='TIME_LIMIT',completed=counts['frames']));break
        saved=json.loads(line);trial=saved['trial'];i=saved['index'];slot=i%2
        assert trial==788200000+i and trial not in seen
        seen.add(trial)
        keypath=H/'generated/main'/f'part{slot}'/f'keys{i//2+1}'/'keys.jsonl'
        rel=str(keypath.relative_to(ROOT))
        entry=entries.get(rel)
        if entry is None or not keypath.is_file():
            missing.append(dict(trial=trial,path=rel,reason='MISSING_SAVED_FRAME'));continue
        assert sha(keypath)==entry['sha256']
        inputfiles.append(entry)
        k=project_key(keypath)
        order,cycles=orbit_order(k['S'],k['read'][0])
        cy=sorted(map(len,cycles))
        assert cy==saved['S_cycle_types'] and len(k['S'])==83
        assert len(k['regionF'])==41 and len(k['regionN'])==42
        assert len(k['read'])==(27 if saved['language']=='en' else 30)
        R=set(k['read']);F=set(k['regionF']);Pset={p for p in R if k['S'][p] in R}
        f_order=[p for p in order if p in F];n_order=[p for p in order if p not in F]
        classifications=[]
        for target in saved['frames']:
            nf,nn=target['sizes'];WF=f_order[:nf];WN=n_order[:nn]
            assert WF==target['WF'] and WN==target['WN']
            assert sorted(Pset)==sorted(target['mandatory_read_preimages'])
            x=dict(k,id=str(trial),WF=WF,WN=WN,steps=8,cap=100000)
            z=structural(x)
            assert [v['p'] for v in z['blocked']]==sorted(target['unmovable_read_preimages'])
            # Independent physical obstruction replay: an eight-step identity
            # fixes each p outside W; membership proves every legal tape does.
            tape=[(WF+WN)[:2]]*8;phys=observe(k['S'],tape)
            for cert in z['blocked']:
                p=cert['p'];r=cert['target']
                assert p in R and p not in set(WF+WN) and k['S'][p]==r and r in R
                assert phys['action'][p]==r
                obstructions+=1
            key=f'{nf}/{nn}';counts[key+'_'+z['classification']]+=1
            strata[saved['language']][key+'_'+z['classification']]+=1
            classifications.append(dict(sizes=[nf,nn],**z))
        # Formula decisions, not a new support-size sweep. Structural decision
        # work is <100000 site tests/frame; witness replay is separate validation.
        arbitrary_nf=max(2,len(Pset));prefix_nf=max([2]+[f_order.index(p)+1 for p in Pset])
        arbitrary_WF=sorted(Pset)+[p for p in k['regionF'] if p not in Pset][:max(0,2-len(Pset))]
        assert len(arbitrary_WF)==arbitrary_nf
        minima=[]
        for name,WF in [('arbitrary',arbitrary_WF),('orbit_prefix',f_order[:prefix_nf])]:
            WN=n_order[:2]
            tapes=validate_minimum(k,WF,WN);tapes_count+=len(tapes)
            minima.append(dict(kind=name,sizes=[len(WF),2],WF=WF,WN=WN,tapes=tapes,
                scope='exact proposal-language minimum for a total well-defined generator',
                seeded_cap_minimum_lower=[len(WF),2],seeded_cap_feasible_upper=None))
        # Count the proposal word address space only; retry coding, acceptance
        # conditioning, frame description, PRNG seeds and recovered bits excluded.
        w=prefix_nf+2;A=len(k['read'])
        delta=8*A*math.log2((w*(w-1))/(83*82))
        rec=dict(trial=trial,index=i,language=saved['language'],S_cycle_types=cy,
             saved_key_input=entry,mandatory_read_preimages=sorted(Pset),
             prescribed=classifications,minima=minima,
             prefix_proposal_word_description_delta_bits=delta,
             description_scope='nominal log2 word-count change only; not entropy, accepted key bits or recovered bits')
        dest.write(canonical(rec)+'\n')
        counts['frames']+=1;counts['letters']+=A
        strata[saved['language']]['frames']+=1;strata[saved['language']]['letters']+=A
        cycle_counts[canonical(cy)]+=1
        for name,val in [('mandatory_count',len(Pset)),('arbitrary_min_WF',arbitrary_nf),
                         ('orbit_prefix_min_WF',prefix_nf),('orbit_prefix_min_WN',2),
                         ('prefix_minus_arbitrary',prefix_nf-arbitrary_nf),
                         ('prefix_word_description_delta_bits',delta)]:
            values['pooled/'+name].append(val);values[saved['language']+'/'+name].append(val)
        if counts['frames']%256==0:
            heartbeat();print('794_CENSUS_PROGRESS',counts['frames'],flush=True)
    complete=counts['frames']==meta['n'] and not missing
    result=dict(status='COMPLETE' if complete else 'INPUT_LIMITED',expected=meta['n'],actual=counts['frames'],
       counts=dict(counts),language_strata={k:dict(v) for k,v in strata.items()},
       saved_cycle_type_counts=dict(cycle_counts),distributions={k:distribution(v) for k,v in values.items()},
       all_unit_prior_weights_preserved=True,missing=missing,
       exact_minimum_scope='proposal-language existence with total well-defined side pools only',
       literal_seeded_cap_minima='certified lower bounds only; no feasible upper bound asserted',
       nominal_description_scope='per-proposal ordered eight-pair word counts; zero recovered key bits',
       positive_minimum_tapes_replayed=tapes_count,obstruction_certificates_replayed=obstructions,
       row_path=str(rowpath.relative_to(ROOT)),row_sha256=sha(rowpath),row_bytes=rowpath.stat().st_size,
       inputs_path=str((outdir/'inputs.json').relative_to(ROOT)),
       finite_saved_census_not_fresh_significance=True,elapsed_s=time.monotonic()-started,
       constructor_rejection_campaigns=0,new_frames=0,new_sources=0,ciphertext_files_opened=0)
    # Saved cycle counts are a direct independent join check, not a new population.
    assert dict(cycle_counts)=={canonical(json.loads(k)):v for k,v in meta['cycle_types'].items()} if complete else True
    for nf,nn in [(14,13),(21,20)]:
        key=f'{nf}/{nn}';m=counts[key+'_STRUCTURALLY_IMPOSSIBLE'];poss=counts[key+'_POSSIBLE_LANGUAGE_SEEDED_UNRESOLVED']
        result.setdefault('saved_feasible_mass_bounds',{})[key]=dict(
            structural_impossibility=m,language_possible=poss,unresolved=meta['n']-m-poss,
            conclusively_obstructed_fraction=m/meta['n'],
            language_mass_lower=poss/meta['n'],language_mass_upper=(meta['n']-m)/meta['n'],
            literal_seeded_cap_mass_lower=0,literal_seeded_cap_mass_upper=(meta['n']-m)/meta['n'])
    write(outdir/'inputs.json',inputfiles)
    result['inputs_sha256']=sha(outdir/'inputs.json')
    write(outdir/'summary.json',result)
    if outdir==G/'census':write(D/'CENSUS.json',result)
    checkpoint('stage4_census_complete',status=result['status'],frames=counts['frames'],
               positive_tapes=tapes_count,obstructions=obstructions)
    return result

H=ROOT/'results/arc_parity_20261101'
if __name__=='__main__':run(Path(sys.argv[1]) if len(sys.argv)>1 else None)
