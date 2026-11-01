import sys, os, time, signal, resource, copy, importlib
from pathlib import Path
# Bootstrap guarantees this explicit task module path, never cwd-based imports.
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common import *
entry()

CONTROL_ROUTES=('baseline','epsilon','zero','naming','empty_domain','cap0','physical','inverse','omit','duplicate','omit_epsilon','verdict','summary','report_source','report_omit','truncate','suffix','cap_complete','reset')
LAWFUL=set(CONTROL_ROUTES[:6])

def pipeline(screen,ss,eng,m,out,scope='FULL',mutant='none',fault='baseline'):
    status='INCOMPLETE' if fault=='cap0' else 'COMPLETE'
    actual_ss=[] if fault in ('cap0','cap_complete') else ss
    rows=construct(screen,actual_ss,eng,m,mutant)
    if fault=='physical' and rows:
        nonempty=next(r for r in rows if r['source'] and r['kind']=='word'); c=nonempty['cfg']
        bad='M1'
        nonempty['wire'],nonempty['states']=eng.encode(screen,c,nonempty['source'],m,bad)
        nonempty['decoded']=eng.decode(screen,c,nonempty['wire'],m)
        nonempty['replay'],_=eng.encode(screen,c,nonempty['decoded'],m)
        if screen==1:
            # Preserve the actual old calibration; learned source must consume
            # the faulty physical body, not a made-up metadata claim.
            cal=[r for r in rows if r['kind'] in ('anchor','probe')]
            key=eng.learn(c,cal,m); nonempty['learned']=eng.unlearn(c,nonempty['wire'],key,m)
            nonempty['learned_replay']=eng.relearn(c,nonempty['learned'],key,m)
    if fault=='inverse':
        r=next(r for r in rows if r['source']); r['decoded'][0]=(r['decoded'][0]+1)%r['cfg']['A']
    if fault=='omit': rows.pop()
    if fault=='duplicate': rows.append(copy.deepcopy(rows[-1]))
    if fault=='omit_epsilon': rows=[r for r in rows if r['source']]
    if fault=='reset': rows[0]['states'][0][0]=1
    summary=eng.observe(screen,rows,status,m)
    if fault=='verdict': summary['verdict']='FAIL'
    if fault=='summary': summary['events']+=1
    doc=render(screen,scope,status,rows,summary,m)
    if fault=='report_source':
        lines=doc.splitlines()
        for i,line in enumerate(lines):
            if line.startswith('ROW '):
                r=__import__('json').loads(line[4:])
                if r['source']:
                    r['source'][0]=(r['source'][0]+1)%r['cfg']['A']; lines[i]='ROW '+blob(r).rstrip(); break
        doc='\n'.join(lines)+'\n'
    if fault=='report_omit':
        lines=doc.splitlines(); j=next(i for i,x in enumerate(lines) if x.startswith('ROW ')); lines.pop(j); doc='\n'.join(lines)+'\n'
    if fault=='truncate': doc=doc[:-4]
    if fault=='suffix': doc+='EXTRA\n'
    parsed=parse(doc,m)
    import consumer_c
    expect=[] if fault=='cap0' else ss
    consumed=consumer_c.consume(screen,parsed,expect,status,scope,m)
    streams={'physical.json':rows,'observer.json':summary,'decision.json':dict(decisions=summary['decisions'],verdict=summary['verdict']),'parsed.json':parsed,'consumer.json':consumed}
    out.mkdir(parents=True,exist_ok=False)
    for name,o in streams.items(): (out/name).write_bytes(m.encoded(o))
    (out/'report.md').write_text(doc)
    m.add(bytes=len(doc.encode()))
    hashes={}
    for n in STREAMS:
        data=(out/n).read_bytes(); m.add(bytes=len(data)); hashes[n]=dict(bytes=len(data),sha256=digest(data))
    return dict(screen=screen,summary=summary,consumer=consumed,streams=hashes)

