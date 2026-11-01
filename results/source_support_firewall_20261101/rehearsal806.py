import faulthandler
faulthandler.enable()
print('ENTRY step806 rehearsal',flush=True)
import hashlib,json,time,resource
from pathlib import Path
import historical806 as historical
import fixtures806 as factory
import support806 as support
import report806 as reporting
import validate806 as validator
D=Path(__file__).resolve().parent

def run(directory):
    started=time.monotonic();g,prob,source=historical.load();extraction=time.monotonic()-started
    directory.mkdir(parents=True,exist_ok=False)
    records=[]
    for f in factory.fixtures(g['params']):
        p=f['p'];text=f['text']
        f['independent']=support.member(p,text)
        f['minimum']=support.member(p,text,minimum_only=True)
        f['compiled']=historical.compiled(p,text,source)
        f['fixed_only']=historical.compiled(p,text,source,enabled=False)
        weight=prob(p,text)
        f['probability_positive']=weight>0
        f['probability_fraction']=[str(weight.numerator),str(weight.denominator)]
        records.append(f)
    actual=reporting.totals(records)
    # Actual integrated records, no placeholder counts. Nine labels go all the way.
    for label in reporting.LABELS:
        payload={'label':label,'records':records,'local':{'counts':{}},'claimed':actual}
        wire=json.loads(json.dumps(payload));final=reporting.finalize(wire)
        rendered=reporting.render(final);parsed=reporting.parse(rendered)
        assert validator.validate(records,parsed,{},label)
        (directory/(label+'.md')).write_text(rendered)
    bad={'label':'SOURCE_SUPPORT_EQUIVALENCE','records':records,'local':{'counts':{}},'claimed':dict(actual,fixtures=0)}
    try:reporting.finalize(bad)
    except ValueError:pass
    else:raise AssertionError('lost counts survived')
    altered=json.loads(json.dumps(records));altered[0]['compiled']['member']=None
    try:reporting.finalize({'label':'SOURCE_SUPPORT_EQUIVALENCE','records':altered,'local':{'counts':{}}})
    except ValueError:pass
    else:raise AssertionError('cap promoted')
    (directory/'records.json').write_text(json.dumps(records,sort_keys=True)+'\n')
    receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'counts':actual,'labels':reporting.LABELS,'consumer_mutants_rejected':2,'extraction_wall_seconds':extraction,'wall_seconds':time.monotonic()-started,'self_cpu_seconds':resource.getrusage(resource.RUSAGE_SELF).ru_utime+resource.getrusage(resource.RUSAGE_SELF).ru_stime,'passed':True}
    (D/'PREFLIGHT.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2),flush=True)
    return records

if __name__=='__main__':run(D/'generated'/'preflight')
