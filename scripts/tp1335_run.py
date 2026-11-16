"""Task-owned TRAJPROP controller: exact synthetic puzzle checks and timed children.
Run with PYTHONPATH=/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages
 generated/as1325/python/bin/python3 -B scripts/tp1335_run.py build|checks|ladder|stage1.
"""
import os
import sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[k] = '1'
import datetime as dt
import hashlib
import itertools
import json
import random
import resource
import shutil
import subprocess
import time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/tp1335'
R = ROOT/'results/trajprop_1335_20261116'
for part in ('tmp','cache','inputs','outputs'): (G/part).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
if not (G/'.gitignore').exists(): (G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'))
from em1330_model import Model, encrypt, decrypt, legal, readers, estimate


def read(p): return json.loads(Path(p).read_text())
def write(p, data):
    p = Path(p)
    temp = G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    temp.write_text(json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False)+'\n')
    temp.replace(p)
def pin(p):
    p = Path(p)
    return dict(path=str(p.relative_to(ROOT)), bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def event(name, **data):
    with (R/(name+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(), **data))+'\n')
def clock(stage, launch=False):
    elapsed = time.monotonic()-read(R/'START.json')['start_monotonic']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', stage=stage, elapsed_awake_seconds=elapsed, free_bytes=free)
    assert elapsed < 10800, 'three-hour task cap'
    if launch: assert free >= 6*1024**3, 'disk below6GiB'
    return elapsed

def cert(packet, key, law):
    return dict(legal=legal(key, packet['n'], packet['a'], law), exact_encrypt=encrypt(packet['crib'], key, packet['n'], packet['a']) == packet['ciphertext'], exact_decrypt=decrypt(packet['ciphertext'], key, packet['n'], packet['a']) == packet['crib'], characters=sum(map(len,packet['crib'])), messages=len(packet['crib']))
