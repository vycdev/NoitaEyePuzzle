"""TCBEAM1291: synthetic practice-puzzle checks and sealed beam ladder.

All new outputs live in the task's own storage. The 1283 model definitions,
language tables and public synthetic geometry are reused without modification.
Run with the lane Python: python -B scripts/tb1291_run.py stage0.
"""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tz1294'
R = ROOT/'results/tclazy_1294_20261111'
OLD = ROOT/'results/tcladder_1283_20261110/v2'
OG = ROOT/'generated/tq1283/v2'
START = dt.datetime.fromisoformat('2026-11-11T02:10:43+00:00')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for _d in ('tmp','cache','inputs','outputs','answers'):
    (G/_d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    tmp.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<12600,'THREE_AND_HALF_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
import numpy as np
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input'},globals())

def child(args,tag,timeout):
    clock('launch_'+tag,solver=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
    with log.open('w') as fd:
        c=subprocess.Popen([str(x) for x in args],stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=timeout))
        capped=False
        try:rc=c.wait(timeout=timeout)
        except subprocess.TimeoutExpired:capped=True;c.kill();rc=c.wait()
        finally:
            if c.poll() is None:c.kill();c.wait()
    row=dict(event='reap',tag=tag,pid=c.pid,returncode=rc,capped=capped,seconds=time.monotonic()-beg,reaped=True,log=pin(log))
    event('CHILDREN',row);return row

def restore_check():
    clock('stage0_restore_before');prot=read(OLD/'PROTOCOL.json');verified=[]
    for pp in prot['pins']:
        assert pin(ROOT/pp['path'])==pp,('CHANGED1283_PIN',pp['path']);verified.append(pp)
    assert pin(OLD/'SOURCES.json')==prot['sources'];assert pin(OLD/'LM.json')==prot['LM']
    sources=read(OLD/'SOURCES.json');bodies=[]
    for b in sources['books']:
        assert pin(ROOT/b['body']['path'])==b['body'];bodies.append(b['body'])
    # Rebuild each frozen float64 table directly from its pinned public prose.
    tables=[]
    for lang in ('en','fi'):
        books=[b for b in sources['books'] if b['language']==lang and b['role']=='train']
        texts=[normalize((ROOT/b['body']['path']).read_text()) for b in books];grams=[]
        for order in range(1,5):
            c=np.zeros(27**order,dtype=np.int64)
            for text in texts:
                seq=np.fromiter((ABC.index(v) for v in text),np.int64);ix=np.zeros(len(seq)-order+1,np.int64)
                for j in range(order):ix=ix*27+seq[j:j+len(ix)]
                c+=np.bincount(ix,minlength=len(c))
            grams.append(c.reshape((27,)*order))
        prob=(grams[0]+.1)/(grams[0].sum()+2.7);rebuilt=[np.log(prob)]
        for order in range(2,5):
            prob=(grams[order-1]+10*np.expand_dims(prob,0))/(grams[order-1].sum(axis=-1,keepdims=True)+10);rebuilt.append(np.log(prob))
        prior=np.load(OG/f'lm_{lang}.npz');assert all(np.array_equal(t,prior[f'lp{i+1}']) for i,t in enumerate(rebuilt))
        native=np.concatenate([t.ravel() for t in rebuilt]).astype(np.float64).tobytes()
        expected=next(x for x in read(OLD/'LM.json')['models'] if x['language']==lang)
        assert hashlib.sha256(native).hexdigest()==expected['native_table']['sha256']
        (G/f'lm_{lang}.bin').write_bytes(native);shutil.copyfile(OG/f'lm_{lang}.npz',G/f'lm_{lang}.npz')
        tables.append(dict(language=lang,bitwise_equal=True,table=pin(G/f'lm_{lang}.bin')))
    captured={}
    for line in (OLD/'INPUTS.jsonl').read_text().splitlines():
        row=json.loads(line);captured[row['tag']]=row
    plants=[]
    for s in prot['stage1'][:2]:
        lang=s['language'];b=[b for b in sources['books'] if b['language']==lang and b['role']=='plant'][s['book_index']%2]
        pt,draws=source((ROOT/b['body']['path']).read_text(),s['seed']);key,tries=keygen(s['seed']+10**13,29)
        p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=[[None]*len(rr) for rr in pt],language=lang)
        ans=dict(key=key,plaintext=pt,seed=s['seed'],law='L1249',book=b['id'],draw_offsets=draws,rejection_attempts=tries)
        for tag,frac in ((s['tag'],0),(s['tag']+'_known50',.5)):
            pp=dict(p,crib=[[x if t<int(frac*len(rr)) else None for t,x in enumerate(rr)] for rr in pt]);write(G/'inputs'/(tag+'.json'),pp);write(G/'answers'/(tag+'.json'),ans)
            def content_pin(path):return {k:v for k,v in pin(path).items() if k!='path'}
            assert content_pin(G/'inputs'/(tag+'.json'))=={k:v for k,v in captured[tag]['input'].items() if k!='path'}
            assert content_pin(G/'answers'/(tag+'.json'))=={k:v for k,v in captured[tag]['answer'].items() if k!='path'}
            plants.append(dict(tag=tag,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
    dump('RESTORE',dict(status='PASS',pins=verified,public_bodies=bodies,language_tables=tables,regenerated=plants,no_fitted_1283_outputs_read=True));clock('stage0_restore_after')

def grade(p,ans,out):
    pt=out.get('plaintext',[]);full=len(pt)==9 and all(len(rr)==len(cc) for rr,cc in zip(pt,p['ciphertext']))
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],pt) for x,y in zip(rr,tt));covered=sum(map(len,pt))
    certified=full and 'key' in out and certificate(p,out['key'],pt)
    names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])) if 'key' in out else None
    true=lm_score(ans['plaintext'],p['language']);selected=lm_score(pt,p['language']) if pt else None
    true_prefix=lm_score([rr[:len(tt)] for rr,tt in zip(ans['plaintext'],pt)],p['language']) if pt else None
    return dict(language=p['language'],p=p['n'],known_letters=sum(x is not None for rr in p['crib'] for x in rr),characters_correct=correct,total_characters=1027,covered_characters=covered,names_correct=names,names_total=p['n'],full_decode=full,legal_key=legal(out['key'],p['n'],27) if 'key' in out else False,certified=certified,residual_equivalence_certified=certified,success=certified and correct>=1007,selected_LM=selected,true_LM=true,true_matched_prefix_LM=true_prefix,status=out['status'],seconds=out.get('inclusive_seconds',out.get('seconds')),failure_diagnosis=None if certified and correct>=1007 else 'Search failed to return a complete legal decode; no ranking comparison between a full text and an incomplete prefix.',readable_complete_output=certified and correct>=1007)


