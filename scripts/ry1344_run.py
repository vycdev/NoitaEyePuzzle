"""ROWSETS1344 synthetic-only lazy move-set controller; inherited inputs read only."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k]='1'
import ast,array,collections,datetime as dt,hashlib,itertools,json,random,shutil,statistics,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/ry1344';R=ROOT/'results/rowsets_1344_20261117';OLD=ROOT/'generated/mf1322';FU=ROOT/'generated/fu1343'
PY='/Users/vycdev/eyeloop/venv/bin/python';START=dt.datetime.fromisoformat('2026-11-16T23:11:26+00:00');LIMIT=12600
for d in ('tmp','cache','inputs','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage,launch=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'TASK_TIME_LIMIT'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/mf1322_run.py',{'beam_input','beam_parse','lm_score'})
defs(ROOT/'scripts/fu1343_run.py',{'rawrows','fixedfile','truthfile','metrics'})
def packet(la):return read(OLD/f'inputs/{la}_25.json')
def answer(la):return read(OLD/f'answers/p29_{la}.json')
def child(args,tag,cap):
    clock('launch_'+tag,True);beg=time.monotonic();fd=(G/'tmp'/(tag+'.log')).open('w');c=None
    try:
        c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap))
        c.wait(timeout=cap)
    finally:
        if c is not None:
            if c.poll()is None:c.kill();c.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
        fd.close()
    assert c.returncode==0,(tag,c.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
    return time.monotonic()-beg
def setup():
    clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=LIMIT,initial_free_bytes=115600000*1024,workers=1,synthetic_only=True,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/ry1344*','generated/ry1344','results/rowsets_1344_20261117','notes/ROWSETS_20261117.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map outputs'],input_allowlist=['scripts/fu1343*','scripts/mf1322*','scripts/tq1283_common.py','generated/fu1343/inputs exact tiny, fixed, truth, shuffle packets','generated/mf1322/inputs/{en,fi}_25.json','generated/mf1322/answers/p29_{en,fi}.json','generated/mf1322/lm_{en,fi}.bin','results/firstuse_1343_20261116/{PLAN,TINY,CELL_*,RANKS,STAGE0}.json/tsv','named context notes, ledger, map, AGENTS'],forbidden=['Eye inputs','private fixture','all other clone writes','ls1339','oc1342','tctime_1298_resume']))
    pins=[pin(ROOT/p)for p in ('AGENTS.md','scripts/fu1343_search.cpp','scripts/fu1343_run.py','scripts/mf1322_beam.cpp','scripts/tq1283_common.py','scripts/mf1322_run.py')]
    cat=rawrows(29)
    for la in ('en','fi'):
        for p in (OLD/f'inputs/{la}_25.json',OLD/f'answers/p29_{la}.json',OLD/f'lm_{la}.bin'):pins.append(pin(p))
        beam_input(packet(la),G/f'inputs/{la}.in');truthfile(G/f'inputs/{la}.truth',answer(la)['key'],answer(la)['plaintext'])
        beam_input(read(FU/f'inputs/{la}_null.json'),G/f'inputs/{la}_null.in')
        order=random.Random(1343100+(la=='fi')).sample(range(1,27),26)
        for k in (0,1,3,8,14,26):fixedfile(G/f'inputs/{la}_k{k}.fixed',answer(la)['key'],order[:k],cat)
    for n in (5,6,7):
        for p in (0,1,2):
            for suffix in ('in','fixed'):shutil.copyfile(FU/f'inputs/tiny_{n}_{p}.{suffix}',G/f'inputs/tiny_{n}_{p}.{suffix}')
    dump('PINS',dict(inputs=pins))
    child(['clang++','-O3','-std=c++17',ROOT/'scripts/ry1344_search.cpp','-o',G/'rowsets'],'compile',120)
    clock('stage0_setup_checkpoint')
def tiny():
    rows=[]
    for n in (5,6,7):
        for prefix in (0,1,2):
            tag=f'tiny_{n}_{prefix}';out=G/f'outputs/{tag}.json'
            child([G/'rowsets','oracle',G/f'inputs/{tag}.in',G/f'inputs/{tag}.fixed',out,'unused',180],tag,190)
            rows.append(dict(tag=tag,**read(out)));print(rows[-1],flush=True)
    assert all(r['status']=='PASS'for r in rows);dump('TINY',dict(status='PASS',rows=rows));clock('stage0_tiny_checkpoint')
def solve(la,k,cap=300,w=64,control=False,witness=False,monitor=False):
    tag=f'{la}_k{k}'+('_control'if control else'')+('_witness'if witness else'');out=G/f'outputs/{tag}.json'
    args=[G/'rowsets','witness'if witness else'search',G/f'inputs/{la}{"_null"if control else""}.in',G/f'inputs/{la}_k{k}.fixed',out,OLD/f'lm_{la}.bin',cap,w]
    if witness or monitor:args.append(G/f'inputs/{la}.truth')
    child(args,tag,cap+20);event('SEALS',dict(tag=tag,output=pin(out)));o=read(out)
    o['median_nodes']=statistics.median(o['node_counts'])
    p=read(FU/f'inputs/{la}_null.json')if control else packet(la);mt=metrics(p,o,answer(la))
    row=dict(tag=tag,language=la,k=k,control=control,witness=witness,cap=cap,**{key:o[key]for key in ('status','seconds','depth','peak_nodes','median_nodes','peak_set_size','peak_boxes_per_node','selected_boxes','domain_objects','partitions','operations','pruned_text_nodes','largest_true_split_set')},**mt)
    dump('CELL_'+tag,row);print(json.dumps(row),flush=True);clock(tag+'_checkpoint');return row
def stage0():
    clock('stage0_full_before',True);roundtrips=[]
    for la in ('en','fi'):
        p=packet(la);a=answer(la);assert legal(a['key'],29)and encrypt(a['plaintext'],a['key'],29)==p['ciphertext']and decrypt(p['ciphertext'],a['key'],29)==a['plaintext']
        r=solve(la,0,120);assert r['certificate']and r['correct']==1027
        o=read(G/f'outputs/{la}_k0.json');table=array.array('d');table.frombytes((OLD/f'lm_{la}.bin').read_bytes());assert abs(lm_score(o['plaintext'],table)-o['lm'])<1e-8
        roundtrips.append(r)
    witness=solve('en',8,600,0,witness=True);assert witness['status']=='WITNESS_PASS'and witness['depth']==1027
    regress=[]
    for k in (1,3):
        for la in ('en','fi'):
            r=solve(la,k);assert r['certificate']and r['correct']==1027;regress.append(r)
    dump('STAGE0',dict(status='PASS',tiny=read(R/'TINY.json'),known_key_roundtrips=roundtrips,truth_membership=witness,truth_membership_method='Width0 symbolic true-interpretation spine: all row alternatives within that text/name node retained; after generating every successor verify the true interpretation and true move tuple remain represented at every emission. Other text/name branches are not enumerated in this diagnostic.',regressions=regress));clock('stage0_checkpoint')
def prepare():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before')
    dump('PLAN',dict(version='ROWSETSv1',width=64,solver=pin(ROOT/'scripts/ry1344_search.cpp'),score='Unchanged1322:64/legal emission+20/supplied match+conditional1-4gram LM. Chronological emission beam; move ties stay within one text/name node. Shared row domains in union-of-products retain all correlations.',jobs=[dict(language=la,k=k,cap=300 if k==8 else 1200,control=c)for k in (8,14,26)for la in ('en','fi')for c in (False,True)],go='k8 certifies both languages in300s, control uncertified and larger sets or more nodes at equal time. Otherwise STOP. Larger ladder cells are descriptive and do not override k8 GO.',seed_en=1343100,seed_fi=1343101,inputs='Exact1343 plants,nested damaged sets and no-repeat prefix-preserving shuffled suffixes;253of1027supplied,names unknown.'))
    clock('stage1_prepare_checkpoint')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='setup':setup()
    elif cmd=='tiny':tiny()
    elif cmd=='stage0':stage0()
    elif cmd=='prepare':prepare()
    elif cmd=='cell':solve(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),control='control'in sys.argv[5:],witness='witness'in sys.argv[5:],monitor='monitor'in sys.argv[5:])
