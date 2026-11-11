"""JOINTROUND: reused synthetic small-deck puzzle diagnostics, never Eye input.

All children are timed and reaped. Historical code/data are read only; owned
bulk, temporary files and caches stay in generated/tj1316.
"""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, signal, subprocess, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tj1316'; R = ROOT/'results/jointround_1316_20261111'
OLDG = ROOT/'generated/tc1309'; OLDR = ROOT/'results/tcchron2_1309_20261111'
START = dt.datetime.fromisoformat('2026-11-11T11:02:04+00:00')
LIMIT = 12600; PY = '/Users/vycdev/eyeloop/venv/bin/python'
L = [98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs'):
    (G/d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p): return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    temp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    temp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(temp,p)
def dump(n,x): write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<LIMIT,'THREE_AND_HALF_HOUR_LIMIT'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def priority():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def defs(path,names):
    ns=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in ns}==set(names)
    exec(compile(ast.Module(body=ns,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
base_certificate=certificate
defs(ROOT/'scripts/tq1283_child.py',{'parse'})
defs(ROOT/'scripts/ti1301_run.py',{'violations','propagated','native_input'})
def certificate(p,key,text): return base_certificate(p,key,text) and violations(text,p['ties'])==0
def active_children():
    active={}
    for line in (R/'CHILDREN.jsonl').read_text().splitlines() if (R/'CHILDREN.jsonl').exists() else []:
        e=json.loads(line)
        if e['event']=='launch':active[e['pid']]=e
        elif e['event']=='reap':active.pop(e['pid'],None)
    return active
def child(args,tag,cap=120):
    # All later helper work waits for the basin controller to finish. This
    # cross-controller check also prevents an accidental third numerical child.
    active=active_children();assert len(active)<2,('TWO_WORKER_LIMIT',list(active))
    clock('launch_'+tag,launch=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
    with log.open('w') as fd:
        c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap))
        try:rc=c.wait(timeout=min(cap,LIMIT-clock('child_deadline')-90))
        except BaseException:c.kill();c.wait();raise
        finally:
            if c.poll() is None:c.kill();c.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
    assert rc==0,(tag,rc,log.read_text()[-2000:])
    return time.monotonic()-beg
def keyfile(path,key):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
def loadkey(path):
    z=list(map(int,Path(path).read_text().split()));assert len(z)==29*28
    return dict(q=z[:29],T=[z[29+j*29:29+(j+1)*29] for j in range(27)])
def metrics(p,out,ans):
    cert=certificate(p,out['key'],out['plaintext'])
    return dict(correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt)),names_correct=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),certificate=cert,reader_hits=out['reader_hits'],objective=out['objective'],lm=out['lm'],pass_rule=cert and sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))>=1007)
def initial(p,wp,stem):
    native_input(p,str(stem)+'.in')
    child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.initial',0,p['seed'],wp],Path(stem).name+'_initial',15)
    return parse(str(stem)+'.initial')
def oldtags(arms=('NONE','TRUE'),seeds=(1309001,1309002)):
    return [f'{lang}_25_{arm}_{seed}' for lang in ('fi','en') for arm in arms for seed in seeds]
