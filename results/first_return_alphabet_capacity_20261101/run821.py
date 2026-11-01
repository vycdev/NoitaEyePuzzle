exec("import signal,faulthandler; signal.alarm(0); faulthandler.enable(); print('ENTRY821 worker',flush=True)")
import sys,os,time,json,copy,hashlib,itertools,resource
from pathlib import Path
from datetime import datetime,timezone
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D))
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'))
from core821 import *
from oracle821 import reconstruct,check_tree

def utc():return datetime.now(timezone.utc).isoformat()
def checkpoint(stage,detail):
    save(D/(stage+'.json'),{'stage':stage,'utc':utc(),'cpu':time.process_time(),'detail':detail})
    print(stage+' '+json.dumps(detail,sort_keys=True),flush=True)

def write_build(path,obj):
    path.mkdir(parents=True,exist_ok=False)
    decision,report,consumer=pipeline(obj)
    require(consumer['status']=='ACCEPT','production-scientific-fault: '+str(consumer))
    save(path/'OBJECT.json',obj);save(path/'DECISION.json',decision)
    (path/'REPORT.md').write_text(report);save(path/'CONSUMER.json',consumer)
    files={f.name:{'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()} for f in sorted(path.iterdir())}
    save(path/'SEAL.json',files)
    return files

def tiny(p,N):
    maps,pairs=reconstruct(p,N);cert=optimize(p-1,pairs,2)
    truth=exhaustive(p-1,pairs);L,U,_=check_tree(p-1,pairs,cert)
    require(L==U==len(truth) and not cert['capped'],'tiny-exhaustive-disagreement')
    return make_object(p,N,cert=cert)

def controls():
    start=time.process_time();routes=[];objects=[]
    for p,N in CELLS[:2]:
        obj=tiny(p,N);objects.append(obj)
        dec,report,con=pipeline(obj);require(con['status']=='ACCEPT','tiny-positive')
        routes.append({'cell':[p,N],'fault':'positive-tiny-exhaustive','status':'ACCEPT','alpha':dec['summary']['L'],'subsets':2**(p-1)})
    base=objects[1];p,N=base['p'],base['N']
    def run_fault(name,edit=None,report_edit=None,suppress=False):
        obj=copy.deepcopy(base)
        if edit:edit(obj)
        dec=finalize(obj)
        if suppress:dec={'errors':[],'summary':summary(base)}
        if report_edit:dec=report_edit(dec)
        report=render(dec)
        if name=='altered-report':report=report.replace('# Fixed-menu','# False-menu',1)
        con=consume(obj,report)
        routes.append({'fault':name,'status':con['status'],'error':con.get('error'),'primary_errors':dec['errors']})
        require(con['status']=='FAILED_CONTROL','fault-escaped: '+name)
    run_fault('wrong-modulus',lambda o:o.update(maps=maps_a(p+2,N)[:p-1]))
    def skip(o):
        x=0;b=1;y=(x+2*b)%p
        while y>=N:y=(y+b)%p
        o['maps'][0][0]=y
    run_fault('skipped-first-return',skip)
    run_fault('omitted-visible-state',lambda o:o['maps'][0].pop())
    def invert(o):
        for row in o['pairs']:
            if row[2]<0:row[2:]=[0,0]
            else:row[2:]=[-1,-1]
    run_fault('inverted-edge-meaning',invert)
    def hidden(o):
        edge=next(r for r in o['pairs'] if r[2]>=0)
        o['certificate']['lower']=edge[:2];edge[2:]=[-1,-1]
    run_fault('one-hidden-collision',hidden)
    run_fault('invalid-lower-witness',lambda o:o['certificate'].update(lower=[0]))
    def bad_cover(o):
        o['certificate']['tree']={'cover':[[1,2]]};o['certificate']['nodes']=1
    run_fault('invalid-upper-coverage',bad_cover)
    def bad_branch(o):
        c=copy.deepcopy(o['certificate']['tree'])
        o['certificate']['tree']={'v':1,'exclude':c,'include':copy.deepcopy(c)}
        o['certificate']['nodes']=2*o['certificate']['nodes']+1
    run_fault('invalid-upper-branch',bad_branch)
    run_fault('unjustified-reset-reachability',lambda o:o.update(reachability='arbitrary-words-with-repetition-forbidden'))
    run_fault('omitted-pair',lambda o:o['pairs'].pop())
    def exact(d):d['summary']['status']='CERTIFIED_MAXIMUM';return d
    run_fault('capped-mislabeled-exact',lambda o:o['certificate'].update(capped=True),exact)
    def bound(d):d['summary']['U']-=1;return d
    run_fault('altered-final-bound',report_edit=bound)
    def decision(d):d['summary']['threshold27']='YES';return d
    run_fault('altered-decision',report_edit=decision)
    run_fault('altered-report')
    run_fault('suppressed-verifier-error',lambda o:o['certificate'].update(lower=[0]),suppress=True)
    def falseopt(o):
        o['certificate']['tree']={'cover':[]};o['certificate']['nodes']=1
    run_fault('false-claimed-optimum',falseopt)
    run_fault('false-27-letter-certificate',lambda o:o['certificate'].update(lower=list(range(1,28))))
    for name in ('legal-relabel','legal-smaller-subset'):
        obj=copy.deepcopy(base)
        if name=='legal-relabel':
            obj['labels']=list(reversed(range(N)))
            obj['maps']=[[N-1-y for y in row] for row in obj['maps']]
            obj['pairs']=[[b,d,x,N-1-y if y>=0 else -1] for b,d,x,y in obj['pairs']]
        else:obj['certificate']['lower']=obj['certificate']['lower'][:1]
        _,_,c=pipeline(obj);require(c['status']=='ACCEPT',name)
        routes.append({'fault':name,'status':'NO_CHANGE','sensitivity_credit':0})
    checkpoint('CONTROLS',{'routes':routes,'faults_detected':17,'legal_companions':2,'cpu_seconds':time.process_time()-start})

def pilot():
    require((D/'CONTROLS.json').exists(),'controls-before-pilot')
    start=time.process_time();results=[]
    for p,N in CELLS:
        obj=tiny(p,N) if p<101 else make_object(p,N,cert=trivial_certificate(p-1,reconstruct(p,N)[1],[1,p-1]))
        _,_,c=pipeline(obj);require(c['status']=='ACCEPT','pilot-positive')
        results.append(c['summary'])
    bad=copy.deepcopy(obj);bad['certificate']['lower']=[1,1]
    one=consume(bad,render(finalize(bad)))
    bad=copy.deepcopy(obj);bad['certificate']['tree']={'cover':[]};bad['certificate']['nodes']=1
    two=consume(bad,render(finalize(bad)))
    require(one['status']==two['status']=='FAILED_CONTROL','pilot-instrument-weak')
    elapsed=time.process_time()-start
    prior=0
    if (D/'RUNTIME.jsonl').exists():
        prior=sum(json.loads(line)['inclusive_cpu_seconds']+2 for line in (D/'RUNTIME.jsonl').read_text().splitlines())
    forecast=2*(120+prior+90+4*elapsed+10)
    require(forecast<600,'PILOT_TOO_SLOW')
    require(datetime.now(timezone.utc).isoformat()<'2026-11-01T13:52:42','wall-cutoff')
    checkpoint('PILOT',{'results':results,'false_certificates_detected':2,'cpu_seconds':elapsed,'factor2_cpu_forecast':forecast,'native_search_calls':0})

def main():
    require((D/'PILOT.json').exists(),'pilot-before-main')
    require(not (D/'generated/NATIVE_CERTIFICATE.json').exists(),'single-native-attempt')
    start=time.process_time();p,N=101,83
    checkpoint('NATIVE_START',{'native_attempt':1,'cpu_cap':90,'search_stop_cpu':85})
    maps=maps_a(p,N);pairs=pairs_a(maps)
    cert=optimize(p-1,pairs,85)
    require(time.process_time()-start<90,'native-optimization-inclusive-90CPU')
    # Explicit certificate is the only A-produced science input allowed to B.
    save(D/'generated/NATIVE_CERTIFICATE.json',cert)
    save(D/'CERTIFICATE_SEAL.json',{'sha256':digest(cert),'bytes':len(encoded(cert)),'utc':utc()})
    primary=make_object(p,N,cert=cert)
    files=write_build(D/'generated/primary',primary)
    checkpoint('NATIVE',{'summary':summary(primary),'search_cpu':cert['search_cpu'],'certificate_bytes':len(encoded(cert)),'primary_files':files})

def rebuild():
    require(not (D/'generated/rebuild').exists(),'empty-rebuild-storage')
    # No primary object, decision, report or primary checkpoint is read here.
    cert=json.loads((D/'generated/NATIVE_CERTIFICATE.json').read_text())
    p,N=101,83;obj=make_object(p,N,method='B',cert=cert)
    files=write_build(D/'generated/rebuild',obj)
    save(D/'REBUILD_SEAL.json',{'utc':utc(),'files':files,'explicit_input':'generated/NATIVE_CERTIFICATE.json','opened_primary':False})
    # Only after seal may primary outputs be opened.
    compared=[];total=0
    for name in files:
        a=(D/'generated/primary'/name).read_bytes();b=(D/'generated/rebuild'/name).read_bytes()
        require(a==b,'production-scientific-fault: rebuild '+name);compared.append(name);total+=len(a)
    # Fresh complete tiny reconstruction also corroborates both exhaustive optima.
    tiny_rows=[]
    for p,N in CELLS[:2]:
        obj=tiny(p,N);_,_,c=pipeline(obj);require(c['status']=='ACCEPT','tiny-rebuild')
        tiny_rows.append(c['summary'])
    checkpoint('REBUILD',{'files':compared,'bytes_equal':total,'tiny':tiny_rows,'primary_opened_only_after_seal':True})

def manifest():
    files=[]
    for root in ('generated/primary','generated/rebuild'):
        for path in sorted((D/root).iterdir()):
            data=path.read_bytes();files.append({'path':str(path.relative_to(D)),'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
    save(D/'MANIFEST.json',{'files':files,'regeneration':'See REGENERATE.md; frozen protocol and seal commits precede controls/search.','utc':utc()})
    checkpoint('FINAL_CHECKPOINT',{'bulk_files':len(files),'bulk_bytes':sum(f['bytes'] for f in files)})

if __name__=='__main__':
    action=sys.argv[1];require(action in ('controls','pilot','main','rebuild','manifest'),'action')
    globals()[action]()