def stage0_checks():
    clock('stage0_build_before');restore_check()
    c=child(['clang++','-std=c++17','-O3','-DNDEBUG',ROOT/'scripts/tz1294_beam.cpp','-o',G/'beam'],'compile',120)
    assert c['returncode']==0,read_text_log('compile')
    c=child([G/'beam','--selftest'],'toy',240);assert c['returncode']==0,read_text_log('toy')
    tiny=read(G/'tmp/toy.log');assert [r['legal_set'] for r in tiny['rows']]==[83520,20880,5400]
    dump('TOY',tiny)
    controls=[]
    for j in range(6):
        n=29 if j<4 else 41;key,_=keygen(1291000000+j,n);rng=random.Random(1291001000+j)
        pt=[[rng.randrange(27) for _ in range(nn)] for nn in L]
        p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=[[None]*nn for nn in L],language='en')
        assert decrypt(p['ciphertext'],key,n)==pt
        ip=G/'tmp'/f'key{j}.in';op=G/'tmp'/f'key{j}.json';native_input(p,ip)
        with ip.open('a') as f:f.write(' '.join(map(str,[1,*key['q'],*sum(key['T'],[])]))+'\n')
        c=child([G/'beam',ip,G/'lm_en.bin',op,'20','64','8',G/'tmp/no_soft'],f'knownkey{j}',25)
        assert c['returncode']==0,read_text_log(f'knownkey{j}')
        out=read(op);assert out['plaintext']==pt and certificate(p,out['key'],out['plaintext']) and out['events']==out['total_events']
        assert abs(lm_score(pt,'en')-out['lm'])<1e-7
        bad=dict(p,ciphertext=[r[:] for r in p['ciphertext']]);bad['ciphertext'][0][0]=(bad['ciphertext'][0][0]+1)%n
        assert not certificate(bad,key,pt)
        controls.append(dict(case=j,p=n,characters=sum(L),mismatches=0,physical_certificate=True,wrong_glyph_rejected=True))
    dump('ROUNDTRIPS',dict(status='PASS',cases=controls,characters=6162))
    clock('stage0_checks_checkpoint')
    dump('STAGE0',dict(status='FINITE_CHECKS_PASS_POSITIVE_PENDING',toy=True,roundtrips=6))

