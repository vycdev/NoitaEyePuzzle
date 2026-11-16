"""Synthetic BINDSETS1345 controller. Earlier packets and code remain read only."""
import os,sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):os.environ[k]='1'
import ast,array,datetime as dt,hashlib,itertools,json,math,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/bs1345';R=ROOT/'results/bindsets_1345_20261117';OLD=ROOT/'generated/mf1322';FU=ROOT/'generated/fu1343';RY=ROOT/'generated/ry1344'
START=dt.datetime.fromisoformat('2026-11-16T23:32:38+00:00');LIMIT=12600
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
    with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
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
    clock('launch_'+tag,True);beg=time.monotonic();c=None
    with (G/'tmp'/(tag+'.log')).open('w')as fd:
        try:
            c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT);event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap));c.wait(timeout=cap)
        finally:
            if c is not None:
                if c.poll()is None:c.kill();c.wait()
                event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
    assert c.returncode==0,(tag,c.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
def setup():
    clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=LIMIT,initial_free_bytes=115600000*1024,workers=1,synthetic_only=True,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/bs1345*','generated/bs1345','results/bindsets_1345_20261117','notes/BINDSETS_20261117.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map outputs'],input_allowlist=['scripts/ry1344_search.cpp','scripts/mf1322_beam.cpp','scripts/tq1283_common.py','scripts/mf1322_run.py','scripts/fu1343_run.py','generated/fu1343/inputs/{en,fi}_null.json','generated/ry1344/inputs exact tiny and fixed files','generated/mf1322/inputs/{en,fi}_25.json','generated/mf1322/answers/p29_{en,fi}.json','generated/mf1322/lm_{en,fi}.bin','named context notes,ledger,map,AGENTS'],memory_limit_mib=768))
    pins=[pin(ROOT/p)for p in ('AGENTS.md','scripts/ry1344_search.cpp','scripts/mf1322_beam.cpp','scripts/tq1283_common.py','scripts/mf1322_run.py','scripts/fu1343_run.py')]
    for la in ('en','fi'):
        for p in (OLD/f'inputs/{la}_25.json',OLD/f'answers/p29_{la}.json',OLD/f'lm_{la}.bin',FU/f'inputs/{la}_null.json'):pins.append(pin(p))
        for suffix in ('in','truth') :shutil.copyfile(RY/f'inputs/{la}.{suffix}',G/f'inputs/{la}.{suffix}')
        shutil.copyfile(RY/f'inputs/{la}_null.in',G/f'inputs/{la}_null.in')
        for k in (0,1,3,8,14,26):shutil.copyfile(RY/f'inputs/{la}_k{k}.fixed',G/f'inputs/{la}_k{k}.fixed')
    for n in (5,6,7):
        for p in (0,1,2):
            for suffix in ('in','fixed'):shutil.copyfile(RY/f'inputs/tiny_{n}_{p}.{suffix}',G/f'inputs/tiny_{n}_{p}.{suffix}')
    dump('PINS',dict(inputs=pins));source=(ROOT/'scripts/ry1344_search.cpp').read_text();assert source.count('int main(')==1;(G/'rowsets_library.hpp').write_text(source.replace('int main(','int inherited_ry1344_main('))
    child(['clang++','-O3','-std=c++17','-I'+str(ROOT/'scripts'),'-I'+str(G),ROOT/'scripts/bs1345_search.cpp','-o',G/'bindsets'],'compile',120)
    dump('INITIAL_PRECHECK',dict(issue='Nested inherited main macro produced duplicate main in initial compile; fixed before any search by read-only generated adapter renaming only the ROWSETS entry point.',scientific_results_affected=False))
    clock('stage0_setup_checkpoint')
def tiny():
    rows=[]
    for n in (5,6,7):
        for p in (0,1,2):
            tag=f'tiny_{n}_{p}';out=G/f'outputs/{tag}.json';child([G/'bindsets','oracle',G/f'inputs/{tag}.in',G/f'inputs/{tag}.fixed',out,'unused',180,0],tag,190);r=dict(tag=tag,**read(out));assert r['status']=='PASS';rows.append(r);print(r,flush=True)
    dump('TINY',dict(status='PASS',rows=rows));clock('stage0_tiny_checkpoint')
def solve(la,k,cap=300,control=False,witness=False,monitor=True,memory=768):
    tag=f'{la}_k{k}'+('_control'if control else'')+('_prefix_witness'if witness else'');out=G/f'outputs/{tag}.json'
    args=[G/'bindsets','prefix_witness'if witness else'search',G/f'inputs/{la}{"_null"if control else""}.in',G/f'inputs/{la}_k{k}.fixed',out,OLD/f'lm_{la}.bin',cap,64,G/f'inputs/{la}.truth',memory]
    child(args,tag,cap+30);event('SEALS',dict(tag=tag,output=pin(out)));o=read(out);p=read(FU/f'inputs/{la}_null.json')if control else packet(la);mt=metrics(p,o,answer(la))
    row=dict(tag=tag,language=la,k=k,control=control,witness=witness,cap=cap,**{key:v for key,v in o.items()if key not in ('key','plaintext','node_counts')},**mt)
    dump('CELL_'+tag,row);clock(tag+'_checkpoint');print(json.dumps(row),flush=True);return row
def stage0():
    clock('stage0_full_before');roundtrips=[];regress=[];witness=[]
    for la in ('en','fi'):
        p=packet(la);a=answer(la);assert legal(a['key'],29)and encrypt(a['plaintext'],a['key'],29)==p['ciphertext']and decrypt(p['ciphertext'],a['key'],29)==a['plaintext']
        r=solve(la,0,120);assert r['certificate']and r['correct']==1027;roundtrips.append(r)
        o=read(G/f'outputs/{la}_k0.json');table=array.array('d');table.frombytes((OLD/f'lm_{la}.bin').read_bytes());assert abs(lm_score(o['plaintext'],table)-o['lm'])<1e-8
    for k in (1,3):
        for la in ('en','fi'):
            r=solve(la,k,300);assert r['certificate']and r['correct']==1027;regress.append(r)
    for la in ('en','fi'):
        r=solve(la,8,300,witness=True);assert r['status']=='PREFIX_WITNESS_PASS'and r['truth_retained']and r['prefix_processed']==253;witness.append(r)
    dump('STAGE0',dict(status='PASS',tiny=read(R/'TINY.json'),known_key_roundtrips=roundtrips,regressions=regress,prefix_truth_witnesses=witness,prefix_counts='Diagnostic lower/upper bounds supplied with Stage1; witness runs filter by truth and do not earn recovery credit.'))
    bounds();clock('stage0_checkpoint')
def bounds():
    rows=[];cat=rawrows(29)
    for la in ('en','fi'):
        p=packet(la);fixed=list(map(int,(G/f'inputs/{la}_k8.fixed').read_text().split()));g=len({c for ct,cr in zip(p['ciphertext'],p['crib'])for c,x in zip(ct,cr)if x is not None});w=read(R/f'CELL_{la}_k8_prefix_witness.json')
        choices=[1 if k>=0 else sum(all((r[s]+1)%29!=p['readers'][x]for s in p['readers'])for r in cat)for x,k in enumerate(fixed)];forced={}
        for ct,cr in zip(p['ciphertext'],p['crib']):
            deck=list(range(29))
            for y,x in zip(ct,cr):
                if x is None:break
                card=deck[p['readers'][x]];assert card not in forced or forced[card]==y;forced[card]=y
                if fixed[x]<0:break
                deck=[deck[(r+1)%29]for r in cat[fixed[x]]]
        upper=math.prod(choices)*math.factorial(29-g);binding_upper=min(upper,math.factorial(29-len(forced))//math.factorial(29-g))
        replay=None;bp=G/f'outputs/{la}_k8_prefix_witness.json.prefix_boxes.json'
        if bp.exists():
            b=read(bp);domains={int(k):v for k,v in b['domains'].items()};boxes=b['boxes'];sets={k:set(v)for k,v in domains.items()}
            assert all(any(sets[u].isdisjoint(sets[v])for u,v in zip(box,other))for i,box in enumerate(boxes)for other in boxes[:i]);count=sum(math.prod(len(domains[d])for d in box)for box in boxes)*math.factorial(sum(c<0 for c in b['names']));assert str(count)==w['prefix_full_keys']
            rng=random.Random(1345000+(la=='fi'));checks=0
            for box in boxes:
                for trial in range(16):
                    ids=[domains[d][0]if trial==0 else rng.choice(domains[d])for d in box];q=b['names'][:];free=iter(sorted(set(range(29))-set(q)))
                    for c in range(29):
                        if q[c]<0:q[c]=next(free)
                    key=dict(q=q,T=[cat[i]for i in ids]);assert legal(key,29)
                    for ciphertext,cr in zip(p['ciphertext'],p['crib']):
                        deck=q[:]
                        for y,x in zip(ciphertext,cr):
                            if x is None:break
                            assert deck[p['readers'][x]]==y;deck=[deck[(r+1)%29]for r in key['T'][x]];checks+=1
            replay=dict(disjoint_boxes=len(boxes),domain_entries=sum(map(len,domains.values())),independent_count=str(count),sampled_prefix_characters=checks,seed=1345000+(la=='fi'))
        rows.append(dict(language=la,full_key_lower=w['prefix_full_keys'],full_key_upper=str(upper),partial_binding_lower='1',partial_binding_upper=str(binding_upper),observed_prefix_glyphs=g,forced_names_before_missing_move=len(forced),truth_among_full_prefix_solutions=True,lower_proof='Full-prefix truth-binding spine: disjoint Cartesian row domains; exact product sum, including unread-name completions.',upper_proof='Every initial reader-legal row tuple forces one binding of observed glyphs, with (29-observed)! unread-name completions.',upper_move_domain_sizes=choices,witness_replay=replay))
    dump('PREFIX_BOUNDS',dict(status='CERTIFIED_BOUNDS',rows=rows));s=read(R/'STAGE0.json');s['prefix_bounds']=rows;dump('STAGE0',s);clock('stage0_count_bounds_checkpoint')
def prepare():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before')
    dump('PLAN',dict(version='BINDSETSv1',width_suffix=64,width_prefix='unlimited',memory_limit_mib=768,solver=pin(ROOT/'scripts/bs1345_search.cpp'),score='Unchanged1322:64/legal emission+20/supplied match+conditional1-4gram LM. All supplied cells processed without pruning; same per-body order and additive score, then unknown suffix beam64.',jobs=[dict(language=la,k=k,cap=300 if k==8 else 1200,control=c)for k in (8,14,26)for la in ('en','fi')for c in (False,True)],go='k8 certifies in both languages within300s; an informative shuffled control reaches its changed suffix and does not certify.',seeds=[1343100,1343101],interpretation='Partial name bijection paired with disjoint correlated Cartesian row boxes. Binding count counts distinct partial bijections; full key count includes row choices and completions of unread card names. Prefix count bounds never use capped partial frontiers as solutions.'))
    clock('stage1_prepare_checkpoint')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='setup':setup()
    elif cmd=='tiny':tiny()
    elif cmd=='stage0':stage0()
    elif cmd=='prepare':prepare()
    elif cmd=='bounds':bounds()
    elif cmd=='cell':solve(sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),control='control'in sys.argv[5:],witness='witness'in sys.argv[5:])
