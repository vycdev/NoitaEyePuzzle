"""Independent completion, old/new source-cohort comparison and exact tails."""
from common import *
import collections,math,time
from fractions import Fraction
import numpy as np
import instrument as I
import audit_instrument as A
import physical as P
import report as R
import rebuild
from run import regenerate

def exact_tests(table):
    scopes={'full':table['full'],**{'language:'+l:s for l,s in table['languages'].items()},
            **{'book:'+b:s for b,s in table['full']['books'].items()},**{'delete:'+b:s for b,s in table['deletions'].items()}}
    out={}
    for name,s in scopes.items():
        states=s['states'];plus=states['10'];minus=states['01'];n=plus+minus
        fraction=Fraction(sum(math.comb(n,k) for k in range(plus,n+1)),2**n) if n else Fraction(1)
        raw=R.paired_test(states)
        assert math.isclose(raw['one_sided_R_greater'],float(fraction),rel_tol=3e-12,abs_tol=0)
        record=dict(**raw,exact_upper_tail_fraction=str(fraction),scope_n=s['n'],note='Inclusive one-sided exact discordance tail; table-display decimal rounding is not this p-value')
        if 'standardized_exact_paired_test' in s:record['standardized_conditional_test']=s['standardized_exact_paired_test']
        out[name]=record
    return out