def stage0():
    priority();clock('stage0_before',launch=True)
    dump('START',dict(utc=START.isoformat(),hard_awake_seconds=LIMIT,initial_free_bytes=96800000*1024,workers=2,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),synthetic_only=True,owned=['scripts/jt1316*','generated/tj1316','results/jointround_1316_20261111','notes/JOINTROUND_20261111.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map outputs','.gitignore'],allowlist='Exact 1309 plants/soft tables/code/receipts; imported exact 1283/1301 functions; existing ledger/map; pending rows only. No Eye inputs, private fixture, other lane experiment inputs, or tctime1298 clone.'))
    assert pin(OLDG/'search')==read(OLDR/'FINAL_ROUNDTRIP.json')['binary']
    assert pin(OLDG/'search.cpp')==read(OLDR/'WORK.json')['native']
    restored=[pin(OLDG/'search'),pin(OLDG/'search.cpp')]
    for name in ('search','search.cpp','lm_en.bin','lm_fi.bin','lm_en.npz','lm_fi.npz'):
        shutil.copyfile(OLDG/name,G/name)
    os.chmod(G/'search',0o755)
    for lang in ('en','fi'):
        for folder in ('inputs','answers'):
            src=OLDG/folder/f'p29_{lang}.json';shutil.copyfile(src,G/folder/src.name);restored.append(pin(src))
    p=read(G/'inputs/p29_en.json');a=read(G/'answers/p29_en.json');p['ties']=[[[b,t]] for b,row in enumerate(p['ciphertext']) for t in range(len(row))];p['seed']=1309001
    keyfile(G/'tmp/true.warm',a['key']);o=initial(p,G/'tmp/true.warm',G/'outputs/roundtrip')
    assert o['plaintext']==a['plaintext'] and certificate(p,o['key'],o['plaintext'])
    rows=[]
    for tag in oldtags():
        p=read(OLDG/'inputs'/(tag+'.json'));a=read(OLDG/'answers'/(f'p29_{p["language"]}.json'));stem=G/'outputs'/tag
        candidates=[]
        for label in ('prefix','chronological'):
            soft=OLDG/'outputs'/(tag+'.'+label+'.soft.txt');wp=str(stem)+'.'+label+'.warm'
            child([G/'search','--round',soft,wp],tag+'_'+label+'_round',30)
            assert Path(wp).read_bytes()==(OLDG/'outputs'/(tag+'.'+label+'.warm')).read_bytes()
            o=initial(p,wp,str(stem)+'.'+label);candidates.append((o['objective'],label,o))
            restored.append(pin(soft))
        _,label,o=max(candidates,key=lambda x:x[0]);old=read(OLDG/'outputs'/(tag+'.warm.json'))
        assert label==old['selected'] and o['key']==old['key'] and o['plaintext']==old['plaintext'] and o['objective']==old['objective']
        sm=read(OLDG/'outputs'/(tag+'.smoother.json'))
        rows.append(dict(tag=tag,selected=label,**metrics(p,o,a),raw_correct=sum(x==y for rr,tt in zip(a['plaintext'],sm['plaintext']) for x,y in zip(rr,tt))))
    dump('RESTORE',dict(status='PASS',pins=restored))
    dump('STAGE0',dict(status='PASS',known_key_correct=1027,known_key_exact_reencryption=True,rounding_bitwise_equal=True,rows=rows))
    clock('stage0_checkpoint');print(json.dumps(read(R/'STAGE0.json')),flush=True)

def build_extension():
    clock('extension_build_before',launch=True)
    source=(G/'search.cpp').read_text().replace('int main(int argc,char**argv){','int inherited_main(int argc,char**argv){')
    source+='\n'+(ROOT/'scripts/jt1316_joint.cpp').read_text()
    (G/'joint.cpp').write_text(source)
    child(['clang++','-O3','-std=c++17',G/'joint.cpp','-o',G/'joint'],'compile_joint',120)
    dump('BUILD',dict(base=pin(G/'search.cpp'),extension=pin(ROOT/'scripts/jt1316_joint.cpp'),derived=pin(G/'joint.cpp'),binary=pin(G/'joint'),unchanged_annealer=pin(G/'search')))

