"""Sole serial scientific worker. Never reads another catalogue directory."""
import importlib
import json
import sys
from runtime import ROOT,Meter,entry,write,canonical,digest,scalar_count,clock

def parse_entire(data):
    obj=json.loads(data)
    if type(obj)!=dict:raise ValueError('report object required')
    return obj

def run(label,which,mode):
    target=ROOT/'generated'/label
    if target.exists():raise RuntimeError('storage must be absent: '+label)
    target.mkdir();meter=Meter(label);streams={}
    try:
        with meter.stage('prepare'):
            route=importlib.import_module('route_'+which.lower())
            import check_c
        with meter.stage('physical'):physical=route.physical(mode)
        with meter.stage('inverse'):inverse=route.inverse(physical)
        with meter.stage('observer'):observer=route.observe(physical,inverse)
        with meter.stage('graph'):certificate=route.graph(mode)
        with meter.stage('report'):
            decision=route.decision(physical,inverse,observer,certificate)
            report={'schema':861,'mode':mode,'complete':True,'physical':physical,
                    'inverse':inverse,'observer':observer,'certificate':certificate,'decision':decision}
            streams={'physical':canonical(physical),'inverse':canonical(inverse),'observer':canonical(observer),
                     'decision':canonical(decision),'certificate':canonical(certificate),'report':canonical(report)}
            for key,value in streams.items():(target/(key+'.json')).write_bytes(value)
        with meter.stage('parser') as rec:
            parsed=parse_entire((target/'report.json').read_bytes()) # parser pass ONE
            rec['scalar_nodes']=scalar_count(parsed)
            if rec['scalar_nodes']>450000:raise RuntimeError('report scalar schema bound')
            streams['parsed']=canonical(parsed);(target/'parsed.json').write_bytes(streams['parsed'])
        with meter.stage('checker') as rec:
            checked=check_c.check_bytes((target/'report.json').read_bytes(),mode) # pass TWO, full C rebuild
            rec['scalar_nodes']=checked['visits']
            streams['C']=canonical(checked);(target/'C.json').write_bytes(streams['C'])
            if not checked['ok']:raise RuntimeError('required full C failure: '+str(checked))
        with meter.stage('witness') as rec:
            witness=parse_entire((target/'report.json').read_bytes()) # pass THREE, explicitly FUNDED
            rec['scalar_nodes']=scalar_count(witness)
            failures=[dict(index=i,bad=v['bad']) for i,v in enumerate(witness['inverse']) if v['bad']]
            streams['witness']=canonical({'decision':witness['decision'],'failures':failures})
            (target/'witness.json').write_bytes(streams['witness'])
        with meter.stage('seal') as rec:
            rec['serialized_bytes']=sum(len(x) for x in streams.values())
            # Full write/read/hash counts, never just the logical payload size.
            if rec['serialized_bytes']*4>60000000:raise RuntimeError('stream byte bound')
            manifest={k:digest(v) for k,v in sorted(streams.items())}
            for k,v in streams.items():
                if (target/(k+'.json')).read_bytes()!=v:raise RuntimeError('seal reread mismatch')
            write(target/'SEAL.json',manifest)
            write(ROOT/(label.upper()+'.json'),{'route':which,'mode':mode,'status':'COMPLETE',
                'seal':manifest,'decision':decision,'C':checked,'streams':len(streams)})
    except BaseException as e:
        write(ROOT/(label.upper()+'_FAILURE.json'),{'label':label,'error':repr(e),'meters':meter.records})
        raise

if __name__=='__main__':
    entry()
    if sys.argv[1]=='probe':
        import signal
        signal.pause()
    else:run(*sys.argv[1:])