def plants(): return read(ROOT/'results/assignround_1325_20261116/PLANTS_pilot.json')['plants']
def prefix(packet):
    ids = {():0}; links=[]; obs=[]
    n,a=packet['n'],packet['a']
    for text,ct in zip(packet['crib'], packet['ciphertext']):
        w=()
        for i,(x,y) in enumerate(zip(text,ct)):
            obs.append((ids[w],n*x//a,y))
            if i==len(text)-1: continue
            child=w+(x,)
            if child not in ids:
                ids[child]=len(ids);links.append((ids[w],ids[child],x))
            w=child
    return len(ids),links,obs

def planning(packet, law, engine):
    if engine=='sat': return estimate(packet,law,True)
    s,l,o=prefix(packet);n,a=packet['n'],packet['a']
    # 2 forward/inverse 32-bit masks per entry; reserve100x for trail/queues/DFS.
    total=128*1024**2+100*(s+a)*n*2*4
    return dict(estimated_peak_bytes=total, estimated_peak_GiB=total/1024**3, allowed=total<12*1024**3, method='128MiB baseline +100x domain storage for reversible trail/queues/search', prefix_states=s, links=len(l))

def serialize(cfg):
    packet=read(ROOT/cfg['packet']);n,a=packet['n'],packet['a'];s,l,o=prefix(packet)
    q=cfg.get('names',[-1]*n)
    T=cfg.get('moves',[[-1]*n for _ in range(a)])
    lines=[' '.join(map(str,[n,a,n if cfg['law']=='free' else int(cfg['law'][1:]),cfg['cap']-2,cfg.get('enumlim',1),1335,int(cfg.get('restarts',True))])), ' '.join(map(str,q))]
    lines.extend(' '.join(map(str,row)) for row in T)
    lines.append(f'{s} {len(l)} {len(o)}')
    lines.extend(' '.join(map(str,row)) for row in l+o)
    block=cfg.get('block',[]); lines.append(str(len(block)))
    if block: lines.append(' '.join(map(str,block)))
    path=G/'inputs'/(cfg['tag']+'.txt');path.write_text('\n'.join(lines)+'\n')
    return path

def decode(flat,n,a):
    return dict(q=flat[a*n:(a+1)*n],T=[[(flat[x*n+r]-1)%n for r in range(n)] for x in range(a)])

def batch(configs):
    pending=list(configs);active=[];records=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);elapsed=clock('launch_'+cfg['tag'],True)
                assert elapsed+cfg['cap']<10700, 'insufficient task time'
                cfg['planning']=planning(read(ROOT/cfg['packet']),cfg['law'],cfg['engine']);assert cfg['planning']['allowed']
                write(G/'inputs'/(cfg['tag']+'_CONFIG.json'),cfg)
                if cfg['engine']=='traj': args=[str(G/'solver'),str(serialize(cfg)),str(G/'outputs'/(cfg['tag']+'.json'))]
                else: args=[sys.executable,'-B',__file__,'sat-child',str(G/'inputs'/(cfg['tag']+'_CONFIG.json'))]
                fd=(G/'tmp'/(cfg['tag']+'.log')).open('w')
                c=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT,cwd=ROOT)
                beg=time.monotonic(); active.append((c,cfg,fd,beg))
                event('CHILDREN',event='launch',tag=cfg['tag'],pid=c.pid,cap=cfg['cap'],planning=cfg['planning'])
            for c,cfg,fd,beg in active[:]:
                if c.poll() is None and time.monotonic()-beg>=cfg['cap']-1.5:
                    c.kill();event('CHILDREN',event='kill',tag=cfg['tag'],pid=c.pid,elapsed=time.monotonic()-beg)
                if c.poll() is not None:
                    c.wait();fd.close();elapsed=time.monotonic()-beg
                    out=G/'outputs'/(cfg['tag']+'.json')
                    data=read(out) if out.exists() else dict(status='NO_OUTPUT')
                    data.update(tag=cfg['tag'],engine=cfg['engine'],law=cfg['law'],k=cfg.get('k'),launch_to_reap_seconds=elapsed,child_returncode=c.returncode,outer_timeout=c.returncode==-9,planning=cfg['planning'],solver_version=cfg.get('solver_version','v1'))
                    if data.get('solutions'):
                        keys=[decode(flat,read(ROOT/cfg['packet'])['n'],read(ROOT/cfg['packet'])['a']) for flat in data['solutions']]
                        packet=read(ROOT/cfg['packet']); data['certificates']=[cert(packet,key,cfg['law']) for key in keys]
                        assert all(all(c[z] for z in ('legal','exact_encrypt','exact_decrypt')) for c in data['certificates'])
                        write(G/'outputs'/(cfg['tag']+'_KEYS.json'),keys)
                    if cfg['engine']=='traj':
                        data['solution_count']=len(data.pop('solutions',[]));data['root_domains_sha256']=hashlib.sha256(json.dumps(data.pop('root_domains',[])).encode()).hexdigest()
                    write(R/(cfg['tag']+'.json'),data);records.append(data)
                    event('CHILDREN',event='reap',tag=cfg['tag'],pid=c.pid,reaped=True,returncode=c.returncode,elapsed_seconds=elapsed)
                    active.remove((c,cfg,fd,beg));print(json.dumps({k:data.get(k) for k in ('tag','status','launch_to_reap_seconds','root_fixed','nodes')}),flush=True)
                    assert c.returncode in (0,-9), (cfg['tag'], (G/'tmp'/(cfg['tag']+'.log')).read_text()[-2000:])
            if active:time.sleep(.2)
    finally:
        for c,cfg,fd,beg in active:
            if c.poll() is None:c.kill()
            c.wait();fd.close();event('CHILDREN',event='exception_reap',tag=cfg['tag'],pid=c.pid,reaped=True)
    return records