def basin_prepare():
    clock('stage1_basin_before',launch=True)
    for lang in ('en','fi'):
        tag=f'{lang}_25_NONE_1309001';p=read(OLDG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{lang}.json')
        write(G/f'inputs/basin_{lang}.json',p);native_input(p,G/f'inputs/basin_{lang}.in');keyfile(G/f'answers/true_{lang}.warm',a['key'])
        Path(G/f'answers/true_{lang}.text').write_text(' '.join(map(str,sum(a['plaintext'],[])))+'\n')
        child([G/'joint','--corrupt',G/f'inputs/basin_{lang}.in',G/f'lm_{lang}.bin',G/f'answers/true_{lang}.warm',G/f'answers/true_{lang}.text',G/f'outputs/basin_{lang}',1316001+(lang=='fi')],f'corrupt_{lang}',180)
    rows=[]
    for lang in ('en','fi'):
        p=read(G/f'inputs/basin_{lang}.json');a=read(G/f'answers/p29_{lang}.json')
        for target in (450,600,750,900):
            tag=f'basin_{lang}_{target}';stem=G/'outputs'/tag
            o=initial(p,str(stem)+'.warm',stem)
            row=dict(tag=tag,language=lang,target=target,**metrics(p,o,a),**read(str(stem)+'.corruption.json'));rows.append(row)
    dump('BASIN_STARTS',dict(rows=rows,selection='Random subsets of legal move replacements and random name transpositions; choose closest target before annealing, no output-based reselection.',unchanged_proposals=8392960,ties='NONE',seed_per_language=1309001))
    print(json.dumps(read(R/'BASIN_STARTS.json')),flush=True)

def anneal_batch(tags):
    """At most two numerical children. Controller waits without spinning."""
    assert 1<=len(tags)<=2;cs=[]
    try:
        for tag in tags:
            assert len(active_children())<2,'TWO_WORKER_LIMIT'
            clock('launch_'+tag,launch=True);stem=G/'outputs'/tag
            pp=G/'inputs'/(tag+'.json')
            p=read(pp) if pp.exists() else read(G/f'inputs/basin_{tag.split("_")[1]}.json')
            args=[G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',-8392960,p['seed'],str(stem)+'.warm']
            fd=(G/'tmp'/(tag+'_anneal.log')).open('w');beg=time.monotonic();c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap='remaining task minus closeout'))
            cs.append((tag,c,fd,beg))
        for tag,c,fd,beg in cs:
            try:rc=c.wait(timeout=max(1,LIMIT-clock('anneal_deadline')-150))
            finally:
                if c.poll() is None:c.kill();c.wait()
                fd.close();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
            assert rc==0,(tag,rc)
    finally:
        for tag,c,fd,beg in cs:
            if c.poll() is None:c.kill();c.wait();fd.close();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
    dump('SEAL_'+'_'.join(tags),dict(utc=utc(),outputs=[pin(G/'outputs'/(tag+'.native')) for tag in tags]))
    rows=[]
    for tag in tags:
        lang=tag.split('_')[1];pp=G/'inputs'/(tag+'.json');p=read(pp) if pp.exists() else read(G/f'inputs/basin_{lang}.json')
        a=read(G/f'answers/p29_{lang}.json');o=parse(G/'outputs'/(tag+'.native'))
        assert o['proposals']==8392960 and legal(o['key'],29) and violations(o['plaintext'],p['ties'])==0
        rows.append(dict(tag=tag,language=lang,target=int(tag.split('_')[2]),**metrics(p,o,a)))
    dump('GRADE_'+'_'.join(tags),dict(rows=rows));clock('basin_batch_checkpoint',tags=tags);print(json.dumps(rows),flush=True)

def basin():
    clock('stage1_annealing_before')
    for target in (450,600,750,900):anneal_batch([f'basin_{lang}_{target}' for lang in ('en','fi')])
    rows=[r for target in (450,600,750,900) for r in read(R/f'GRADE_basin_en_{target}_basin_fi_{target}.json')['rows']]
    starts={r['tag']:r for r in read(R/'BASIN_STARTS.json')['rows']}
    raw={lang:max(r['raw_correct'] for r in read(R/'STAGE0.json')['rows'] if r['tag'].startswith(lang)) for lang in ('en','fi')}
    lowest={lang:min((starts[r['tag']]['correct'] for r in rows if r['language']==lang and r['pass_rule']),default=None) for lang in ('en','fi')}
    gate=all(lowest[lang] is None or lowest[lang]>raw[lang]+100 for lang in ('en','fi'))
    dump('STAGE1_BASIN',dict(rows=rows,lowest_passing_start_correct=lowest,best_raw=raw,skip_stage3=gate,gate_scope='Empirical corrupted-key directions only; no universal mathematical bound on a rounding method.'))
    clock('stage1_basin_checkpoint');print(json.dumps(read(R/'STAGE1_BASIN.json')),flush=True)