def main():
    check('independent_completion_before');started=time.monotonic();protocol=get(D/'PROTOCOL.json');dest=G/'main';rows=get(dest/'rows.json');plan=get(dest/'plan.json');identities=get(dest/'identities.json')
    assert len(rows)==2048 and len(plan)==1024,'all1024 target blocks must remain explicit'
    saved={(r['trial'],r['id']):r for r in rows};chosen=protocol['slow_audit'];wanted={(j['trial'],a) for j in chosen for a in ARMS}
    assert len(chosen)==len({j['trial'] for j in chosen})==16
    assert collections.Counter(j['language'] for j in chosen)=={'en':8,'fi':8}
    assert {j['book'] for j in chosen}=={j['book'] for j in plan}
    packets={(p['trial'],p['id']):p for p in lines(dest/'packets.jsonl') if (p['trial'],p['id']) in wanted};assert set(packets)==wanted
    slow=[]
    for j in chosen:
        for arm in ARMS:
            p=packets[j['trial'],arm];t=time.monotonic();h=I.slow_discover(p['S']);assert h==p['H']
            m=A.measure(p['S'],h);r=saved[p['trial'],arm]
            for k,v in m.items():assert r[k]==v,(p['trial'],arm,k,r[k],v)
            assert P.verify(p)==1027
            slow.append(dict(trial=p['trial'],id=arm,book=j['book'],language=j['language'],passages=len(h),seconds=time.monotonic()-t))
        if len(slow)%8==0:stamp('slow_audit_progress',packets=len(slow));print('slow independent packets',len(slow),flush=True)
    put(D/'SLOW_AUDIT.json',dict(status='PASS',distinct_blocks=16,packets=32,books=len({j['book'] for j in chosen}),preselected=True,rows=slow,seconds=sum(x['seconds'] for x in slow)))
    stamp('slow_audit_checkpoint',packets=32)
    regen=regenerate('main',protocol['regenerate'],dest/'packets.jsonl',dest)
    for p in lines(dest/'seed_regeneration/packets.jsonl'):assert I.measure(p)==saved[p['trial'],p['id']]
    put(D/'REGENERATION.json',regen);stamp('main_seed_regeneration_checkpoint',blocks=regen['blocks'])
    rebuild_main=rebuild.audit(dest);put(D/'INDEPENDENT_REBUILD.json',rebuild_main);stamp('main_independent_report_checkpoint',**rebuild_main)
    # Standardized finite old/new cohort comparison, no pairing across cohorts.
    check('reference_comparison_before');t=time.monotonic();ref=G/'reference';ref.mkdir()
    old_rows=get(G/'reference_rows.json');old_plan=get(G/'reference_plan.json');old_identity=get(G/'reference_identities.json')
    for name,obj in [('rows.json',old_rows),('plan.json',old_plan),('identities.json',old_identity)]:put(ref/name,obj)
    old_table,old_boot,old_arrays=R.write(old_rows,old_plan,old_identity,ref,weighted=False,seed=67120261030)
    old_671=get(ROOT/'results/r63_main_book_leverage_redteam_20261030/BOOTSTRAP.json')['intervals']['None']['K0']
    for weighting,field in [('allocation','allocation'),('equal_book','equal_language_book')]:
        assert old_boot['intervals']['full'][field]['difference']==R.rounded(old_671[weighting])
    rebuild_reference=rebuild.audit(ref,seed=67120261030,weighted=False);put(D/'REFERENCE_INDEPENDENT_REBUILD.json',rebuild_reference)
    new_table=R.table(rows,plan,identities);new_boot,new_arrays=R.resample(rows,plan,identities)
    comparisons={}
    for scope in ('full','language:en','language:fi'):
        npoint=new_table['full'] if scope=='full' else new_table['languages'][scope.split(':')[1]]
        opoint=old_table['full'] if scope=='full' else old_table['languages'][scope.split(':')[1]]
        contrast=Fraction(npoint['equal_language_book_difference'])-Fraction(opoint['equal_language_book_difference'])
        nalloc,neq=new_arrays[scope];oalloc,oeq=old_arrays[scope]
        delta_eq=(neq[:,0]-neq[:,1])-(oeq[:,0]-oeq[:,1]);delta_all=(nalloc[:,0]-nalloc[:,1])-(oalloc[:,0]-oalloc[:,1])
        comparisons[scope]=dict(new=dict(n=npoint['n'],C5={a:npoint['arms'][a]['C5'] for a in ARMS},standardized_arm_rates=npoint['equal_language_book_arm_rates'],standardized_difference=npoint['equal_language_book_difference'],allocation_difference=npoint['allocation_difference'],bootstrap=new_boot['intervals'][scope]),
                               reference=dict(n=opoint['n'],C5={a:opoint['arms'][a]['C5'] for a in ARMS},standardized_arm_rates=opoint['equal_language_book_arm_rates'],standardized_difference=opoint['equal_language_book_difference'],allocation_difference=opoint['allocation_difference'],bootstrap=old_boot['intervals'][scope]),
                               new_minus_reference_standardized=str(contrast),new_minus_reference_standardized95=R.interval(delta_eq),new_minus_reference_allocation95=R.interval(delta_all),
                               arm_rate_changes={a:dict(point=str(Fraction(npoint['equal_language_book_arm_rates'][a])-Fraction(opoint['equal_language_book_arm_rates'][a])),bootstrap95=R.interval(neq[:,i]-oeq[:,i])) for i,a in enumerate(ARMS)})
    base=Fraction(new_table['full']['equal_language_book_difference']);effects={b:Fraction(s['equal_language_book_difference']) for b,s in new_table['deletions'].items()}
    largest=max(abs(v-base) for v in effects.values());ties=[b for b,v in effects.items() if abs(v-base)==largest]
    leverage=dict(base=str(base),equal_book_deletion_range=[str(min(effects.values())),str(max(effects.values()))],largest_absolute_change=str(largest),largest_books=ties,
                  changes={b:str(v-base) for b,v in effects.items()},sign_reversal_books=[b for b,v in effects.items() if v*base<0],zero_tie_books=[b for b,v in effects.items() if not v])
    put(D/'LEVERAGE.json',leverage)
    comparison=dict(status='PASS',scope='Conditional finite source-cohort difference; old/new are unpaired; fixed-stratum independent cohort bootstrap draws, no causal mediation, family likelihood, equivalence margin or population-literature claim',
                    cohorts={'new':'12 prospectively selected new prose books, six per language','reference':'nine exposed644 books, three EN/six FI, including Kalevala verse'},
                    comparisons=R.rounded(comparisons),reference_bootstrap_authentication='Exact rounded671 pooled allocation/equal-book interval equality; all source rows authenticated against671 pins',
                    independent_reference_rebuild=rebuild_reference,seconds=time.monotonic()-t)
    put(D/'REFERENCE_COMPARISON.json',comparison)
    put(D/'EXACT_TESTS.json',dict(rounding='Canonical tables round displayed floating numbers to10 decimal places; exact tests here retain full floating tails and exact rational unweighted upper-tail masses, so a small p is never interpreted as zero',new=exact_tests(new_table),reference=exact_tests(old_table)))
    # Separate book resampling route, including the language-specific intervals.
    rng=np.random.default_rng(70720261031);book_means={}
    for l in ('en','fi'):
        vals=[]
        for b,s in sorted(new_table['full']['books'].items(),key=lambda kv:int(kv[0])):
            if s['language']==l:vals.append((s['states']['10']-s['states']['01'])/s['n'])
        vals=np.asarray(vals);indices=rng.integers(0,len(vals),size=(2000,len(vals)));book_means[l]=np.array([sum(vals[j] for j in row)/len(row) for row in indices])
    book=get(D/'BOOK_SENSITIVITY.json');assert R.rounded(R.interval((book_means['en']+book_means['fi'])/2))==book['equal_language_book95']
    for l in ('en','fi'):assert R.rounded(R.interval(book_means[l]))==book['language95'][l]
    put(D/'VALIDATION.json',dict(status='PASS',all_originals_physically_encoded_decoded=2048,characters_each_direction=2048*1027,
                               every_original_raw_lag_dual_route=2048,slow_distinct_blocks=16,slow_packet_ids=protocol['slow_packet_ids'],slow_all_selected_books=12,
                               true_regeneration_blocks=8,true_regeneration_complete_objects=16,canonical_main=rebuild_main,canonical_reference=rebuild_reference,book_resampling_independent=True,
                               shared_ancestry='632/644 source/key/codec and canonical passage discovery; own raw/opportunity, graph/floor/corner, physical replay and table reducers; second independently expressed graph and table/quantile routes. This is implementation independence conditional on shared factories/discovery, not independent model ancestry.',
                               seconds=time.monotonic()-started))
    stamp('independent_completion_checkpoint',seconds=time.monotonic()-started);print('VALIDATION PASS',comparisons['full']['new_minus_reference_standardized'],flush=True)

if __name__=='__main__':main()