def sat_child(cfgpath):
    try: os.nice(10)
    except OSError: pass  # Mac sandbox may reject an optional nice adjustment.
    cfg=read(cfgpath);beg=time.monotonic();packet=read(ROOT/cfg['packet']);m=Model(packet,cfg['law'],cfg.get('names'))
    for x,row in enumerate(cfg['moves']):
        if x:
            for r,v in enumerate(row):
                if v>=0:m.add([m.T[x][r][v]])
    # A propagation-only root observation; search-time permanent fixes are separate.
    consistent,_=m.s.propagate(); root=m.stats();out=G/'outputs'/(cfg['tag']+'.json')
    extra=dict(root_fixed=root['fixed_move_entries_lower_bound'],root_seconds=time.monotonic()-beg,root_consistent=consistent,root_model=root)
    status=None
    while time.monotonic()-beg<cfg['cap']-5:
        m.s.conf_budget(128);status=m.s.solve_limited();stats=m.stats()
        data=dict(**extra,status='SAT' if status else 'UNSAT' if status is False else 'CAPPED',elapsed_seconds=time.monotonic()-beg,model=stats,nodes=stats['sat']['decisions'],peak_rss_bytes=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        write(out,data)
        if status is not None:break
    if status is True:
        key=m.decode_key();data['certificate']=cert(packet,key,cfg['law']);assert all(data['certificate'][z] for z in ('legal','exact_encrypt','exact_decrypt'));write(G/'outputs'/(cfg['tag']+'_KEY.json'),key)
    write(out,data);m.close()

def build():
    clock('build_before',True)
    plan=dict(compiler='clang++ -std=c++17 -O3 -DNDEBUG',estimated_peak_GiB=1.0,allowed_peak_GiB=12)
    beg=time.monotonic()
    source=ROOT/'scripts'/('tp1335_forward_baseline.cpp' if os.environ.get('TP_VERSION')=='v1' else 'tp1335_solver.cpp')
    c=subprocess.run(['clang++','-std=c++17','-O3','-DNDEBUG',str(source),'-o',str(G/'solver')],cwd=ROOT,capture_output=True,text=True,timeout=120)
    assert c.returncode==0,c.stderr
    write(R/'BUILD.json',dict(**plan,seconds=time.monotonic()-beg,source=pin(source),binary=pin(G/'solver')))
    clock('build_checkpoint')

def brute(packet,law,names):
    # Same complete candidate oracle as1330, copied to avoid its controller side effects.
    n,a=packet['n'],packet['a'];rs=readers(n,a);perms=list(itertools.permutations(range(n)))
    rows=[[p for p in perms if (law=='free' or sum(r!=v for r,v in enumerate(p))<=int(law[1:])) and all((p[r]+1)%n!=rs[j] for r in rs)] for j in range(1,a)]
    out=set();trials=0
    for q in [tuple(names)] if names is not None else perms:
        for T in itertools.product(*rows):
            trials+=1;key=dict(q=list(q),T=[list(range(n))]+[list(p) for p in T])
            if all(encrypt([pt],key,n,a)[0]==ct for pt,ct in zip(packet['crib'],packet['ciphertext'])):out.add(tuple(q)+tuple(v for p in T for v in p))
    return out,trials

def tiny_child():
    # The exact same seed, generator and four full key-set checks as1330.
    rng=random.Random(133000);tests=[]
    for law in ('free','W3'):
        n,a=5,3;rs=readers(n,a);T=[list(range(n))]
        for j in range(1,a):
            while True:
                p=list(range(n));rng.shuffle(p)
                if (law=='free' or sum(r!=v for r,v in enumerate(p))<=3) and all((p[r]+1)%n!=rs[j] for r in rs):T.append(p);break
        q=list(range(n));rng.shuffle(q);key=dict(q=q,T=T)
        text=[[rng.randrange(a) for _ in range(8)] for _ in range(3)];packet=dict(n=n,a=a,crib=text,ciphertext=encrypt(text,key,n,a))
        for supplied in (True,False):
            tag=f'TINY_{law}_{supplied}';pp=G/'inputs'/(tag+'.json');write(pp,packet)
            cfg=dict(tag=tag,packet=str(pp.relative_to(ROOT)),engine='traj',law=law,cap=60,enumlim=1000000,restarts=False)
            if supplied:cfg['names']=q
            inp=serialize(cfg);output=G/'outputs'/(tag+'.json')
            # The tiny controller uses only one nested worker at a time.
            proc=subprocess.run([str(G/'solver'),str(inp),str(output)],timeout=60,check=True)
            gotdata=read(output);assert gotdata['status'] in ('ALL','UNSAT'),gotdata
            got=set()
            for flat in gotdata['solutions']:
                k=decode(flat,n,a);got.add(tuple(k['q'])+tuple(v for row in k['T'][1:] for v in row))
                assert all(cert(packet,k,law)[z] for z in ('legal','exact_encrypt','exact_decrypt'))
            wanted,trials=brute(packet,law,q if supplied else None)
            size=estimate(packet,law,supplied);assert size['allowed'];event('TINY_MEMORY',tag=tag,planning=size)
            m=Model(packet,law,q if supplied else None);sat=set()
            while m.s.solve():
                k=m.decode_key();sat.add(tuple(k['q'])+tuple(v for row in k['T'][1:] for v in row));m.add([-lit for lit in m.key_literals(k)])
            m.close();assert got==wanted==sat,(tag,len(got),len(wanted),len(sat))
            tests.append(dict(tag=tag,brute_candidates=trials,solutions=len(got),exact_set_agreement=True,trajectory_nodes=gotdata['nodes'],root_fixed=gotdata['root_fixed'],sat_planning=size))
    write(R/'TINY.json',dict(pass_all=True,tests=tests,partial_block_tests=[] if os.environ.get('TP_VERSION')=='v1' else tiny_block_checks()))

def tiny_block_checks():
    records=[];n,a=4,2;law='free';key=dict(q=[2,0,3,1],T=[list(range(n)),[0,1,3,2]])
    text=[[1,0]];packet=dict(n=n,a=a,crib=text,ciphertext=encrypt(text,key,n,a))
    for supplied in (True,False):
        tag=f'BLOCK_{supplied}';pp=G/'inputs'/(tag+'.json');write(pp,packet)
        cfg=dict(tag=tag,packet=str(pp.relative_to(ROOT)),engine='traj',law=law,cap=60,enumlim=1000000,restarts=False)
        if supplied:cfg['names']=key['q']
        wanted,trials=brute(packet,law,key['q'] if supplied else None)
        out=G/'outputs'/(tag+'.json');subprocess.run([str(G/'solver'),str(serialize(cfg)),str(out)],timeout=60,check=True)
        data=read(out);got=set(tuple(decode(f,n,a)['q'])+tuple(v for row in decode(f,n,a)['T'][1:] for v in row) for f in data['solutions'])
        assert got==wanted
        selected=data['solutions'][0];used=observable_entries(packet,decode(selected,n,a));cfg['block']=[v if u else -1 for v,u in zip(selected,used)];cfg['tag']=tag+'_EXCLUDE_READ'
        out=G/'outputs'/(cfg['tag']+'.json');subprocess.run([str(G/'solver'),str(serialize(cfg)),str(out)],timeout=60,check=True)
        data=read(out);remaining=set()
        for raw in wanted:
            f=list(range(1,n))+[0]+[(v+1)%n for v in raw[n:]]+list(raw[:n])
            if any(u and v!=w for v,w,u in zip(f,selected,used)):remaining.add(raw)
        got=set(tuple(decode(f,n,a)['q'])+tuple(v for row in decode(f,n,a)['T'][1:] for v in row) for f in data['solutions'])
        assert got==remaining,(tag,len(got),len(remaining))
        records.append(dict(names_supplied=supplied,candidates=trials,all_solutions=len(wanted),solutions_after_read_path_block=len(got),blocked_entries=sum(used),unread_entries=len(used)-sum(used),exact_set_agreement=True))
    return records

def checks():
    clock('stage0_checks_before',True)
    fd=(G/'tmp/tiny_controller.log').open('w');c=subprocess.Popen([sys.executable,'-B',__file__,'tiny-child'],stdout=fd,stderr=subprocess.STDOUT)
    event('CHILDREN',event='launch',tag='tiny_controller',pid=c.pid,cap=180)
    try:c.wait(timeout=180)
    finally:
        if c.poll() is None:c.kill()
        c.wait();fd.close();event('CHILDREN',event='reap',tag='tiny_controller',pid=c.pid,reaped=True,returncode=c.returncode)
    assert c.returncode==0,(G/'tmp/tiny_controller.log').read_text()
    configs=[];roundtrips=[]
    for p in plants():
        packet=read(ROOT/p['input']['path']);ans=read(ROOT/p['answer']['path']);certificate=cert(packet,ans['key'],p['law']);assert all(certificate[z] for z in ('legal','exact_encrypt','exact_decrypt'))
        roundtrips.append(dict(tag=p['tag'],certificate=certificate,input_pin=pin(ROOT/p['input']['path']),answer_pin=pin(ROOT/p['answer']['path'])))
        configs.append(dict(tag='WITNESS_'+p['tag'],engine='traj',packet=p['input']['path'],law=p['law'],cap=120,names=ans['key']['q'],moves=ans['key']['T'],solver_version='v1' if os.environ.get('TP_VERSION')=='v1' else 'v2'))
    records=batch(configs);assert all(r['status']=='SAT' for r in records)
    write(R/'CHECKS.json',dict(pass_all=True,tiny=read(R/'TINY.json'),witnesses=records,roundtrips=roundtrips))
    clock('stage0_checks_checkpoint')

def ladder():
    clock('stage0_ladder_before');assert read(R/'CHECKS.json')['pass_all']
    records=[]
    for k in (1,3,8,14,26):
        configs=[]
        for p in plants():
            ans=read(ROOT/p['answer']['path']);n=len(ans['key']['q']);moves=[row if x==0 or x>k else [-1]*n for x,row in enumerate(ans['key']['T'])]
            for engine in ('traj','sat'):
                configs.append(dict(tag=f'L{k}_{engine}_{p["tag"]}',engine=engine,k=k,packet=p['input']['path'],law=p['law'],names=ans['key']['q'],moves=moves,cap=300))
        records.extend(batch(configs));write(R/'LADDER.json',dict(unknown_letter_order='ascending IDs1..k; all entries of those rows hidden',rungs=[1,3,8,14,26],records=records,complete=k==26))
        clock(f'stage0_ladder_checkpoint_k{k}')


def stage1():
    clock('stage1_before');lad=read(R/('LADDER_FINAL.json' if (R/'LADDER_FINAL.json').exists() else 'LADDER.json'));assert lad['complete']
    tr=[r for r in lad['records'] if r['engine']=='traj' and r['k']>=8 and r['status']=='SAT']
    assert tr,'stage0 stop rule; no trajectory solution at k>=8'
    configs=[]
    for p in plants():
        ans=read(ROOT/p['answer']['path']);configs.append(dict(tag='NAMES_'+p['tag'],engine='traj',packet=p['input']['path'],law=p['law'],names=ans['key']['q'],cap=1200,solver_version='v2'))
    records=batch(configs);uc=[]
    for cfg,r in zip(configs,sorted(records,key=lambda r:next(i for i,c in enumerate(configs) if c['tag']==r['tag']))):
        if r['status']=='SAT':
            flat=read(G/'outputs'/(cfg['tag']+'.json'))['solutions'][0];key=decode(flat,read(ROOT/cfg['packet'])['n'],read(ROOT/cfg['packet'])['a']);mask=observable_entries(read(ROOT/cfg['packet']),key);block=[v if used else -1 for v,used in zip(flat,mask)];uc.append(dict(cfg,tag='UNIQUE_'+cfg['tag'],cap=600,block=block))
    unique=batch(uc);write(R/'STAGE1.json',dict(records=records,solved=sum(r['status']=='SAT' for r in records),uniqueness=unique))
    clock('stage1_checkpoint')

def observable_entries(packet,key):
    n,a=packet['n'],packet['a'];used=[False]*((a+1)*n)
    for text in packet['crib']:
        for i,x in enumerate(text):
            p=n*x//a
            for j in range(i-1,-1,-1):
                y=text[j];used[y*n+p]=True;p=(key['T'][y][p]+1)%n
            used[a*n+p]=True
    return used

def revise_ladder():
    clock('v2_before',True)
    # Preserve the complete forward-key-only baseline, including all raw outputs.
    assert read(R/'LADDER.json')['complete']
    shutil.copytree(G/'outputs',G/'v1_outputs',dirs_exist_ok=True)
    shutil.copy2(G/'solver',G/'solver_v1')
    for name in ('BUILD','CHECKS','TINY'):
        shutil.copy2(R/(name+'.json'),R/(name+'_V1.json'))
    write(R/'V2_PROTOCOL.json',dict(utc=utc(),source=pin(ROOT/'scripts/tp1335_solver.cpp'),controller=pin(ROOT/'scripts/tp1335_run.py'),change='MRV now considers forward and inverse key/state domains; unchanged constraints and propagation. Partial-key blocking skips explicitly unread entries. Forward-key-only v1 baseline preserved.',budget='Same300s ladder and1200s names-supplied;2workers; parent kill margin increased to1.5s before nominal cap',controls='Reuse frozenSAT controls with identical fixed rows; no SAT model changes',uniqueness='Trace every emission backward through the selected key; block only F/Q entries on those paths, leaving all other entries unconstrained. Alternative keys are independently replayed.'))
    build();checks();records=[]
    for k in (1,3,8,14,26):
        configs=[]
        for p in plants():
            ans=read(ROOT/p['answer']['path']);n=len(ans['key']['q']);moves=[row if x==0 or x>k else [-1]*n for x,row in enumerate(ans['key']['T'])]
            configs.append(dict(tag=f'V2_L{k}_traj_{p["tag"]}',engine='traj',k=k,packet=p['input']['path'],law=p['law'],names=ans['key']['q'],moves=moves,cap=300,solver_version='v2'))
        records.extend(batch(configs));sat=[r for r in read(R/'LADDER.json')['records'] if r['engine']=='sat']
        write(R/'LADDER_FINAL.json',dict(unknown_letter_order='ascending IDs1..k',rungs=[1,3,8,14,26],records=records+sat,complete=k==26,native_version='v2',sat_control='unchanged frozen1330 model; controls reused from original ladder'))
        clock(f'v2_ladder_checkpoint_k{k}')

def run_unique(configs,records):
    unique=[]
    bytag={r['tag']:r for r in records}
    for cfg in configs:
        if bytag[cfg['tag']]['status']!='SAT':continue
        packet=read(ROOT/cfg['packet']);flat=read(G/'outputs'/(cfg['tag']+'.json'))['solutions'][0]
        key=decode(flat,packet['n'],packet['a']);mask=observable_entries(packet,key)
        unique.append(dict(cfg,tag='UNIQUE_'+cfg['tag'],cap=600,block=[v if u else -1 for v,u in zip(flat,mask)]))
    return batch(unique)

def stage2():
    clock('stage2_before');assert read(R/'STAGE1.json')['solved']>=3
    # Freeze null construction before generating the shuffled text.
    write(R/'STAGE2_PROTOCOL.json',dict(utc=utc(),solver=pin(G/'solver'),source=pin(ROOT/'scripts/tp1335_solver.cpp'),budget=1200,uniqueness=600,workers=2,null_seed=133502,null='Shuffle all supplied text symbols, retaining message lengths and ciphertext; oneW8EN and onefreeFI packet',success='at least3/4 legal exact message replays, with read-path uniqueness checks; nulls must beUNSAT or capped; report anySAT plainly'))
    configs=[]
    for p in plants():configs.append(dict(tag='UNKNOWN_'+p['tag'],engine='traj',packet=p['input']['path'],law=p['law'],cap=1200,solver_version='v2'))
    rng=random.Random(133502)
    for tag in ('pilot_W8_en','pilot_free_fi'):
        p=next(p for p in plants() if p['tag']==tag);packet=read(ROOT/p['input']['path']);flat=[x for row in packet['crib'] for x in row];rng.shuffle(flat);offset=0
        for i,row in enumerate(packet['crib']):packet['crib'][i]=flat[offset:offset+len(row)];offset+=len(row)
        path=G/'inputs'/('NULL_'+tag+'.json');write(path,packet)
        configs.append(dict(tag='NULL_'+tag,engine='traj',packet=str(path.relative_to(ROOT)),law=p['law'],cap=1200,solver_version='v2'))
    records=batch(configs);primary=[r for r in records if r['tag'].startswith('UNKNOWN_')];nulls=[r for r in records if r['tag'].startswith('NULL_')]
    unique=run_unique(configs[:4],primary);solved=sum(r['status']=='SAT' for r in primary)
    write(R/'STAGE2.json',dict(records=primary,nulls=nulls,solved=solved,uniqueness=unique,passes=solved>=3 and all(r['status'] in ('UNSAT','CAPPED') for r in nulls)))
    clock('stage2_checkpoint')

if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='sat-child':sat_child(sys.argv[2])
    elif cmd=='tiny-child':tiny_child()
    else:{'build':build,'checks':checks,'ladder':ladder,'stage1':stage1,'revise':revise_ladder,'stage2':stage2}[cmd]()
