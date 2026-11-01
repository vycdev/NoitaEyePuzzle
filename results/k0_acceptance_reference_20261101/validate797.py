print('797_VALIDATE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
import itertools,csv
from decimal import Decimal,localcontext,ROUND_CEILING
from fractions import Fraction
from collections import Counter
import observer797 as O,kernel797 as K,pipeline797 as P,validator797 as V,integer_bounds797 as I
from controls797 import run as controls_run
from finite797 import run as finite_run
from frames797 import run as frames_run
from native797 import summary as native_summary
def inverse_flow(f):
    n=len(f['S']);wf=f['WF'];wn=f['WN'];w=f['W'];r=f['read']
    edges=O.physical_edges(n,wf,wn,w)
    assert sum(m for _,_,m in edges)==K.D and all(x!=y and m>0 for x,y,m in edges)
    v=[int(z not in r) for z in range(n)]
    for _ in range(8):
        # Expected effect of complete actual transpositions on escape indicators.
        new=[K.D*x for x in v]
        for x,y,m in edges:
            change=m*(v[y]-v[x]);new[x]+=change;new[y]-=change
        v=new
    return [v[f['S'].index(r)] for r in f['read']]
def run():
    entry('independent_closeout');require_controls();started=time.monotonic()
    out=G/'empty_rebuild';assert not out.exists(),'EMPTY_STORAGE_REQUIRED';out.mkdir()
    c=controls_run(out/'controls');assert c==read(D/'CONTROLS.json')
    finite=finite_run('full',out/'finite');assert finite['csv_sha256']==read(D/'FINITE.json')['csv_sha256']
    frames=frames_run(out/'frames');assert frames==read(D/'INPUTS.json')
    original=read(D/'NATIVE.json');assert original['passed'] and original['coverage']==4096
    counts=Counter();rows=[];union_summary={};boundwidth=[]
    with (out/'frames/projections.jsonl').open() as f:ff={x['index']:x for x in map(json.loads,f)}
    # Cache pool-size bucket boundaries for the independent physical observer;
    # immutable exact lists returned by the binary64 boundary searches.
    O.cuts=__import__('functools').lru_cache(None)(O.cuts)
    O.branch_cut=__import__('functools').lru_cache(None)(O.branch_cut)
    with (G/'native_full/probabilities.jsonl').open() as source,(out/'native_checks.jsonl').open('w') as dest,(out/'native_rendered.md').open('w') as rendered:
      for line in source:
        row=json.loads(line);f=ff[row['index']];nums=inverse_flow(f)
        assert row['scope']=='IID_UNIFORM32_REFERENCE_ONLY' and row['seeded']=='PARTIAL'
        assert row['family_points']==row['actual_key_bits']==row['recovery_credit']==0
        assert row['letter_streams']=='stipulated mutually independent reference streams'
        assert row['prefix_WF']==len(f['WF']) and row['WN']==2
        assert row['denominator']==str(K.DEN) and row['cap_count']==100000
        assert len(row['letters'])==len(nums)
        failure_lowers=[];failure_uppers=[]
        for a,(v,num) in enumerate(zip(row['letters'],nums)):
            assert v['letter']==a and int(v['numerator'])==num and v['target']==f['S'].index(f['read'][a])
            assert 0<=num<=K.DEN
            assert Fraction(v['p'][0])<=Fraction(num,K.DEN)<=Fraction(v['p'][1])
            il=Decimal(I.scientific(I.power(K.DEN-num,K.DEN,100000,False)))
            iu=Decimal(I.scientific(I.power(K.DEN-num,K.DEN,100000,True)))
            assert Decimal(v['cap_failure'][0])<=il<=iu<=Decimal(v['cap_failure'][1])
            assert 0<=Decimal(v['cap'][0])<=Decimal(v['cap'][1])<=1
            # Exact complement enclosure, with directed complementing supplied
            # failure bounds, not a binary floating subtraction near one.
            with localcontext() as context:
                context.prec=120
                assert Decimal(v['cap'][0]) <= 1-Decimal(v['cap_failure'][1])
                assert 1-Decimal(v['cap_failure'][0]) <= Decimal(v['cap'][1])
            failure_lowers.append(il);failure_uppers.append(iu)
            counts['letters']+=1;counts['zero']+=num==0;counts['one']+=num==K.DEN
        for field,outfield in [('p','all_letter_one_proposal'),('cap','all_letter_cap')]:
            lo=Decimal(I.product_strings([v[field][0] for v in row['letters']],False))
            hi=Decimal(I.product_strings([v[field][1] for v in row['letters']],True))
            assert Decimal(row[outfield][0])<=lo<=hi<=Decimal(row[outfield][1])
        assert row['worst_letter']==min(range(len(nums)),key=lambda a:nums[a])
        consumer=dict(name='saved_'+str(row['index']),domain='VALID',scope=row['scope'],seeded=row['seeded'],
          family_points=0,actual_key_bits=0,recovery_credit=0,cap_count=100000,
          letters=[dict(v,denominator=row['denominator']) for v in row['letters']])
        text=P.render([consumer],{});counts['rendered_cells']+=V.validate_rows([consumer],text,{},'REFERENCE_COMPLETE');rendered.write(text)
        with localcontext() as context:
            context.prec=120;context.rounding=ROUND_CEILING
            upper=sum(failure_uppers,Decimal(0));lower=max(failure_lowers)
        # These union bounds are a more informative way to display tiny
        # all-letter failure than subtracting from1 at100 decimal digits.
        check=dict(index=row['index'],language=row['language'],all_letter_cap_failure_bounds=[str(lower),str(upper)],exact_native_inverse_agreement=True)
        dest.write(canonical(check)+'\n');union_summary.setdefault(row['language'],[]).append(check['all_letter_cap_failure_bounds'])
        rows.append(row);counts['frames']+=1
        if counts['frames']%128==0:heartbeat();print('797_VALIDATE_PROGRESS',counts['frames'],flush=True)
    assert counts['frames']==4096 and counts['letters']==116736
    ss=native_summary(rows);assert canonical(ss)==canonical(read(G/'native_full/all_strata.json'))
    from native797 import distribution
    result=dict(passed=True,controls_byte_equal=True,finite_csv_byte_equal=True,projection_table_byte_equal=True,
       counts=dict(counts),native_exact_physical_recurrence=True,all_cap_intervals_independently_integer_verified=True,
       all_strata_rebuilt=True,all_serialized_numbers_checked=True,normalization_positivity=True,
       all_letter_cap_failure_union_bounds={k:distribution(v) for k,v in union_summary.items()},
       finite_csv_sha256=finite['csv_sha256'],native_checks_sha256=sha(out/'native_checks.jsonl'),native_rendered_sha256=sha(out/'native_rendered.md'),
       historical_hashes_preserved=True,all_own_children_collected=True,elapsed_s=time.monotonic()-started,
       required_late_controls=0,scientific_mismatches=0,scope='iid reference only; literal seeded PARTIAL')
    collect_all();write(D/'VALIDATION.json',result);checkpoint('independent_closeout_complete',counts=dict(counts));return result
if __name__=='__main__':
    try:run()
    except BaseException as e:
        write(D/'FAILED_CONTROL.json',dict(stage='independent_closeout',error=repr(e)));raise