def gate(screen,ss,rows,summary,m):
    errs=[]
    if summary['inverse_bad'] or summary['replay_bad'] or summary['doubles']: errs.append('lawful-inverse-replay-double')
    if summary['rows']!=len(ss): errs.append('domain')
    by={r['id']:r for r in rows}
    if screen==1:
        # All actual matching calibration transcripts, including every label.
        groups={}
        for r in rows:
            c=r['cfg']; key=(c['N'],c['A'],c['name'],r['kind'],tuple(r['source']))
            if r['kind'] in ('anchor','probe'): groups.setdefault(key,[]).append(r['wire'])
        for wires in groups.values():
            m.add(labels=sum(map(len,wires)),pairs=1)
            if len(wires)!=2 or wires[0]!=wires[1]: errs.append('calibration-null-mismatch')
        for gid,value in summary['decisions'].items():
            if value!=('ADDITIVE' if gid.endswith('/ADD') else 'STATEFUL_COUNTERFEIT'): errs.append('active-power')
        for r in rows:
            if r['cfg']['law']=='SWAP' and r['source']==[0,1] and r['kind']=='word' and r['learned']==r['source']: errs.append('01-witness')
    else:
        for gid,value in summary['decisions'].items():
            if value!=('COLLISION' if gid.endswith('/DIFF') else 'LOCAL'): errs.append('window-power')
    return dict(pass_gate=not errs,errors=sorted(set(errs)))

def run_catalogue(variant,out,mutant):
    eng=importlib.import_module('engine_'+variant.lower()); m=Meter(); results=[]
    for screen in (1,2):
        ss=specs(screen); m.add(occ=2*len(ss)); r=pipeline(screen,ss,eng,m,out/f's{screen}',mutant=mutant)
        physical_data=(out/f's{screen}/physical.json').read_bytes(); m.add(bytes=len(physical_data))
        rows=__import__('json').loads(physical_data); m.tree(rows)
        r['gate']=gate(screen,ss,rows,r['summary'],m) if mutant=='none' else dict(pass_gate=(r['consumer']['physical_bad']>0 and r['consumer']['source_bad']>0 and r['consumer']['empty_retained']==12 and r['consumer']['unaffected']>12 and r['consumer']['semantic_rows']==len(ss) and not r['consumer']['parser_errors']),errors=[])
        m.add(occ=len(ss))  # Full paid verification allowance for the final gate.
        if mutant=='none' and not r['consumer']['valid']: r['gate']['pass_gate']=False; r['gate']['errors'].append('consumer')
        results.append(r)
    save(out/'receipt.json',dict(variant=variant,mutant=mutant,results=results,meter=m.d,utc=utc()))
    if not all(x['gate']['pass_gate'] for x in results): raise RuntimeError('REQUIRED_CATALOGUE_GATE_FAILED')

def run_controls(out):
    import engine_a
    m=Meter(); receipts=[]
    for screen in (1,2):
        for fault in CONTROL_ROUTES:
            ss=mini(screen,fault); m.add(occ=2*len(ss)); r=pipeline(screen,ss,engine_a,m,out/f's{screen}_{fault}',scope='MICRO',fault=fault)
            valid=r['consumer']['valid']; expected=fault in LAWFUL
            ok=valid==expected
            if fault=='cap0': ok=ok and not r['consumer']['complete'] and r['summary']['verdict']=='INCOMPLETE'
            if fault=='physical': ok=ok and r['consumer']['physical_bad']>0
            receipts.append(dict(screen=screen,route=fault,expected_valid=expected,pass_gate=ok,summary=r['summary'],consumer=r['consumer']))
    save(out/'receipt.json',dict(controls=receipts,meter=m.d,utc=utc()))
    if not all(x['pass_gate'] for x in receipts): raise RuntimeError('REQUIRED_CONTROL_FAILED')

def compare(left,right,out):
    m=Meter(); compared=[]; ok=True
    for screen in (1,2):
        for name in STREAMS:
            a=(left/f's{screen}'/name).read_bytes(); b=(right/f's{screen}'/name).read_bytes(); m.add(bytes=len(a)+len(b))
            same=(a==b); ok=ok and same
            # Entire JSON semantic trees are compared as well as full bytes.
            semantic=(__import__('json').loads(a)==__import__('json').loads(b)) if name.endswith('.json') else same
            if name.endswith('.json'): m.tree(__import__('json').loads(a)); m.tree(__import__('json').loads(b))
            compared.append(dict(screen=screen,file=name,bytes=len(a),equal=same,semantic_equal=semantic,sha256=digest(a)))
    save(out,dict(pass_gate=ok,streams=compared,meter=m.d,utc=utc()))
    if not ok: raise RuntimeError('FULL_STREAM_COMPARISON_FAILED')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='probe':
        signal.signal(signal.SIGTERM,lambda *_:sys.exit(130)); print('PROBE_READY852',flush=True); signal.pause()
    elif mode=='controls': run_controls(Path(sys.argv[2]))
    elif mode=='catalogue': run_catalogue(sys.argv[2],Path(sys.argv[3]),sys.argv[4])
    elif mode=='compare': compare(Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    else: raise ValueError(mode)
