print('JOINT833_SCIENCE_ENTRY',flush=True)
import faulthandler,signal,os,sys
faulthandler.enable();signal.alarm(0)
from pathlib import Path
BASE=Path(__file__).resolve().parent;GEN=BASE/'generated';sys.path.insert(0,str(BASE))
for z in ('TMPDIR','TMP','TEMP'):os.environ[z]=str(GEN/'tmp')
os.environ['XDG_CACHE_HOME']=str(GEN/'cache')
import json,time,hashlib,copy,resource
resource.setrlimit(resource.RLIMIT_CPU,(90,91))
from fractions import Fraction as F
from recipes import core,boundaries,FILES,FAULTS
from algorithms import calculate,decision,rowkeys
from consumer import canon,validate

WORK=dict(law_rows=0,path_rows=0,bundles=0)
def write(p,x):p.write_text(canon(x)+'\n')
def pin(p):return dict(bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def heartbeat():write(GEN/('heartbeat_'+os.environ.get('JOINT833_LABEL','unknown')+'.json'),dict(cpu=time.process_time()))
def bundle(root,models,method='A',fault=None):
    assert not root.exists(),'EMPTY_STORAGE_REQUIRED';root.mkdir(parents=True)
    actual=copy.deepcopy(models);allpath=[];alllaw=[];decs={};zero=[]
    for m in actual:
        rows,law=calculate(m,method);mid=m['id']
        if fault=='timing':
            mm=copy.deepcopy(m);mm['observers'][1]['timing']='post';_,law=calculate(mm,method)
        if fault=='resample':
            mm=copy.deepcopy(m);mm['policy']='resampled';rows,law=calculate(mm,method)
        if fault=='zero':del law[next(z for z,v in law.items() if v==0)]
        if fault=='probability':law[next(z for z in law if z[1]==0)]/=2
        if fault=='cap':
            rows=[r for r in rows if r['n']<3];law={z:v for z,v in law.items() if z[1]<3}
        d=decision(m,law)
        if fault in ('inverse','source_factor','reset'):
            d['premises'][dict(inverse='inverse_pair',source_factor='full_markov_source_factor',reset='invariant_independent_reset')[fault]]=True
            d['contract']=all(d['premises'].values());d['prediction']='REVERSIBLE' if d['contract'] else 'NO_CONTRACT'
        if fault=='suppress':d['finite_reversible']=True;d['discrepancies']=[]
        decs[mid]=d
        for r in rows:allpath.append(dict(model=mid,**r))
        for (oi,n,y),p in law.items():alllaw.append(dict(model=mid,oi=oi,n=n,y=list(y),mass=p))
        zero.append(dict(model=mid,bits=''.join('1' if v==0 else '0' for v in law.values())))
        heartbeat()
    write(root/'SEMANTIC.json',actual);write(root/'DECISIONS.json',decs)
    for name,rows in [('PATHS.jsonl',allpath),('LAWS.jsonl',alllaw),('ZEROS.jsonl',zero)]:
        with (root/name).open('w') as f:
            for r in rows:f.write(canon(r)+'\n')
    lines=['# Joint reversal full finite report v1','',
           'Complete rational laws; zero words retained. NO_CONTRACT predicts no asymmetry.','']
    for m in actual:
        mid=m['id'];lines+=['## '+mid,'MODEL '+canon(m),'DECISION '+canon(decs[mid]),
                          '|observer|horizon|word|probability|','|---|---|---|---|']
        lines += ['|'+str(r['oi'])+'|'+str(r['n'])+'|'+canon(r['y'])+'|'+str(r['mass'])+'|' for r in alllaw if r['model']==mid]
        lines.append('')
    report='\n'.join(lines)+'\n'
    if fault=='report':
        needle='|0|0|[0]|1|';assert needle in report;report=report.replace(needle,'|0|0|[0]|1/2|',1)
    (root/'REPORT.md').write_text(report)
    write(root/'SEAL.json',{name:pin(root/name) for name in FILES})
    WORK['law_rows']+=len(alllaw);WORK['path_rows']+=len(allpath);WORK['bundles']+=1
    return actual,alllaw,decs
def consume(root,expect='PASS'):
    result=validate(root);write(root/'CONSUMER.json',result)
    assert 'FULL_REPORT_PARSED' in result['trace'],result
    assert result['status']==expect,result
    return result
def companion(m,kind):
    m=copy.deepcopy(m)
    if kind=='naming':
        p=list(reversed(range(m['n'])));inv=[p.index(x) for x in range(m['n'])]
        for k in m['keys']:
            k['U']=[[p[u[inv[y]]] for y in range(m['n'])] for u in k['U']]
            k['rho']=[k['rho'][inv[y]] for y in range(m['n'])]
        for o in m['observers']:o['reader']=[o['reader'][inv[y]] for y in range(m['n'])]
        m['theta']=[p[m['theta'][inv[y]]] for y in range(m['n'])]
    else:
        for o in m['observers']:
            g=o['reader']
            o['reader']=[[g[y][x] for y in range(m['n'])] for x in range(m['n'])] if kind=='edge' else [g[m['theta'][x]] for x in range(m['n'])]
    return m
def controls(root):
    root.mkdir();bs=list(boundaries());baseline={};summary=[]
    for method in ('A','B'):
        for m in bs:
            out=root/(method+'_'+m['id']);bundle(out,[m],method);rr=consume(out)
            baseline[method,m['id']]=out;summary.append(dict(kind='physical_baseline',model=m['id'],method=method,**rr))
    for m in bs:
        for name in FILES:assert (baseline['A',m['id']]/name).read_bytes()==(baseline['B',m['id']]/name).read_bytes(),(m['id'],name)
    for fault in FAULTS:
        m=copy.deepcopy(bs[dict(inverse=4,source_factor=0,reset=2,timing=2,resample=6,zero=1,probability=2,report=2,suppress=0,cap=2)[fault]])
        if fault=='inverse':m['theta']=list(range(m['n']))
        out=root/('fault_'+fault);bundle(out,[m],fault=fault);result=consume(out,'REJECT')
        summary.append(dict(kind='fault',fault=fault,credit='theorem-interface/integrity only',**result))
    for idx,kind in [(7,'naming'),(4,'theta'),(5,'edge')]:
        m=bs[idx];out=root/('legal_'+kind);_,law,_=bundle(out,[companion(m,kind)]);result=consume(out)
        reference=[json.loads(s) for s in (baseline['A',m['id']]/'LAWS.jsonl').read_text().splitlines()]
        expected={(r['oi'],r['n'],tuple(r['y'])):F(r['mass']) for r in reference}
        for r in law:
            z=(r['oi'],r['n'],tuple(r['y'] if kind=='naming' else reversed(r['y'])))
            assert F(r['mass'])==expected[z],(kind,r)
        summary.append(dict(kind='legal_'+kind,null_sensitivity_credit=False,**result))
    write(BASE/'CONTROLS.json',dict(status='PASS',faults=len(FAULTS),legal_companions=3,baselines=16,routes=summary))
def claims(root):
    root.mkdir();bs=list(boundaries());outs={};summ=[]
    selected=[bs[2],bs[6],dict(copy.deepcopy(bs[6]),policy='resampled')]
    selected[2]['id']='R7-resampled-alternative'
    for method in ('A','B'):
        for m in selected:
            dest=root/(method+'_'+m['id']);bundle(dest,[m],method);consume(dest);outs[method,m['id']]=dest
    for m in selected:
        for name in FILES:assert (outs['A',m['id']]/name).read_bytes()==(outs['B',m['id']]/name).read_bytes()
    # Both are real, fully enumerated path laws. No shifted scalar or fake status.
    for m in selected[:2]:
        dest=root/('false_'+m['id']);bundle(dest,[m],fault='suppress');rr=consume(dest,'REJECT');summ.append(dict(model=m['id'],**rr))
    def probs(mid):return {(r['oi'],r['n'],tuple(r['y'])):F(r['mass']) for r in map(json.loads,(outs['A',mid]/'LAWS.jsonl').read_text().splitlines())}
    pp=probs('R7-persistent');rr=probs('R7-resampled-alternative');delta=[dict(oi=z[0],n=z[1],word=list(z[2]),persistent=str(pp[z]),resampled=str(rr[z])) for z in pp if pp[z]!=rr[z]]
    assert delta,'PERSISTENT_AVERAGED_TRAP_NOT_SENSITIVE'
    write(BASE/'PILOT_CLAIMS.json',dict(status='PASS',false_claims_rejected=2,claims=summ,persistent_vs_resampled_disagreements=delta,credit='exact finite sensitivity, not statistical family power'))
def main():
    mode=sys.argv[1]
    if mode=='waitsignal':
        p=Path(sys.argv[2]);signal.signal(signal.SIGTERM,lambda a,b:sys.exit(23));p.write_text('ready');time.sleep(30);raise RuntimeError('INTERRUPTION_NOT_FORWARDED')
    root=Path(sys.argv[-1])
    if mode=='catalogue':bundle(root,list(core()),sys.argv[2])
    elif mode=='controls':controls(root)
    elif mode=='claims':claims(root)
    else:raise ValueError(mode)
    write(root/'WORK.json',WORK);print(canon(WORK),flush=True)
if __name__=='__main__':main()
