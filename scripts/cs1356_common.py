"""CONFSEL1356: synthetic reset-deck puzzle experiments and timed receipts."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time,html,unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/cs1356';R=ROOT/'results/confsel_1356_20261117';PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    src=Path(path).read_text()
    if Path(path).name=='tq1283_replay.py':src=src.replace('np.load(G/f\'lm_{packet["language"]}.npz\')','tables_for(packet["language"])')
    nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
import numpy as np
_TABLES={}
def tables_for(lang):
    if lang not in _TABLES:
        with np.load(G/f'lm_{lang}.npz') as d:_TABLES[lang]={k:d[k] for k in d.files}
    return _TABLES[lang]
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/ln1350_run.py',{'lm_score','grade','asout','prefix','serialize'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse','native_input'},globals())
defs(ROOT/'scripts/ln1350_lns.py',{'name_block','row_weights','block','readability'},globals())
def clock(stage,launch=False):
    elapsed=time.monotonic()-read(R/'START.json')['start_monotonic'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free));assert elapsed<14400,'FOUR_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed

def timed(args,tag,cap,cwd=ROOT):
    clock('launch_'+tag,True);beg=time.monotonic();fd=(G/'tmp'/(tag+'.log')).open('w');c=None
    try:
        c=subprocess.Popen(list(map(str,args)),cwd=cwd,stdout=fd,stderr=subprocess.STDOUT);event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,cap=cap,args=list(map(str,args))))
        try:c.wait(timeout=cap)
        except subprocess.TimeoutExpired:c.kill()
    finally:
        if c is not None:
            if c.poll() is None:c.kill()
            c.wait();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,seconds=time.monotonic()-beg))
        fd.close()
    assert c.returncode in (0,-9),(tag,(G/'tmp'/(tag+'.log')).read_text()[-5000:])
    return c.returncode

def checkpoint(label,extra=()):
    clock('checkpoint_'+label)
    paths=['scripts/cs1356_common.py','results/confsel_1356_20261117',*extra]
    subprocess.run(['git','add','--',*paths],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','CONFSEL1356: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],timeout=60,check=True)
    raise RuntimeError('PUSH_FAILED')

def stage0ab():
    clock('stage0ab_before',True)
    for src,out,expected in [('tt1298_search.cpp','search','a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'),('ln1350_refill.cpp','refill','11babad34fa3b06a5c864fb68d69b97616badeb5a99be44a47f5cbd11bcb697a')]:
        assert timed(['clang++','-O3','-std=c++17',ROOT/'scripts'/src,'-o',G/out],'build_'+out,120)==0
        assert pin(G/out)['sha256']==expected,(out,pin(G/out))
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            old=ROOT/f'generated/ln1350/lm_{lang}.{ext}';shutil.copyfile(old,G/old.name)
    oldR=ROOT/'results/lnsrepair_1350_20261117';replays=[];states=[]
    for row in read(oldR/'REPLAY.json')['rows']:
        for f in ('state','input','answer'):assert pin(ROOT/row[f]['path'])==row[f]
        p=read(ROOT/row['input']['path']);out=read(ROOT/row['state']['path']);ans=read(ROOT/row['answer']['path']);actual=grade(p,ans,out);pr=projection(p,out['key'])
        assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
        assert all(actual[k]==row[k] for k in actual)
        states.append(dict(tag=row['tag'],packet=row['input']['path'],state=row['state']['path'],answer=row['answer']['path']))
        replays.append(dict(tag=row['tag'],**actual,reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],objective=pr['objective']))
    fresh=read(oldR/'FRESH.json');seals=read(oldR/'FRESH_SELECTION.json')['rows'];ins={r['tag']:r for r in read(oldR/'FRESH_INPUTS.json')['rows']}
    for tag in ('fresh0_en','fresh1_en'):
        row=next(r for r in fresh['rows'] if r['tag']==tag);receipt=seals[tag];assert pin(ROOT/receipt['path'])==receipt
        inp=ins[tag];assert pin(ROOT/inp['input']['path'])==inp['input'] and pin(ROOT/inp['answer']['path'])==inp['answer']
        p=read(ROOT/inp['input']['path']);out=read(ROOT/receipt['path']);ans=read(ROOT/inp['answer']['path']);actual=grade(p,ans,out);pr=projection(p,out['key'])
        assert pr['text']==out['plaintext'] and abs(pr['objective']-out['objective'])<1e-7
        assert all(actual[k]==row[k] for k in actual)
        states.append(dict(tag=tag,packet=inp['input']['path'],state=receipt['path'],answer=inp['answer']['path']))
        replays.append(dict(tag=tag,**actual,reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],objective=pr['objective']))
    certs=[]
    for tag,op,receipt,field in [('oracle','generated/ln1350/outputs/ORACLE_en1_r716_s0.json','ORACLE_en1_r716_s0.json','certified_best'),('blind_v2','generated/ln1350/outputs/en1_r716_s0_lns_v2_FINAL.json','en1_r716_s0_lns_v2_FINAL.json',None)]:
        rec=read(oldR/receipt);assert pin(ROOT/op)==rec['output'];data=read(ROOT/op);out=asout(data[field]) if field else data
        p=read(ROOT/'generated/rg1346/inputs/en1_r716.json');ans=read(ROOT/'generated/rg1346/answers/en1_r716.json');actual=grade(p,ans,out);expected=rec[field] if field else rec
        assert all(actual[k]==expected[k] for k in actual);assert actual['certified'] and physical(out['plaintext'],out['key'],29)==p['ciphertext']
        # Fixed-key native replay checks rebuilt refill arithmetic and evaluation.
        sp=G/'inputs'/('replay_'+tag+'.json');write(sp,out)
        cfg=dict(tag='replay_'+tag,packet='generated/rg1346/inputs/en1_r716.json',state=str(sp.relative_to(ROOT)),B=[],N=[],cap=15,seed=13560000)
        dest=G/'outputs'/(cfg['tag']+'.json');assert timed([G/'refill',serialize(cfg),dest,'keys'],cfg['tag'],15)==0
        replay=read(dest);assert replay['status']=='ALL' and replay['prefix_completions']==1
        got=asout(replay['certified_best']);assert got['key']==out['key'] and got['plaintext']==out['plaintext'] and abs(got['lm']-out['lm'])<1e-7
        certs.append(dict(tag=tag,receipt=pin(oldR/receipt),saved=pin(ROOT/op),native=pin(dest),**actual))
    dump('STAGE0_AB',dict(status='PASS',binary=pin(G/'search'),refill=pin(G/'refill'),states=replays,certificates=certs,awake_seconds=clock('stage0ab_after')))
    dump('DEV_STATES',dict(states=states,truth_for_replay_and_grading_only=True));print(json.dumps(dict(stage0ab='PASS',states=replays)),flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
