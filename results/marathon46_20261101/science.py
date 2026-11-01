print('M46_ENTRY', flush=True)
import os, sys, signal, faulthandler
faulthandler.enable()
signal.alarm(0)
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_k] = '1'
import json, itertools, collections, hashlib, resource, time, copy

class Meter:
    def __init__(self): self.rows=0; self.labels=0
    def body(self,n): self.rows+=1; self.labels+=n
    def check(self,n): self.labels+=n
M=Meter()
def dump(path,obj): path.write_text(json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n')
def named(v,n,k): return n-1-v if k else v
def words(a,l):
    for d in range(l+1): yield from itertools.product(range(a),repeat=d)

def step_a(n,a,law,p,x,fault=''):
    M.check(1)
    if law=='CY': return (p+x+(0 if fault=='wrong_step' else 1))%n
    return x+(x>=p)
def table_b(n,a,law):
    if law=='CY': return [[list(range(p+1,n))+list(range(p+1))][0][:a] for p in range(n)]
    return [[v for v in range(n) if v!=p][:a] for p in range(n)]
def source1(n,a,law,kind,z,engine):
    M.body(0)
    tab=table_b(n,a,law)
    if kind=='avoid':
        p=0; s=[]
        for _ in range(2*n):
            if engine=='A':
                x=next(x for x in range(a) if step_a(n,a,law,p,x)!=z)
                p=step_a(n,a,law,p,x)
            else:
                x=next(i for i,v in enumerate(tab[p]) if v!=z); p=tab[p][x]; M.check(a+1)
            s.append(x)
        return s
    todo=collections.deque([(0,[])])
    seen={0}
    while todo:
        p,s=todo.popleft()
        for x in range(a):
            v=step_a(n,a,law,p,x) if engine=='A' else tab[p][x]
            if engine=='B': M.check(1)
            if v==z: return s+[x]+[0]*(2*n-len(s)-1)
            if v not in seen: seen.add(v); todo.append((v,s+[x]))
    raise ValueError('NO_POSITIVE_SUPPORT')

def enc1(s,n,a,law,k,engine,fault=''):
    M.body(len(s)); p=int(fault=='wrong_reset'); out=[]; tab=table_b(n,a,law) if engine=='B' else None
    for x in s:
        p=step_a(n,a,law,p,x,fault) if engine=='A' else tab[p][x]
        out.append(named(p,n,k))
    return out
def dec1(w,n,a,law,k,engine):
    M.body(len(w)); p=0; s=[]
    tab=table_b(n,a,law) if engine=='B' else None
    for v in w:
        u=named(v,n,k)
        if not 0<=u<n or u==p: return None
        if engine=='A': x=(u-p-1)%n if law=='CY' else u-(u>p)
        else:
            if u not in tab[p]: return None
            x=tab[p].index(u)
        if not 0<=x<a: return None
        s.append(x); p=u
    return s

def enc2(s,n,a,q,law,k,engine,fault=''):
    data=s+[0]; M.body(len(data))
    if engine=='B':
        prev=[0]+data[:-1]
        tags=[(t+(prev[t] if law=='L' else 0))%q for t in range(len(data))]
        return [named(q*x+tag,n,k) for x,tag in zip(data,tags)]
    out=[]; b=0
    for t,x in enumerate(data):
        tag=(t+(b if law=='L' and fault!='unlink' else 0))%q
        out.append(named(q*x+tag,n,k)); b=x
    return out
def dec2(w,n,a,q,law,k,engine,fault=''):
    M.body(len(w))
    if fault=='accept_all': return [named(v,n,k)//q for v in w[:-1]]
    raw=[named(v,n,k) for v in w]
    if not raw or any(v<0 or v>=a*q for v in raw): return None
    data=[v//q for v in raw]
    if engine=='B':
        tags=[v%q for v in raw]; prev=[0]+data[:-1]
        if any(tags[t]!=(t+(prev[t] if law=='L' else 0))%q for t in range(len(raw))): return None
    else:
        b=0
        for t,v in enumerate(raw):
            if v%q!=(t+(b if law=='L' else 0))%q: return None
            b=v//q
    if fault!='no_terminal' and data[-1]!=0: return None
    return data[:-1]

def recipes1(small=False):
    if small:
        for k in (0,1):
            for law in ('CY','SO'):
                for i,s in enumerate(([],[0,0],[0,1])):
                    yield dict(id=f'S1c/{k}/{law}/w{i}',screen=1,n=3,a=2,law=law,k=k,kind='word',s=s,z=-1)
                for kind in ('avoid','hit'):
                    yield dict(id=f'S1c/{k}/{law}/{kind}',screen=1,n=3,a=2,law=law,k=k,kind=kind,s=None,z=0)
        return
    for n,a in ((3,2),(4,3),(83,27),(83,30)):
        for k in (0,1):
            for law in ('CY','SO'):
                stem=f'S1/{n}/{a}/{k}/{law}'
                if n<83:
                    for i,s in enumerate(words(a,3)):
                        yield dict(id=f'{stem}/w{i}',screen=1,n=n,a=a,law=law,k=k,kind='word',s=list(s),z=-1)
                for z in (range(n) if n<83 else (0,1,a)):
                    for kind in ('avoid','hit'):
                        yield dict(id=f'{stem}/{kind}/{z}',screen=1,n=n,a=a,law=law,k=k,kind=kind,s=None,z=z)
def recipes2(small=False):
    cells=((6,3,2),(9,3,3)) if small else ((6,3,2),(9,3,3),(83,27,3),(83,30,2))
    for n,a,q in cells:
        names=(0,) if n==83 else (0,1)
        sources=([0],[2]) if small else (([0,1],[0,q]) if n==83 else words(a,2))
        sources=list(sources)
        for k in names:
            for law in ('L','U'):
                for i,s in enumerate(sources):
                    yield dict(id=f'S2/{n}/{a}/{q}/{k}/{law}/{i}',screen=2,n=n,a=a,q=q,law=law,k=k,s=list(s))

def construct(engine='A',small=False,fault=''):
    rows=[]
    for r0 in recipes1(small):
        r=dict(r0)
        kind='hit' if fault=='wrong_avoid' and r['kind']=='avoid' else r['kind']
        s=r['s'] if r['kind']=='word' else source1(r['n'],r['a'],r['law'],kind,r['z'],engine)
        r['s']=s
        w=enc1(s,r['n'],r['a'],r['law'],r['k'],engine,fault)
        d=dec1(w,r['n'],r['a'],r['law'],r['k'],engine)
        r.update(w=w,d=d,reencrypt=(d is not None and enc1(d,r['n'],r['a'],r['law'],r['k'],engine)==w))
        rows.append(r)
    for r0 in recipes2(small):
        r=dict(r0); n,a,q,law,k=(r[x] for x in ('n','a','q','law','k'))
        w=enc2(r['s'],n,a,q,law,k,engine,fault)
        d=dec2(w,n,a,q,law,k,engine,fault)
        re=(d is not None and enc2(d,n,a,q,law,k,engine)==w)
        r.update(w=w,d=d,reencrypt=re,kind='base',pos=-1,replacement=-1)
        rows.append(r)
        for pos in range(len(w)):
            for v in range(n):
                if v==w[pos]: continue
                z=dict(r); z['id']=r['id']+f'/e/{pos}/{v}'; z['kind']='edit'; z['pos']=pos; z['replacement']=v
                z['w']=w[:]; z['w'][pos]=v
                z['d']=dec2(z['w'],n,a,q,law,k,engine,fault); z['reencrypt']=None
                rows.append(z)
    return dict(version=1,domain='small' if small else 'full',status='EXACT',rows=rows)

def observe(obj):
    out={'rows':len(obj['rows']),'s1_avoid':0,'s1_zero':0,'s1_hit':0,'s1_positive':0,'s1_words':0,'errors':0,'s2':{}}
    prefix={}; pairs={}
    for r in obj['rows']:
        M.body(len(r['w']))
        if r['screen']==1:
            if r['d']!=r['s'] or not r['reencrypt'] or any(x==y for x,y in zip(r['w'],r['w'][1:])): out['errors']+=1
            if r['kind']=='word': out['s1_words']+=1
            else:
                key='s1_'+r['kind']; out[key]+=1
                c=r['w'].count(named(r['z'],r['n'],r['k']))
                if r['kind']=='avoid': out['s1_zero']+=c==0
                else: out['s1_positive']+=c>0
            for t in range(1,len(r['s'])+1):
                key=(r['n'],r['a'],r['k'],r['law'],tuple(r['s'][:t]))
                val=r['w'][t-1]; M.check(1)
                if key in prefix and prefix[key]!=val: out['errors']+=1
                prefix[key]=val
        else:
            key=f"{r['n']}/{r['a']}/{r['q']}/{r['k']}/{r['law']}"
            c=out['s2'].setdefault(key,dict(base=0,edits=0,accepted=0,rejected=0))
            if r['kind']=='base':
                c['base']+=1
                if r['d']!=r['s'] or not r['reencrypt'] or any(x==y for x,y in zip(r['w'],r['w'][1:])): out['errors']+=1
                # Matched L/U source/reset/length and first output, all adjacent partitions.
                pkey=(r['n'],r['a'],r['q'],r['k'],tuple(r['s']))
                val=(len(r['w']),r['w'][0],tuple(x!=y for x,y in zip(r['w'],r['w'][1:])))
                if pkey in pairs and pairs[pkey]!=val: out['errors']+=1
                pairs[pkey]=val
            else:
                c['edits']+=1; c['accepted' if r['d'] is not None else 'rejected']+=1
    return out
def verdict(obj,summary):
    if obj['status']!='EXACT' or not obj['rows']: return 'INCOMPLETE'
    if summary['errors'] or summary['s1_avoid']!=summary['s1_zero'] or summary['s1_hit']!=summary['s1_positive']: return 'FAILED_CONTROL'
    return 'CONTRACTS_COMPLETE'
def render(obj,summary,decision):
    lines=['# M46 full report v1',json.dumps({k:v for k,v in obj.items() if k!='rows'},sort_keys=True),'```jsonl']
    lines.extend(json.dumps(r,sort_keys=True,separators=(',',':')) for r in obj['rows'])
    lines+=['```','SUMMARY '+json.dumps(summary,sort_keys=True,separators=(',',':')),'DECISION '+decision,'END M46']
    return '\n'.join(lines)+'\n'
def parse(text):
    lines=text.splitlines()
    if len(lines)<7 or lines[0]!='# M46 full report v1' or lines[2]!='```jsonl' or lines[-1]!='END M46': raise ValueError('REPORT_STRUCTURE')
    end=lines.index('```',3)
    if len(lines)!=end+4: raise ValueError('REPORT_TAIL')
    obj=json.loads(lines[1]); obj['rows']=[json.loads(x) for x in lines[3:end]]
    M.check(sum(len(r['w']) for r in obj['rows']))
    return obj,json.loads(lines[end+1].removeprefix('SUMMARY ')),lines[end+2].removeprefix('DECISION ')

def expected_specs(small):
    specs=[]
    for r in recipes1(small): specs.append(r)
    for r in recipes2(small):
        base=dict(r,kind='base',pos=-1,replacement=-1); specs.append(base)
        # independent positional baseline for the complete substitution menu
        data=r['s']+[0]; q=r['q']; n=r['n']; k=r['k']; prev=[0]+data[:-1]
        w=[named(q*x+(i+(prev[i] if r['law']=='L' else 0))%q,n,k) for i,x in enumerate(data)]
        M.body(len(w))
        for pos in range(len(w)):
            for v in range(n):
                if v!=w[pos]: specs.append(dict(r,id=r['id']+f'/e/{pos}/{v}',kind='edit',pos=pos,replacement=v))
    return specs

def consumer(report):
    errors=[]
    try: obj,summ,decision=parse(report)
    except Exception as e: return dict(ok=False,entered=True,errors=['PARSE:'+str(e)])
    small=obj['domain']=='small'
    if obj['status']!='EXACT':
        return dict(ok=decision=='INCOMPLETE',entered=True,incomplete=True,errors=[] if decision=='INCOMPLETE' else ['CAP_AS_EXACT'])
    specs=expected_specs(small)
    if [r['id'] for r in obj['rows']]!=[r['id'] for r in specs]: errors.append('COMPLETE_IDS')
    specmap={r['id']:r for r in specs}
    for r in obj['rows']:
        M.body(len(r['w']))
        spec=specmap.get(r['id'])
        if not spec: errors.append('UNKNOWN_ID'); continue
        if any(r.get(key)!=val for key,val in spec.items() if key!='s') or (spec['s'] is not None and spec['s']!=r['s']): errors.append('RECIPE_METADATA')
        n,a,k=(r[x] for x in ('n','a','k'))
        if r['screen']==1:
            s=spec['s'] if spec['kind']=='word' else source1(n,a,r['law'],spec['kind'],spec['z'],'B')
            if r['s']!=s: errors.append('S1_SOURCE')
            tab=table_b(n,a,r['law']); p=0; w=[]
            for x in s: p=tab[p][x]; w.append(named(p,n,k)); M.check(1)
            if r['w']!=w or r['d']!=s or r['reencrypt'] is not True: errors.append('S1_PHYSICAL_INVERSE')
        else:
            q=r['q']; data=r['s']+[0]; prev=[0]+data[:-1]
            expected=[named(q*x+(i+(prev[i] if r['law']=='L' else 0))%q,n,k) for i,x in enumerate(data)]
            M.check(len(expected))
            if r['kind']=='edit': expected[r['pos']]=r['replacement']
            if r['w']!=expected: errors.append('S2_PHYSICAL')
            raw=[named(v,n,k) for v in r['w']]; valid=bool(raw) and all(0<=x<a*q for x in raw)
            d=[v//q for v in raw]
            if valid:
                valid=d[-1]==0 and all(raw[i]%q==(i+((d[i-1] if i else 0) if r['law']=='L' else 0))%q for i in range(len(raw)))
            decoded=d[:-1] if valid else None
            if r['d']!=decoded: errors.append('S2_DECODER')
            if r['kind']=='base' and (decoded!=r['s'] or not r['reencrypt']): errors.append('S2_BASE')
            if r['kind']=='edit':
                pos=r['pos']; v=named(r['replacement'],n,k); new=v//q
                # Analytical independent single-fault formula, including terminal/outside bank.
                accepted=(pos<len(r['s']) and 0<=v<a*q and v%q==(pos+((data[pos-1] if pos else 0) if r['law']=='L' else 0))%q and new!=data[pos] and (r['law']=='U' or new%q==data[pos]%q))
                if accepted!=valid: errors.append('S2_FORMULA')
    actual=observe(obj)
    if actual!=summ: errors.append('FULL_SUMMARY')
    if verdict(obj,actual)!=decision: errors.append('FINAL_DECISION')
    if decision!='CONTRACTS_COMPLETE': errors.append('SEMANTIC_FAILURE')
    return dict(ok=not errors,entered=True,incomplete=False,errors=dict(collections.Counter(errors)))

def pipeline(obj,out,report_fault='',decision_override=None):
    out.mkdir(parents=True,exist_ok=False)
    summ=observe(obj); decision=verdict(obj,summ)
    if decision_override: decision=decision_override
    report=render(obj,summ,decision)
    if report_fault=='summary': report=report.replace('SUMMARY {','SUMMARY {"invented":1,',1)
    if report_fault=='headline': report=report.replace('DECISION '+decision,'DECISION INVENTED')
    if report_fault=='truncate': report=report[:-12]
    if report_fault=='row':
        lines=report.splitlines(); r=json.loads(lines[3]); r['w']=[999]; lines[3]=json.dumps(r); report='\n'.join(lines)+'\n'
    c=consumer(report)
    dump(out/'OBJECT.json',obj); dump(out/'SUMMARY.json',summ); dump(out/'DECISION.json',dict(decision=decision))
    (out/'REPORT.md').write_text(report); dump(out/'CONSUMER.json',c)
    files={p.name:dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(out.iterdir())}
    dump(out/'SEALED.json',files)
    return c,summ,decision

def controls(out):
    out.mkdir(parents=True,exist_ok=False); receipts=[]
    baseline=construct('A',True)
    for label in ('legal','no_change'):
        c,_,_=pipeline(copy.deepcopy(baseline),out/label); receipts.append(dict(name=label,expected=True,consumer=c))
    # Both legal names are actual production recipes and pass the full route.
    conj=construct('B',True); by={}
    cov=True
    for r in conj['rows']:
        if r['screen']==2 and r['kind']=='edit': continue
        key=(r['screen'],r['n'],r['a'],r['law'],r['kind'],tuple(r['s']),r.get('z',-1))
        w=[named(v,r['n'],r['k']) for v in r['w']]; M.check(len(w))
        if key in by and by[key]!=w: cov=False
        by[key]=w
    c,_,_=pipeline(conj,out/'conjugacy_route'); receipts.append(dict(name='conjugacy',expected=True,physical_covariance=cov,consumer=c))
    for fault in ('wrong_step','wrong_reset','wrong_avoid','unlink','no_terminal','accept_all'):
        c,_,_=pipeline(construct('A',True,fault),out/fault); receipts.append(dict(name=fault,expected=False,consumer=c))
    for fault in ('missing','duplicate','zero_rows','missing_empty','false_summary','suppressed','report_row','headline','truncate','cap_exact','cap_legal'):
        obj=copy.deepcopy(baseline); rf=''; override=None
        if fault=='missing': obj['rows'].pop()
        if fault=='duplicate': obj['rows'].append(copy.deepcopy(obj['rows'][0]))
        if fault=='zero_rows': obj['rows']=[]
        if fault=='missing_empty': obj['rows']=[r for r in obj['rows'] if r['s']]
        if fault=='false_summary': rf='summary'
        if fault=='suppressed': obj=construct('A',True,'wrong_avoid'); override='CONTRACTS_COMPLETE'
        if fault=='report_row': rf='row'
        if fault in ('headline','truncate'): rf=fault
        if fault.startswith('cap_'): obj['status']='CPU_CAP'; override='CONTRACTS_COMPLETE' if fault=='cap_exact' else None
        c,_,_=pipeline(obj,out/fault,rf,override); receipts.append(dict(name=fault,expected=fault=='cap_legal',consumer=c))
    ok=all(r['consumer']['ok']==r['expected'] and r.get('physical_covariance',True) for r in receipts)
    dump(out/'CONTROLS.json',dict(ok=ok,routes=receipts))
    if not ok: raise RuntimeError('REQUIRED_CONTROL_FAILED')

def main():
    start=time.monotonic(); mode=sys.argv[1]; out=Path(sys.argv[2])
    if mode=='probe':
        print('PROBE_READY',flush=True)
        signal.signal(signal.SIGTERM,lambda *_: sys.exit(130)); signal.pause(); return
    if mode=='controls': controls(out)
    else:
        engine=sys.argv[3]; fault=sys.argv[4] if len(sys.argv)>4 else ''
        c,s,d=pipeline(construct(engine,False,fault),out)
        dump(out/'RESULT.json',dict(consumer=c,summary=s,decision=d))
        if c['ok'] != (not fault): raise RuntimeError('UNEXPECTED_FULL_ROUTE_RESULT')
    use=resource.getrusage(resource.RUSAGE_SELF)
    receipt=dict(rows=M.rows,labels=M.labels,cpu=use.ru_utime+use.ru_stime,wall=time.monotonic()-start,utc=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),mode=mode)
    dump(out/'METER.json',receipt)
    print(json.dumps(dict(sealed=True,**receipt)),flush=True)

if __name__=='__main__': main()