def loss_split():
    clock('stage1_loss_before',launch=True);rows=[]
    for tag in oldtags():
        p=read(OLDG/'inputs'/(tag+'.json'));stem=G/'outputs'/tag;native_input(p,str(stem)+'.in')
        for label in ('prefix','chronological'):
            op=str(stem)+'.'+label+'.loss.json'
            child([G/'joint','--loss',str(stem)+'.in',G/f'lm_{p["language"]}.bin',OLDG/'outputs'/(tag+'.'+label+'.soft.txt'),str(stem)+'.'+label+'.warm',op],tag+'_'+label+'_loss',15)
            rows.append(dict(tag=tag,label=label,**read(op)))
    dump('STAGE1_LOSS',dict(rows=rows,objective='sum log Q[g,r] for assigned names plus sum log T[j,r,image] for legal moves; exactly the inherited rounding objective',proof='The legal key set is a Cartesian product of a name permutation and independent per-letter legal moves. Existing Hungarian names and exhaustive legal moves attain each factor maximum, so joint optimization of this same additive objective has exactly zero improvement. The reported assignment LP bound relaxes the defect-two restriction while retaining permutations and no-double constraints. It is not an attainable legal-key gap or a character-accuracy bound. Joint language/physical scoring changes the objective.'))
    clock('stage1_loss_checkpoint');print(json.dumps(read(R/'STAGE1_LOSS.json')),flush=True)