def read_text_log(tag):return (G/'tmp'/(tag+'.log')).read_text()

def observer_input(tag):
    # Authorized development diagnostics only. The native observer returns no
    # values to search and cannot change scores, pruning, or candidate choice.
    p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));path=G/'tmp'/(tag+'.observer')
    values=[p['n'],p['a'],9,*ans['key']['q'],*sum(ans['key']['T'],[])]
    for row in ans['plaintext']:values += [len(row),*row]
    path.write_text(' '.join(map(str,values))+'\n');return path

def solve(tag,cap):
    # Solver uses the input packet only. An optional write-only true-path
    # observer is supplied for development calls, never for a sealed fresh run.
    try:os.nice(10)
    except PermissionError:pass
    import ctypes
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
    beg=time.monotonic();p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag;ip=Path(str(stem)+'.in');native_input(p,ip)
    soft=G/'tmp/no_soft'
    if any(x is not None for rr in p['crib'] for x in rr):
        from scipy.optimize import linear_sum_assignment
        globals()['linear_sum_assignment']=linear_sum_assignment
        defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
        defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
        defs(ROOT/'scripts/tq1283_soft.py',{'prepare'},globals())
        soft=prepare(p,stem,min(120.,cap*.15))
    passes=[];chosen=None
    obs=G/'tmp'/(tag+'.observer')
    for width in (2048,8192,32768):
        left=cap-(time.monotonic()-beg)-5
        if left<1:break
        op=Path(str(stem)+f'.w{width}.json')
        c=child([G/'beam',ip,G/f'lm_{p["language"]}.bin',op,str(left),str(width),'64',soft,obs if obs.exists() else '-'],tag+'_w'+str(width),left+2)
        if op.exists():
            out=read(op);valid=out.get('events')==out.get('total_events') and 'key' in out and certificate(p,out['key'],out['plaintext'])
            passes.append(dict(width=width,status=out['status'],seconds=out['seconds'],events=out['events'],total_events=out['total_events'],branches=out['branches'],rejected=out['rejected'],pruned=out['pruned'],certificate=valid,output=pin(op)))
            if chosen is None or out.get('events',0)>chosen.get('events',0):chosen=out
            if valid:chosen=out;break
        else:passes.append(dict(width=width,child=c,status='NO_OUTPUT'))
    chosen=chosen or dict(status='CAPPED');chosen.update(passes=passes,inclusive_seconds=time.monotonic()-beg)
    chosen['certificate']='key' in chosen and len(chosen.get('plaintext',[]))==9 and all(len(rr)==len(cc) for rr,cc in zip(chosen['plaintext'],p['ciphertext'])) and certificate(p,chosen['key'],chosen['plaintext'])
    write(G/'outputs'/(tag+'.json'),chosen)

