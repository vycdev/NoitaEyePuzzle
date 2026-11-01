print('797_NATIVE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
import kernel797 as K
from decimal import Decimal
from collections import defaultdict,Counter
def measure(f):
    v=K.probabilities(83,f['WF'],f['WN'],f['W'],f['read'])
    nums=[v[f['S'].index(r)] for r in f['read']]
    letters=[dict(letter=a,target=f['S'].index(r),numerator=str(n),**K.bounds(n)) for a,(r,n) in enumerate(zip(f['read'],nums))]
    worst=min(range(len(nums)),key=lambda i:nums[i])
    return dict(index=f['index'],language=f['language'],S_cycle_types=f['S_cycle_types'],prefix_WF=f['prefix_WF'],WN=2,
       scope='IID_UNIFORM32_REFERENCE_ONLY',seeded='PARTIAL',family_points=0,actual_key_bits=0,recovery_credit=0,
       denominator=str(K.DEN),cap_count=100000,letters=letters,worst_letter=worst,
       all_letter_one_proposal=K.product_interval(letters,'p'),all_letter_cap=K.product_interval(letters,'cap'),
       letter_streams='stipulated mutually independent reference streams',
       missing_bounds=None)
def distribution(intervals):
    if not intervals:return dict(n=0,range=None,missing_bounds=[0,1])
    a=sorted(Decimal(x[0]) for x in intervals);b=sorted(Decimal(x[1]) for x in intervals);n=len(a)
    return dict(n=n,min_bounds=[str(a[0]),str(b[0])],max_bounds=[str(a[-1]),str(b[-1])],
       median_order_bounds=[str(a[(n-1)//2]),str(b[n//2])],missing=0)
def summary(rows):
    groups=defaultdict(list)
    for r in rows:
        for name in ('pooled','language/'+r['language'],'prefix/'+str(r['prefix_WF']),
                     'language_prefix/'+r['language']+'/'+str(r['prefix_WF']),
                     'cycle/'+canonical(r['S_cycle_types'])):groups[name].append(r)
    result={}
    for key,rs in groups.items():
        result[key]=dict(frames=len(rs),letters=sum(len(r['letters']) for r in rs),
          worst_letter_p=distribution([r['letters'][r['worst_letter']]['p'] for r in rs]),
          worst_letter_cap=distribution([r['letters'][r['worst_letter']]['cap'] for r in rs]),
          worst_letter_cap_failure=distribution([r['letters'][r['worst_letter']]['cap_failure'] for r in rs]),
          all_letter_one_proposal=distribution([r['all_letter_one_proposal'] for r in rs]),
          all_letter_cap=distribution([r['all_letter_cap'] for r in rs]),missing=0,missing_probability_bounds=None)
    return result
def run(mode,outdir):
    entry('native_'+mode);require_controls();assert read(D/'FINITE.json')['passed']
    assert read(D/'INPUTS.json')['complete'];started=time.monotonic();outdir=Path(outdir);outdir.mkdir(parents=True,exist_ok=True)
    with (G/'frames/projections.jsonl').open() as f:frames=[json.loads(line) for line in f]
    frames.sort(key=lambda x:x['index']);assert [f['index'] for f in frames]==list(range(4096))
    selected=frames[:8] if mode=='pilot' else frames
    if mode=='full':assert read(D/'NATIVE_PILOT.json')['passed']
    rows=[]
    with (outdir/'probabilities.jsonl').open('w') as dest:
        for f in selected:
            r=measure(f);dest.write(canonical(r)+'\n');rows.append(r)
            if len(rows)%128==0:heartbeat();print('797_NATIVE_PROGRESS',len(rows),flush=True)
    elapsed=time.monotonic()-started;forecast=4*elapsed*4096/len(rows)+300
    passed=forecast<3300 and forecast<9300-(time.time()-START) if mode=='pilot' else len(rows)==4096
    ss=summary(rows);write(outdir/'all_strata.json',ss)
    compact={k:v for k,v in ss.items() if k=='pooled' or k.startswith('language/')}
    result=dict(mode=mode,passed=passed,coverage=len(rows),expected=4096,letters=sum(len(r['letters']) for r in rows),
       elapsed_s=elapsed,forecast_full_plus_validation_s=forecast,summary=compact,
       descriptive_strata=len(ss),full_strata_sha256=sha(outdir/'all_strata.json'),probability_table_sha256=sha(outdir/'probabilities.jsonl'),
       probability_table_bytes=(outdir/'probabilities.jsonl').stat().st_size,
       certified_arithmetic='exact p numerator / 2^768; directed100-digit Decimal cap and products',
       underflow_policy='expanded decimal exponents; exact zeros retained; rounded-one caps are bounded intervals',
       missing=4096-len(rows),missing_probability_bounds=[0,1] if mode=='pilot' else None,
       scope='posthoc saved-frame-dependent minimum-prefix descriptive iid reference; not a replacement prior',
       seeded_status='PARTIAL',family_points=0,actual_key_bits=0,recovery_credit=0)
    write(outdir/'summary.json',result);checkpoint('native_'+mode+'_complete',coverage=len(rows),forecast_s=forecast);return result
if __name__=='__main__':
    mode=sys.argv[1];r=run(mode,G/('native_'+mode));write(D/('NATIVE_PILOT.json' if mode=='pilot' else 'NATIVE.json'),r)
