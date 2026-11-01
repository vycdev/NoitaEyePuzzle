"""Frozen serial production consumer and controls. Every stage persists meters in finally."""
import sys,os,signal,faulthandler,time,resource,json,hashlib,traceback,copy
from pathlib import Path
faulthandler.enable(); print('ENTRY',sys.argv[1:],flush=True)
for timer in (signal.ITIMER_REAL,signal.ITIMER_VIRTUAL,signal.ITIMER_PROF): signal.setitimer(timer,0)
import schema,route_a,route_b,literal_c
D=Path(__file__).resolve().parent
G=D/'generated'

class Meter:
    def __init__(self): self.values={k:0 for k in ('occ','coord','scalar','bytes')}
    def add(self,k,n): self.values[k]+=n
    def within(self,cap): return all(self.values[k]<=cap[k] for k in self.values)

def save(path,value,m):
    raw=schema.encode(value,m); path.write_bytes(raw); m.add('bytes',len(raw))
    return raw

def production(route,mode,out,m,scope='full',fault=None,report_fault=None,cap=None):
    out.mkdir(parents=True,exist_ok=False)
    specs=[] if scope=='empty' or cap==0 else list(schema.recipes(m))
    # cap0 is a genuine constructor admission cap, before ANY row is built.
    if cap==0: specs=[]; scope='cap0'
    rows=[route.build(s,mode,m,fault) for s in specs]
    pairs,summary=route.finish(rows,m)
    verdict='INCOMPLETE' if scope!='full' else ('PHYSICAL_SOURCE_ERROR' if summary['bad'] else 'VALID')
    report=dict(mode=mode,scope=scope,completion='COMPLETE' if scope=='full' else 'INCOMPLETE',verdict=verdict,rows=rows,pairs=pairs,summary=summary)
    if report_fault:
        if report_fault=='omitted': report['rows'].pop(1)
        elif report_fault=='duplicate': report['rows'][1]=copy.deepcopy(report['rows'][2])
        elif report_fault=='empty_rows': report['rows']=[]
        elif report_fault=='epsilon': report['rows']=[r for r in rows if r['spec']['source']]
        elif report_fault=='false_witness': report['pairs'][0]['wire_equal']=not report['pairs'][0]['wire_equal']
        elif report_fault=='false_verdict': report['verdict']='PHYSICAL_SOURCE_ERROR'
        elif report_fault=='false_summary': report['summary']['events']+=1
        elif report_fault=='false_completion': report['completion']='INCOMPLETE'
        else: raise ValueError('unknown report fault')
    save(out/'physical.json',[dict(id=r['spec']['id'],physical=r['physical']) for r in rows],m)
    save(out/'inverse.json',[dict(id=r['spec']['id'],inverse=r['inverse'],replay=r['replay']) for r in rows],m)
    save(out/'observer.json',[dict(id=r['spec']['id'],observer=r['observer']) for r in rows],m)
    save(out/'decision.json',dict(verdict=report['verdict'],completion=report['completion'],pairs=report['pairs'],summary=report['summary']),m)
    raw=save(out/'report.json',report,m)
    readback=(out/'report.json').read_bytes(); m.add('bytes',len(readback))
    parsed=schema.parse(readback,m)
    save(out/'parsed.json',parsed,m)
    c_result=literal_c.check(parsed,mode,m,scope)
    save(out/'C.json',c_result,m)
    seals={}
    for name in ('physical','inverse','observer','decision','report','parsed','C'):
        data=(out/(name+'.json')).read_bytes(); m.add('bytes',len(data))
        seals[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    save(out/'SEAL.json',seals,m)
    return dict(c_result=c_result,seals=seals,summary=summary,scope=scope)

def controls(m):
    results=[]; root=G/'controls'; root.mkdir(exist_ok=False)
    def require(label,condition,kind,detail):
        results.append(dict(control=label,passed=bool(condition),kind=kind,detail=detail))
        save(D/'CONTROLS_PROGRESS.json',results,m)
        if not condition: raise RuntimeError('required control failed: '+label)
    # All controls traverse the complete physical/report/parser/C production route.
    baseline=production(route_a,'original',root/'baseline',m)
    require('baseline',baseline['c_result']['ok'],'semantic',baseline['c_result']['summary'])
    baseline_bytes=(root/'baseline'/'report.json').read_bytes(); m.add('bytes',len(baseline_bytes))
    report=schema.parse(baseline_bytes,m)
    zeros=[r for r in report['rows'] if r['spec']['source'] and set(r['spec']['source'])=={0}]
    require('epsilon',sum(not r['spec']['source'] and not r['physical']['y'] and not r['inverse']['source'] and not r['replay']['y'] for r in report['rows'])==12,'semantic',12)
    require('zero_unchanged',bool(zeros) and all(all(r['observer'].values()) for r in zeros),'semantic',len(zeros))
    # Naming is a whole carrier rule, not a relabel of only witness endpoints.
    require('whole_rule_naming',all(r['physical']['y']==[q if r['spec']['name']=='identity' else (q**3+7)%r['spec']['N'] for q in r['physical']['q']] for r in report['rows']),'semantic',140)
    for scope in ('empty','cap0'):
        answer=production(route_a,'original',root/scope,m,scope=scope,cap=0 if scope=='cap0' else None)
        require(scope,answer['c_result']['ok'] and answer['c_result']['semantic']=='incomplete' and answer['summary']['rows']==0,'incomplete',answer['summary'])
    for fault in ('reset','action','inverse','naming'):
        answer=production(route_a,'original',root/fault,m,fault=fault)
        require(fault,not answer['c_result']['ok'] and bool(answer['c_result']['errors']),'physical_semantic',answer['c_result']['errors'][:3])
    for fault in ('omitted','duplicate','empty_rows','epsilon','false_witness','false_verdict','false_summary','false_completion'):
        answer=production(route_a,'original',root/fault,m,report_fault=fault)
        require(fault,not answer['c_result']['ok'] and bool(answer['c_result']['errors']),'semantic',answer['c_result']['errors'][:3])
    # Syntax rejection is reported separately; it earns no physical/semantic credit.
    raw=(root/'baseline'/'report.json').read_bytes(); m.add('bytes',len(raw))
    for label,data in [('malformed',raw[:-2]),('trailing',raw+b'{}'),('duplicate_key',b'{"rows":[],"rows":[]}')]:
        rejected=False
        try: schema.parse(data,m)
        except (ValueError,json.JSONDecodeError): rejected=True
        require(label,rejected,'syntax_only',len(data))
    return dict(ok=True,controls=results)

def run(stage,m):
    if stage=='controls': return controls(m)
    if stage in schema.STAGES:
        route=route_b if stage in ('coldB','mainB') else route_a
        mode=stage if stage in ('M1','M2') else 'original'
        target=G/stage
        if target.exists(): raise RuntimeError('absent storage required: '+stage)
        result=production(route,mode,target,m)
        if not result['c_result']['ok']: raise RuntimeError('C gate failed')
        if mode=='original':
            if result['summary']['bad']!=0: raise RuntimeError('lawful effect gate')
        elif result['summary']['bad']==0: raise RuntimeError('mutant effect gate')
        return result
    if stage in ('pilot_compare','compare'):
        comparisons={}
        for left,right in ([('coldA','coldB')] if stage=='pilot_compare' else [('coldA','mainA'),('mainA','mainB')]):
            flags={}
            for stream in ('physical','inverse','observer','decision','report','parsed','C','SEAL'):
                x=(G/left/(stream+'.json')).read_bytes(); y=(G/right/(stream+'.json')).read_bytes()
                m.add('bytes',len(x)+len(y)); m.add('scalar',len(x)+len(y)); flags[stream]=x==y
                # Semantic equality is separate from whole-byte comparison, and paid.
                a=schema.parse(x,m,report_object=False); b=schema.parse(y,m,report_object=False)
                flags[stream+'_semantic']=not literal_c.compare(a,b,m)
            comparisons[left+'/'+right]=flags
        if not all(all(x.values()) for x in comparisons.values()): raise RuntimeError('stream comparison failed')
        return dict(ok=True,comparisons=comparisons)
    raise ValueError(stage)

if __name__=='__main__':
    stage=sys.argv[1]; meter=Meter(); started=time.monotonic(); cpu0=time.process_time()
    cap=schema.LIMITS if stage in schema.STAGES else schema.FIXED['controls' if stage=='controls' else 'comparison']
    receipt=dict(stage=stage,start_utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),status='FAILED',result=None)
    error=None
    try:
        receipt['result']=run(stage,meter)
        if not meter.within(cap): raise RuntimeError('component counter cap')
        if time.process_time()-cpu0>cap['cpu']: raise RuntimeError('component CPU cap')
        receipt['status']='PASS'
    except BaseException as exc:
        error=exc; receipt['exception']=repr(exc); receipt['traceback']=traceback.format_exc()
    finally:
        receipt['meters']=meter.values; receipt['elapsed']=time.monotonic()-started
        receipt['measured_cpu']=time.process_time()-cpu0
        receipt['charged']=dict(cap) if error else dict(meter.values,cpu=cap['cpu'])
        # Persistence bypasses failing meter; its bounded bytes/CPU are in fixed infrastructure.
        (D/(stage+'_RECEIPT.json')).write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
        print(json.dumps(dict(stage=stage,status=receipt['status'],meters=meter.values,cpu=receipt['measured_cpu'])),flush=True)
    if error: raise SystemExit(1)