def positive():
    clock('stage0_positive_before')
    dump('PROTOCOL',dict(frozen_utc=utc(),pins=[pin(ROOT/'scripts/tz1294_beam.cpp'),pin(ROOT/'scripts/tz1294_run.py')],beam_binary=pin(G/'beam'),old_protocol=pin(ROOT/'results/tcbeam_1291_20261111/v2/PROTOCOL.json'),LM=pin(OLD/'LM.json'),law='Unchanged L1249, A27 p29, same plants/readers/geometry/float64 fourgram LM.',beam='Exact backwards origin tracing through known prefix; immutable legal action subsets; only a queried image branches, at most p outcomes; forced image and bijection completion; no whole move choice. Each retained observation has exact legal completion.',ranking='Unchanged LM primary; same1283 supplied-prefix smoother tie break, using maximum whole-action weight remaining in each lazy domain.',widths=[2048,8192,32768],diversity=64,inclusive_seconds=1200,zero_known_seconds=1800,max_workers=2,positive='FI50:>=1007/1027 plus legal exact all-nine replay and every residual equivalent.',failure_rule='Any Stage0 check fails: mandatory close before development ladder/fresh/p41.',observer='Development true key/text used solely by a write-only diagnostic observer, never read by selection. No observer for sealed fresh cases.',input_scope='Synthetic only; no Eye read/hash/fit.',success='>=1007/1027 correct; legal key independently re-encrypts every message; certifies all residual differences; fresh>=3/4 and2/2nulls no legal decode.',first_query_bound='A domain splits by u_x(r) in0..p-1; no whole action branching. Measured maximum in positive trace.',p83='UNCHANGED'))
    observer_input('p29_fi_known50')
    c=child([PY,'-B',ROOT/'scripts/tz1294_run.py','solve','p29_fi_known50','1200'],'positive_fi50',1205)
    op=G/'outputs/p29_fi_known50.json'
    if not op.exists():write(op,dict(status='CAPPED',reason='OUTER_CHILD_CAP_OR_ERROR',child=c,certificate=False))
    artifacts=[pin(op)]
    for path in sorted((G/'outputs').glob('p29_fi_known50.w*.survival.jsonl')):artifacts.append(pin(path))
    dump('SEAL_positive',dict(sealed_utc=utc(),output=pin(op),artifacts=artifacts,child=c))
    out=read(op);p=read(G/'inputs/p29_fi_known50.json');ans=read(G/'answers/p29_fi_known50.json');row=grade(p,ans,out)
    curves=[]
    for path in sorted((G/'outputs').glob('p29_fi_known50.w*.survival.jsonl')):
        curve=[json.loads(s) for s in path.read_text().splitlines()]
        lost=next((r for r in curve if not r['true_survives']),None)
        curves.append(dict(width=int(path.name.split('.w')[1].split('.')[0]),first_loss=lost,last=curve[-1] if curve else None,events=len(curve),bulk=pin(path)))
        # The complete compact curve is tracked, not the key or plaintext.
        write(R/(path.name),curve)
    row['survival']=curves;row['max_first_use_branch']=out.get('max_first_use_branch');row['max_query_branch']=out.get('max_query_branch')
    assert row['max_first_use_branch'] is None or row['max_first_use_branch']<=29
    dump('POSITIVE',row);passed=row['success']
    dump('STAGE0',dict(status='PASS' if passed else 'FAIL',toy=True,known_key_controls=6,positive=row,stop=None if passed else 'MANDATORY_FI50_POSITIVE_CONTROL_FAILED'))
    clock('stage0_after',positive_pass=passed)
    return passed

if __name__=='__main__':
    if sys.argv[1]=='checks':stage0_checks()
    elif sys.argv[1]=='positive':positive()
    elif sys.argv[1]=='solve':solve(sys.argv[2],float(sys.argv[3]))