def baseline_anatomy():
    clock('stage1_anatomy_before');s=read(R/'STAGE1_LOSS.json');rows=[]
    for r in s['rows']:
        tag=r['tag'];p=read(OLDG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json')
        o=parse(G/'outputs'/(tag+'.'+r['label']+'.initial'))
        sm=read(OLDG/'outputs'/(tag+'.smoother.json'))
        raw=sum(x==y for rr,tt in zip(a['plaintext'],sm['plaintext']) for x,y in zip(rr,tt))
        rows.append(dict(r,**metrics(p,o,a),chronological_raw_correct=raw,selected_old=read(OLDG/'outputs'/(tag+'.warm.json'))['selected']))
    s['rows']=rows;s['selection_caveat']='All8 old warm keys select the prefix table. The raw text is from the chronological smoother. Per-table rounded counts are reported here; raw versus selected is not a same-table causal comparison.'
    dump('STAGE1_LOSS',s);clock('stage1_anatomy_checkpoint');print(json.dumps(s),flush=True)

def joint_call(tag,p,soft,baseline,label,cap=90):
    stem=G/'outputs'/(tag+'.joint.'+label);native_input(p,str(stem)+'.in')
    seconds=child([G/'joint','--joint',str(stem)+'.in',G/f'lm_{p["language"]}.bin',soft,baseline,str(stem)+'.warm',str(stem)+'.diagnostics.json',cap],tag+'_'+label+'_joint',cap+30)
    o=initial(p,str(stem)+'.warm',stem)
    assert legal(o['key'],29) and violations(o['plaintext'],p['ties'])==0
    return dict(label=label,output=o,diagnostics=read(str(stem)+'.diagnostics.json'),seconds=seconds,warm=str(stem)+'.warm')

def joint_pair(tags):
    """Two numerical children, one waiting controller; no worker threads."""
    assert len(tags)<=2;calls={tag:[] for tag in tags}
    for label in ('prefix','chronological'):
        cs=[]
        try:
            for tag in tags:
                assert len(active_children())<2,'TWO_WORKER_LIMIT'
                p=read(OLDG/'inputs'/(tag+'.json'));stem=G/'outputs'/(tag+'.joint.'+label);native_input(p,str(stem)+'.in')
                clock('launch_joint_'+tag+'_'+label,launch=True)
                args=[G/'joint','--joint',str(stem)+'.in',G/f'lm_{p["language"]}.bin',OLDG/'outputs'/(tag+'.'+label+'.soft.txt'),OLDG/'outputs'/(tag+'.'+label+'.warm'),str(stem)+'.warm',str(stem)+'.diagnostics.json',90]
                fd=(G/'tmp'/(tag+'_'+label+'_joint.log')).open('w');beg=time.monotonic();c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
                event('CHILDREN',dict(event='launch',tag=tag+'_'+label+'_joint',pid=c.pid,args=list(map(str,args)),cap=120))
                cs.append(dict(tag=tag,p=p,stem=stem,c=c,fd=fd,beg=beg,reaped=False))
            for state in cs:
                c=state['c'];rc=c.wait(timeout=max(1,min(120-(time.monotonic()-state['beg']),LIMIT-clock('joint_pair_deadline')-150)))
                state['fd'].close();state['reaped']=True
                event('CHILDREN',dict(event='reap',tag=state['tag']+'_'+label+'_joint',pid=c.pid,returncode=rc,reaped=True,seconds=time.monotonic()-state['beg']))
                assert rc==0,(state['tag'],rc)
        finally:
            for state in cs:
                if not state['reaped']:
                    if state['c'].poll() is None:state['c'].kill()
                    state['c'].wait();state['fd'].close()
                    event('CHILDREN',dict(event='reap',tag=state['tag']+'_'+label+'_joint',pid=state['c'].pid,returncode=state['c'].returncode,reaped=True,seconds=time.monotonic()-state['beg']))
        for state in cs:
            stem=state['stem'];o=initial(state['p'],str(stem)+'.warm',stem)
            assert legal(o['key'],29) and violations(o['plaintext'],state['p']['ties'])==0
            calls[state['tag']].append(dict(label=label,output=o,diagnostics=read(str(stem)+'.diagnostics.json'),warm=str(stem)+'.warm'))
    return calls

def select_joint(p,tag,candidates):
    oldpath=OLDG/'outputs'/(tag+'.warm.json')
    if oldpath.exists():
        old=read(oldpath)
        if certificate(p,old['key'],old['plaintext']):
            c=next(c for c in candidates if c['label']==old['selected'])
            assert c['output']['key']==old['key']
            return c
    certs=[c for c in candidates if c['diagnostics']['complete_physical_candidate']]
    return max(certs or candidates,key=lambda x:x['output']['objective'])

def joint_controls():
    clock('stage2_controls_before',launch=True)
    dump('JOINT_FREEZE',dict(utc=utc(),extension=pin(ROOT/'scripts/jt1316_joint.cpp'),beam_width=16,retained_moves_per_letter=64,max_passes=4,soft_log_evidence_weight=4,objective='Inherited whole-class physical/LM objective +4*sum log soft Q/T evidence; same alphabet and narrow law. Coupled soft/physical Hungarian name proposals compete with name swaps and complete legal move alternatives.',time_cap_per_table=90,numerical_workers=2,table_selection='Preserve an already complete old selected warm key unchanged. Otherwise both saved prefix/chronological tables compete: complete physical candidates first, then greatest inherited evaluator objective.',success='Pooled median warm count across the8 EN/FI NONE/TRUE cases increases at least60 over the corresponding existing median. SHUFFLED median gain no larger than NONE both pooled and in each language. Also report every language/arm and paired gains; known key exact;75% no character loss.',grading='Reused synthetic development, not blind or fresh. Outputs sealed before answer-based grading. No parameter tuning after output grades.',pilot='Only if joint success and Stage1 permits; FI/EN25 NONE2seeds with8392960 unchanged proposals.10%1seed/language only if>=2/4 pass.'))
    rows=[]
    for lang in ('en','fi'):
        p=read(G/f'inputs/p29_{lang}.json');a=read(G/f'answers/p29_{lang}.json')
        p.update(crib=a['plaintext'],ties=[[[b,t]] for b,row in enumerate(p['ciphertext']) for t in range(len(row))],seed=1309001,language=lang)
        n=p['n'];Q=np.full((n,n),1e-12);T=np.full((27,n,n),1e-12)
        for r,g in enumerate(a['key']['q']):Q[g,r]=1
        for j in range(27):
            for r,v in enumerate(a['key']['T'][j]):T[j,r,v]=1
        soft=G/f'inputs/known_{lang}.soft.txt';soft.write_text(' '.join(map(str,[n,27,*p['readers'],*Q.ravel(),*T.ravel()]))+'\n')
        wp=G/f'outputs/known_{lang}.warm';child([G/'search','--round',soft,wp],'known_'+lang+'_round',30)
        assert loadkey(wp)==a['key']
        call=joint_call('known_'+lang,p,soft,wp,'whole');o=call['output']
        assert o['key']==a['key'] and o['plaintext']==a['plaintext'] and certificate(p,o['key'],o['plaintext'])
        rows.append(dict(tag='known_'+lang,**metrics(p,o,a),diagnostics=call['diagnostics'],true_key=True))
    for tag in ('positive1','positive2','positive3'):
        p=read(OLDG/'inputs'/(tag+'.json'));candidates=[]
        for label in ('prefix','chronological'):
            candidates.append(joint_call(tag,p,OLDG/'outputs'/(tag+'.'+label+'.soft.txt'),OLDG/'outputs'/(tag+'.'+label+'.warm'),label))
        call=select_joint(p,tag,candidates);o=call['output']
        a=read(G/'answers/p29_en.json');mt=metrics(p,o,a);old=metrics(p,read(OLDG/'outputs'/(tag+'.warm.json')),a)
        assert mt['correct']>=old['correct']
        rows.append(dict(tag=tag,**mt,existing_correct=old['correct'],selected=call['label'],diagnostics=[x['diagnostics'] for x in candidates]))
    dump('STAGE2_CONTROLS',dict(status='PASS',rows=rows));clock('stage2_controls_checkpoint');print(json.dumps(read(R/'STAGE2_CONTROLS.json')),flush=True)

def joint_measure():
    clock('stage2_measure_before',launch=True)
    assert read(R/'STAGE2_CONTROLS.json')['status']=='PASS'
    tags=oldtags(('NONE','TRUE','SHUFFLED'));seals=[]
    for offset in range(0,len(tags),2):
        paired=joint_pair(tags[offset:offset+2])
        for tag,candidates in paired.items():
            p=read(OLDG/'inputs'/(tag+'.json'));call=select_joint(p,tag,candidates)
            write(G/'outputs'/(tag+'.joint.json'),dict(selected=call['label'],**call['output'],diagnostics=[c['diagnostics'] for c in candidates]))
            seals.append(pin(G/'outputs'/(tag+'.joint.json')))
        clock('joint_pair_checkpoint',tags=tags[offset:offset+2])
    dump('STAGE2_SEAL',dict(utc=utc(),outputs=seals))
    import statistics
    rows=[]
    for tag in tags:
        p=read(OLDG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=read(G/'outputs'/(tag+'.joint.json'));old=read(OLDG/'outputs'/(tag+'.warm.json'))
        mt=metrics(p,o,a);om=metrics(p,old,a)
        rows.append(dict(tag=tag,language=p['language'],arm=p['arm'],seed=p['seed'],**mt,existing_correct=om['correct'],gain=mt['correct']-om['correct'],selected=o['selected'],diagnostics=o['diagnostics']))
    agg=[]
    for lang in ('en','fi'):
        for arm in ('NONE','TRUE','SHUFFLED'):
            rr=[r for r in rows if r['language']==lang and r['arm']==arm]
            agg.append(dict(language=lang,arm=arm,existing_median=statistics.median(r['existing_correct'] for r in rr),joint_median=statistics.median(r['correct'] for r in rr),median_gain=statistics.median(r['gain'] for r in rr),counts=[r['correct'] for r in rr],passes=sum(r['pass_rule'] for r in rr)))
    def pooled(arms):
        rr=[r for r in rows if r['arm'] in arms]
        old=statistics.median(r['existing_correct'] for r in rr);new=statistics.median(r['correct'] for r in rr)
        return dict(existing=old,joint=new,gain=new-old,paired_median_gain=statistics.median(r['gain'] for r in rr))
    main=pooled(('NONE','TRUE'));none=pooled(('NONE',));shuffled=pooled(('SHUFFLED',))
    language_controls={lang:next(r['median_gain'] for r in agg if r['language']==lang and r['arm']=='SHUFFLED')<=next(r['median_gain'] for r in agg if r['language']==lang and r['arm']=='NONE') for lang in ('en','fi')}
    lift=main['gain']>=60;controls=shuffled['gain']<=none['gain'] and all(language_controls.values())
    result=dict(status='PASS' if lift and controls else 'FAIL_NO_PILOT',rows=rows,aggregate=agg,pooled=dict(main=main,NONE=none,SHUFFLED=shuffled),warm_gain_rule=lift,shuffled_control_rule=controls,language_controls=language_controls,stage1_gate_allows=not read(R/'STAGE1_BASIN.json')['skip_stage3'])
    dump('STAGE2',result);clock('stage2_checkpoint');print(json.dumps(result),flush=True)

def pilot():
    clock('stage3_before')
    s2=read(R/'STAGE2.json');bas=read(R/'STAGE1_BASIN.json')
    if s2['status']!='PASS' or bas['skip_stage3']:
        dump('STAGE3',dict(status='SKIPPED_RULE',calls=0,passes=0,reason='Joint warm gain/control rule failed' if s2['status']!='PASS' else 'Stage1 basin gate forbids pilot',not_time_blocked=True))
        clock('stage3_skipped_checkpoint');return
    rows=[]
    for fraction,seeds in [(25,(1309001,1309002)),(10,(1309001,))]:
        if fraction==10 and sum(r['pass_rule'] for r in rows)<2:break
        for seed in seeds:
            events=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
            recent=[e['seconds'] for e in events if e['event']=='reap' and e['tag'].startswith(('basin_','pilot_')) and not e['tag'].endswith('_initial')][-2:]
            paired_seconds=max(recent)
            remaining=LIMIT-clock('pilot_fixed_work_time_check')-180
            if remaining<paired_seconds:
                dump('STAGE3',dict(status='TIME_LIMIT',rows=rows,calls=len(rows),passes=sum(r['pass_rule'] for r in rows),reason=f'Remaining{remaining:.1f}s after closeout reserve cannot reserve another unchanged fixed-work pair at the recent observed{paired_seconds:.1f}s.',unrun_start=dict(fraction=fraction,seed=seed),baseline_1309='0/4 at25% NONE'))
                clock('stage3_time_limit_checkpoint');return
            tags=[]
            for lang in ('en','fi'):
                oldtag=f'{lang}_{fraction}_NONE_{seed}';tag=f'pilot_{lang}_{fraction}_{seed}';p=read(OLDG/'inputs'/(oldtag+'.json'));stem=G/'outputs'/tag
                if fraction==25:o=read(G/'outputs'/(oldtag+'.joint.json'))
                else:
                    calls=[joint_call(oldtag,p,OLDG/'outputs'/(oldtag+'.'+label+'.soft.txt'),OLDG/'outputs'/(oldtag+'.'+label+'.warm'),label) for label in ('prefix','chronological')]
                    choice=select_joint(p,oldtag,calls);o=choice['output']
                    dump('PILOT10_SEAL_'+lang,dict(output=pin(Path(choice['warm']))))
                keyfile(str(stem)+'.warm',o['key']);native_input(p,str(stem)+'.in');write(G/'inputs'/(tag+'.json'),p);tags.append(tag)
            anneal_batch(tags);rows.extend(read(R/('GRADE_'+'_'.join(tags)+'.json'))['rows'])
            dump('STAGE3_PROGRESS',dict(rows=rows))
    dump('STAGE3',dict(status='COMPLETE',rows=rows,calls=len(rows),passes=sum(r['pass_rule'] for r in rows),lowest_passing_known_percent=min((r['target'] for r in rows if r['pass_rule']),default=None),baseline_1309='0/4 at25% NONE'))
    clock('stage3_checkpoint');print(json.dumps(read(R/'STAGE3.json')),flush=True)

if __name__=='__main__':
    priority();mode=sys.argv[1]
    if mode=='stage0':stage0()
    elif mode=='build':build_extension()
    elif mode=='basin_prepare':basin_prepare()
    elif mode=='basin':basin()
    elif mode=='loss':loss_split()
    elif mode=='anatomy':baseline_anatomy()
    elif mode=='joint_controls':joint_controls()
    elif mode=='joint_measure':joint_measure()
    elif mode=='pilot':pilot()
