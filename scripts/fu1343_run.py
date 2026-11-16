"""FIRSTUSE1343 synthetic card-puzzle correctness and first-use ladder controller.

All experimental writes are beneath generated/fu1343 or its compact receipt path.
The inherited development plants/LM and source files are read only.
"""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[_k] = '1'
import ast, array, datetime as dt, hashlib, itertools, json, random, shutil, statistics, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/fu1343'; R=ROOT/'results/firstuse_1343_20261116'
OLD=ROOT/'generated/mf1322'; PY='/Users/vycdev/eyeloop/venv/bin/python'
START=dt.datetime.fromisoformat('2026-11-16T22:50:17+00:00'); LIMIT=12600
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
def rawrows(n):
    out=[list(range(n))]
    for x,y,z in itertools.combinations(range(n),3):
        for ss,vv in [((x,y,z),(y,z,x)),((x,y,z),(z,x,y))]+[(ss,vv)for t in range(z+1,n)for ss,vv in [((x,y,z,t),(y,x,t,z)),((x,y,z,t),(z,t,x,y)),((x,y,z,t),(t,z,y,x))]]:
            r=list(range(n))
            for s,v in zip(ss,vv):r[s]=v
            out.append(r)
    return out
def fixedfile(path,key,missing,cat):
    ids={tuple(r):i for i,r in enumerate(cat)};rows=[-1 if x in missing else ids[tuple(r)] for x,r in enumerate(key['T'])]
    Path(path).write_text(' '.join(map(str,rows))+'\n');return rows
def truthfile(path,key,text):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])+sum(text,[])))+'\n')
def packet(la):return read(OLD/f'inputs/{la}_25.json')
def answer(la):return read(OLD/f'answers/p29_{la}.json')
def metrics(p,o,a):
    correct=sum(x==y for r,s in zip(a['plaintext'],o['plaintext'])for x,y in zip(r,s));cert=certificate(p,o['key'],o['plaintext'])
    return dict(correct=correct,certificate=cert,pass_rule=cert and correct>=1007,exact_moves=sum(x==y for x,y in zip(a['key']['T'],o['key']['T'])),exact_names=sum(x==y for x,y in zip(a['key']['q'],o['key']['q'])))
def setup():
    clock('stage0_before',True)
    pins=[pin(ROOT/p)for p in ('scripts/mf1322_beam.cpp','scripts/tq1283_common.py','scripts/mf1322_run.py')]
    for la in ('en','fi'):
        for p in (OLD/f'inputs/{la}_25.json',OLD/f'answers/p29_{la}.json',OLD/f'lm_{la}.bin'):pins.append(pin(p))
        beam_input(packet(la),G/f'inputs/{la}.in');truthfile(G/f'inputs/{la}.truth',answer(la)['key'],answer(la)['plaintext'])
    dump('PINS',dict(inputs=pins))
    child(['clang++','-O3','-std=c++17',ROOT/'scripts/fu1343_search.cpp','-o',G/'firstuse'],'compile_firstuse',120)
    child(['clang++','-O3','-std=c++17',ROOT/'scripts/mf1322_beam.cpp','-o',G/'reference1322'],'compile_reference',120)
def tiny():
    rows=[]
    for n,a,missing in [(5,3,[1,2]),(6,3,[1]),(7,4,[1])]:
        cat=rawrows(n);rs=readers(n,a);rng=random.Random(1343000+n)
        key=dict(q=rng.sample(range(n),n),T=[list(range(n))]+[rng.choice([r for r in cat if all((r[s]+1)%n!=rs[x] for s in rs)])for x in range(1,a)])
        # Both languages use the same A27 labels; the reduced oracle is structural.
        text=[[1,2,0,1],[2,1,0,2]] if a==3 else [[1,2,3,0],[2,3,1,0]]
        for prefix in (0,1,2):
            cr=[[x if t<prefix else None for t,x in enumerate(row)]for row in text]
            p=dict(n=n,a=a,readers=rs,ciphertext=encrypt(text,key,n,a),crib=cr)
            tag=f'tiny_{n}_{prefix}';beam_input(p,G/f'inputs/{tag}.in');fixedfile(G/f'inputs/{tag}.fixed',key,missing,cat)
            child([G/'firstuse','oracle',G/f'inputs/{tag}.in',G/f'inputs/{tag}.fixed',G/f'outputs/{tag}.json','unused'],tag,180)
            rows.append(dict(tag=tag,missing=missing,prefix=prefix,**read(G/f'outputs/{tag}.json')))
    assert any(r['tree_keys']>1 for r in rows);dump('TINY',dict(status='PASS',rows=rows));clock('stage0_tiny_checkpoint')
