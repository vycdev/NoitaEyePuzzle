from common801 import *
from collections import defaultdict,Counter
from observer801 import observe
from model801 import engine,incidence,orders
from domain801 import domain,THRESHOLDS,COUNTS
from validate801 import compare,validate_row

def record(identity,L,s,result,increments):
    return dict(id=identity,L=L,s=s,
      literal={k:result['literal'][k] for k in ('R','J','M','largest','parts')},
      forced={k:result['forced_metrics'][k] for k in ('R','J','M','largest','parts')},
      runs=result['runs'],categories={k:sorted(v) for k,v in result['categories'].items()},
      increments=increments)

def run(mode):
    out=G/mode;out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();count=0;constructs=0;sha=hashlib.sha256();aggregate={}
    last_checkpoint=start
    with (out/'catalogue.jsonl').open('w') as f:
        for identity,case in domain(1 if mode=='pilot' else None):
            constructs+=1
            for L,s in THRESHOLDS:
                observed=observe(case['bodies'],L,s);result=engine(case,L,s)
                truth=compare(case,L,s,observed,result)
                assert incidence(case,result['forced'],result['edges']-result['forced'])==truth['literal']['parts']
                increments=orders(result)
                rec=record(identity,L,s,result,increments)
                line=canonical(rec)+'\n';f.write(line);sha.update(line.encode());count+=1
                key=f'{len(case["bodies"])}:L{L}:s{s}'
                if key not in aggregate:
                    aggregate[key]=dict(id=key,R=0,J=0,M=0,largest=0,evaluations=0,
                       context_cases=0,shared_cases=0,residual_only_cases=0,mixed_cases=0,
                       order_dependent_cases=0,forced_literal_different=0)
                a=aggregate[key];a['evaluations']+=1
                for k in ('R','J','M'):a[k]+=observed[k]
                a['largest']=max(a['largest'],observed['largest'])
                a['context_cases']+=bool(result['categories']['C'])
                a['shared_cases']+=bool(result['categories']['B'])
                a['residual_only_cases']+=bool(result['edges']) and result['edges']==result['categories']['O']
                a['mixed_cases']+=sum(bool(result['categories'][k]) for k in ('F','C','B','O'))>1
                a['order_dependent_cases']+=any(len(v)>1 for v in increments.values())
                a['forced_literal_different']+=truth['literal']['parts']!=truth['forced_metrics']['parts']
            if time.monotonic()-last_checkpoint>=30:
                checkpoint(mode+'_progress_'+str(constructs));last_checkpoint=time.monotonic()
    expected=COUNTS['pilot_evaluations'] if mode=='pilot' else COUNTS['evaluations']
    assert count==expected
    assert constructs==(COUNTS['pilot_constructs'] if mode=='pilot' else COUNTS['constructs'])
    rows=[dict(a,label='THEOREM_COMPLETE') for a in aggregate.values()]
    table=render(rows);(out/'TABLE.md').write_text(table)
    for parsed,row in zip(parse(table),rows):
        assert all(parsed[k]==row[k] for k in parsed)
    summary=dict(mode=mode,evaluations=count,constructs=constructs,rows=rows,
       catalogue_sha256=sha.hexdigest(),elapsed_seconds=time.monotonic()-start,
       no_population_claim=True,all_24_orders=True,incidence_exact=True)
    save(out/'SUMMARY.json',summary)
    return summary

if __name__=='__main__':
    mode=sys.argv[1]
    checkpoint('stage3_'+mode+'_before')
    assert read(D/'CONTROLS.json')['pass_all']
    if mode=='full':assert read(D/'PILOT.json')['decision']=='THEOREM_COMPLETE'
    result=run(mode)
    if mode=='pilot':
        state=passing()
        state['sensitive']=any(r['context_cases'] for r in result['rows']) and any(r['shared_cases'] for r in result['rows'])
        forecast=2*2*result['elapsed_seconds']*COUNTS['evaluations']/COUNTS['pilot_evaluations']
        now=datetime.datetime.now(datetime.timezone.utc)
        remaining=10800-(now-START).total_seconds()
        state['budget']=forecast<=2400 and forecast+2400+1800<remaining
        result.update(forecast_full_plus_empty_factor2_seconds=forecast,
          remaining_seconds=remaining,decision=finalizer(state),counts=COUNTS)
        save(D/'PILOT.json',result)
    else:save(D/'CATALOGUE.json',result)
    checkpoint('stage3_'+mode+'_after')