def fullchecks():
    cat=rawrows(29);assert len(cat)==78562;rows=[]
    for la in ('en','fi'):
        p=packet(la);a=answer(la);key=a['key'];assert legal(key,29)and encrypt(a['plaintext'],key,29)==p['ciphertext']and decrypt(p['ciphertext'],key,29)==a['plaintext']
        fixedfile(G/f'inputs/{la}_allmissing.fixed',key,list(range(1,27)),cat)
        child([G/'firstuse','trace',G/f'inputs/{la}.in',G/f'inputs/{la}_allmissing.fixed',G/f'outputs/{la}_trace.json',OLD/f'lm_{la}.bin',G/f'inputs/{la}.truth'],la+'_truthtrace',60)
        fixedfile(G/f'inputs/{la}_allfixed.fixed',key,[],cat)
        child([G/'firstuse','search',G/f'inputs/{la}.in',G/f'inputs/{la}_allfixed.fixed',G/f'outputs/{la}_ceiling.json',OLD/f'lm_{la}.bin',60,128],la+'_ceiling',70)
        o=read(G/f'outputs/{la}_ceiling.json');mt=metrics(p,o,a);assert mt['correct']==1027 and mt['certificate']
        warm=G/f'inputs/{la}.warm';warm.write_text(' '.join(map(str,list(range(29))+sum(key['T'],[])))+'\n')
        child([G/'reference1322',G/f'inputs/{la}.in',OLD/f'lm_{la}.bin',G/f'outputs/{la}_reference.out',0,128,1343001,warm,8],la+'_reference',60)
        ref=beam_parse(G/f'outputs/{la}_reference.out');assert ref['plaintext']==o['plaintext']and ref['key']==o['key']and abs(ref['lm']-o['lm'])<1e-8
        table=array.array('d');table.frombytes((OLD/f'lm_{la}.bin').read_bytes());assert abs(lm_score(o['plaintext'],table)-o['lm'])<1e-8
        rows.append(dict(language=la,roundtrip_characters=1027,truthtrace=read(G/f'outputs/{la}_trace.json'),ceiling=mt,reference_exact=True))
    dump('STAGE0',dict(status='PASS',raw_rows=78562,tiny=read(R/'TINY.json'),full=rows));clock('stage0_checkpoint')
def prepare():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before',True);cat=rawrows(29);jobs=[]
    for li,la in enumerate(('en','fi')):
        p=packet(la);a=answer(la);rng=random.Random(1343100+li);order=rng.sample(range(1,27),26)
        absent=sorted(set(range(1,27))-{x for row in p['crib']for x in row if x is not None})
        null=json.loads(json.dumps(p));nrng=random.Random(1343900+li)
        for row,cr in zip(null['ciphertext'],p['crib']):
            start=sum(x is not None for x in cr);tail=row[start:]
            for attempt in range(10000):
                nrng.shuffle(tail)
                if all(x!=y for x,y in zip(row[:start]+tail,(row[:start]+tail)[1:])):break
            else:raise RuntimeError('NO_REPEAT_SHUFFLE_FAILED')
            row[start:]=tail
        write(G/f'inputs/{la}_null.json',null);(G/f'inputs/{la}.nullct').write_text(' '.join(map(str,sum(null['ciphertext'],[])))+'\n')
        for label,missing,cap in [('1',order[:1],300),('3',order[:3],300),('8',order[:8],300),('absent',absent,1200),('26',list(range(1,27)),1200)]:
            tag=f'{la}_k{label}';fixedfile(G/f'inputs/{tag}.fixed',a['key'],missing,cat)
            jobs.append(dict(tag=tag,language=la,k=len(missing),label=label,missing=missing,cap=cap,seed=1343100+li))
    dump('PLAN',dict(utc=utc(),version='v2_per_message_lookahead',jobs=jobs,width=64,raw_rows=78562,solver=pin(ROOT/'scripts/fu1343_search.cpp'),score='Unchanged1322:64 per emission+20 per supplied match+conditional1-4gram LM; dead rows have -infinity rank score; names bind injectively. Each reset body advances until its next unknown move; choose the earliest blocked first use by message clock/body. Rank at oracle true-spine first use with earlier missing rows supplied in trace only. Beam receives only supplied rows, never missing truth.',ties='Report inclusive low/high ranks and midpoint; no arbitrary tie order counted as evidence.',control='Per-message suffix-only multiset shuffle conditioned on no adjacent repeat including prefix boundary; exact prefix retained. Score from same real true-spine state using control future glyphs. It is a diagnostic, not a claim of exchangeability when lookahead stays inside the prefix.',go='k8 recovered in both languages within300s, true-row median midpoint rank<=785.62 on real suffixes and control not; null ranks must not show concentrated real-suffix evidence.',budgets='300s at1/3/8;1200s absent/all;2 workers maximum;12600s task cap'))
    clock('stage1_prepare_checkpoint')
def run_cell(tag):
    plan=read(R/'PLAN.json');job=next(j for j in plan['jobs']if j['tag']==tag);la=job['language'];p=packet(la);a=answer(la)
    out=G/f'outputs/{tag}_search.json'
    child([G/'firstuse','search',G/f'inputs/{la}.in',G/f'inputs/{tag}.fixed',out,OLD/f'lm_{la}.bin',job['cap'],plan['width']],tag+'_search',job['cap']+20)
    event('SEALS',dict(tag=tag,outputs=[pin(out)]));o=read(out)
    ranks=[]
    for control in (False,True):
        rfile=G/f'outputs/{tag}_rank_{"control"if control else"real"}.json'
        args=[G/'firstuse','rank',G/f'inputs/{la}.in',G/f'inputs/{tag}.fixed',rfile,OLD/f'lm_{la}.bin',G/f'inputs/{la}.truth',plan['width']]
        if control:args.append(G/f'inputs/{la}.nullct')
        child(args,tag+('_rank_control'if control else'_rank_real'),300)
        rank=read(rfile)
        # Unused letters have no first-use event. Every reader-legal row is tied,
        # and the planted row is unknowable even with all plaintext supplied.
        used={x for row in a['plaintext']for x in row};cat=rawrows(p['n'])
        for x in job['missing']:
            if x in used:continue
            count=sum(all((r[s]+1)%p['n']!=p['readers'][x]for s in p['readers'])for r in cat)
            rank['rows'].append(dict(letter=x,unused=True,rank_low=1,rank_high=count,rank_mid=(count+1)/2,tie_count=count,legal_rows=count,clock_event=None,lookahead_end=None,true_live=None,live_rows=None))
        ranks.append(dict(control=control,**rank))
    result=dict(**job,status=o['status'],seconds=o['seconds'],depth=o['depth'],trials=o['trials'],generations=o['generations'],**metrics(p,o,a),ranks=ranks,median_real=statistics.median(r['rank_mid']for r in ranks[0]['rows']),median_control=statistics.median(r['rank_mid']for r in ranks[1]['rows']))
    dump('CELL_'+tag,result);clock('stage1_'+tag+'_checkpoint');print(json.dumps({k:v for k,v in result.items()if k!='ranks'}),flush=True)
def finish_stage1():
    plan=read(R/'PLAN.json');rows=[read(R/('CELL_'+j['tag']+'.json'))for j in plan['jobs']]
    k8=[r for r in rows if r['label']=='8'];go=all(r['pass_rule']and r['seconds']<=300 and r['median_real']<=785.62 and r['median_control']>785.62 for r in k8)
    dump('STAGE1',dict(status='GO'if go else'STOP',rows=rows,go=go,certificates=sum(r['pass_rule']for r in rows),fresh_gate_credit=0))
    if not go:
        dump('STAGE2',dict(status='SKIPPED_RULE',reason='Stage1 GO rule failed.',calls=0,certificates=0));dump('STAGE3',dict(status='SKIPPED_RULE',reason='Stage1 GO rule failed.',calls=0,certificates=0))
    clock('stage1_checkpoint')
if __name__=='__main__':
    cmd=sys.argv[1]
    if cmd=='stage0':setup();tiny();fullchecks()
    elif cmd=='prepare':prepare()
    elif cmd=='cell':run_cell(sys.argv[2])
    elif cmd=='stage1_finish':finish_stage1()
    else:raise SystemExit('unknown command')
