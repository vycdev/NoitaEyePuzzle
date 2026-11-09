"""Bounded synthetic pilots, oracle controls and panels; no Eye import."""
from tk1234_model import *
from concurrent.futures import ThreadPoolExecutor
def call(tag,p,cap):
    clock('launch:'+tag,True);p=dict(p,cap=max(.05,cap-.25));ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';assert not op.exists();write(ip,p);tick=time.monotonic();native=p.get('engine') in ('native','anneal','localanneal');source={'cpsat':'scripts/tk1234_cpsat.py','cpchart':'scripts/tk1234_cpchart.py'}.get(p.get('engine'),'scripts/tk1234_solver.py');native_source={'anneal':'scripts/tk1234_anneal.cpp','localanneal':'scripts/tk1234_localanneal.cpp'}.get(p.get('engine'),'scripts/tk1234_native.cpp');solver_pin=pin(ROOT/(p.get('engine_source',native_source) if native else source))
    watchdog=False
    with (G/f'outputs/{tag}.log').open('w') as log:
        binary=ROOT/p['engine_binary'] if p.get('engine_binary') else G/({'anneal':'anneal','localanneal':'localanneal'}.get(p.get('engine'),'native'))
        command=[str(binary),str(ip),str(op)] if native else [PY,'-B',str(ROOT/source),str(ip),str(op)]
        proc=subprocess.Popen(command,stdout=log,stderr=subprocess.STDOUT,env=os.environ.copy())
        event('CHILDREN1234',dict(action='launch',tag=tag,pid=proc.pid));last=tick
        try:
            while proc.poll() is None:
                time.sleep(.25);now=time.monotonic()
                if now-last>=30:clock('running:'+tag);last=now
                if now-tick>cap+2 or dt.datetime.now(dt.timezone.utc)>DEADLINE-dt.timedelta(minutes=15):watchdog=True;proc.terminate();break
            try:code=proc.wait(timeout=3)
            except subprocess.TimeoutExpired:proc.kill();code=proc.wait()
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        event('CHILDREN1234',dict(action='reaped',tag=tag,pid=proc.pid,code=code,seconds=time.monotonic()-tick))
    if not op.exists():
        prog=read(str(op)+'.progress.json') if Path(str(op)+'.progress.json').exists() else {}
        write(op,dict(status='CAPPED' if watchdog else 'ERROR',reason='OWN_CHILD_TIME_LIMIT' if watchdog else 'MISSING_OUTPUT_EXIT_'+str(code),keys=[],seconds=time.monotonic()-tick,progress=prog))
    out=read(op);write(G/f'outputs/{tag}.seal.json',dict(utc=utc(),input=pin(ip),output=pin(op),before_answer_reveal=True))
    for k in out['keys']:
        verify(p,k)
        for name,value in p.get('fixed_key',{}).items():assert k[name]==value
        if 'fixed_T' in p:assert k['T']==p['fixed_T']
        if 'fixed_q' in p:assert k['q']==p['fixed_q']
    row=dict(tag=tag,status=out['status'],seconds=out['seconds'],wall_seconds=time.monotonic()-tick,cap_seconds=cap,keys=len(out['keys']),input=pin(ip),output=pin(op),progress=out.get('progress'),code=code,solver_code_at_launch=solver_pin)
    if native:row['binary_at_launch']=pin(binary)
    log=R/'PLANTS1234.jsonl'
    if log.exists():
        digest=sha(json.dumps(p['ciphertext'],separators=(',',':')).encode())
        row['public_source_recipe']=next((x for x in (json.loads(s) for s in reversed(log.read_text().splitlines())) if x['ciphertext_sha256']==digest),None)
    dump('CALL_'+tag,row);print(tag,out['status'],round(row['seconds'],3),'keys',len(out['keys']),flush=True);return out,row
def wave(tasks):
    with ThreadPoolExecutor(max_workers=2) as ex:return list(ex.map(lambda x:call(*x),tasks))
def oracle():
    clock('stage1_30_case_oracle',True);from tk1234_solver import Lazy
    rows=[]
    for i in range(30):
        rng=random.Random(1234000000000+i);n=5;a=2;k=uniform_key(1234000000000+10000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=physical(pt,k['T'],k['q'],n,a)
        p=dict(n=n,a=a,ciphertext=ct,crib=[r[:] for r in pt],enumerate_all=True)
        if i%5==0:p['fixed_T']=k['T']
        elif i%5==1:p['fixed_q']=k['q']
        elif i%5==2:p['crib'][1][-1]=None
        elif i%5==3:p['ciphertext']=[r[:] for r in ct];p['ciphertext'][0][1]=p['ciphertext'][0][0]
        else:p['copies']=[[0,0,1,0,1]]
        pool=[]
        for per in itertools.permutations(range(n)):
            T=[list(range(n)),list(per)]
            if not legal(T,n,a,2) or ('fixed_T' in p and T!=p['fixed_T']):continue
            for q in itertools.permutations(range(n)):
                if 'fixed_q' in p and list(q)!=p['fixed_q']:continue
                text=decode(p['ciphertext'],pulls(T,n),q,n,a)
                if text is None:continue
                if any(x is not None and text[b][t]!=x for b,row in enumerate(p['crib']) for t,x in enumerate(row)):continue
                if any(text[b][t:t+l]!=text[c][u:u+l] for b,t,c,u,l in p.get('copies',[])):continue
                pool.append((tuple(map(tuple,T)),tuple(q),tuple(map(tuple,text))))
        ip=G/f'inputs/oracle{i}.json';write(ip,p|dict(cap=30));out=Lazy(p|dict(cap=30),G/f'outputs/oracle{i}.json').run()
        actual={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']}
        assert out['complete'] and actual==set(pool),(i,out['status'],len(actual),len(pool))
        rows.append(dict(i=i,status=out['status'],seconds=out['seconds'],literal_keys=len(pool),agreement=True))
    dump('ORACLE1234',dict(utc=utc(),status='PASS',cases=30,rows=rows,method='Independent exhaustive legal permutation/naming enumeration; supplied actions, supplied naming, partial text, adjacent-double faults and copy conflicts.'))
def pilots():
    clock('stage1_pilots',True);rows=[]
    for j,rung in enumerate(('1a','1b','1c')):
        p,a=plant('EN',1234001000000+j);p['crib']=a['plaintext']
        if rung=='1a':p['fixed_T']=a['T']
        elif rung=='1b':p['fixed_q']=a['q']
        write(G/f'answers/pilot_{rung}.json',a)
        out,row=call('pilot_'+rung,p,120);row['rung']=rung;rows.append(row)
        if out['status']!='SAT':
            dump('PILOT_PROGRESS1234',dict(rows=rows,lowest_wall=rung,known_plaintext_supplied=True));break
    dump('PILOT1234',dict(utc=utc(),rows=rows,all_whole_plaintext=True,seconds_cap=120,passed=all(r['status']=='SAT' for r in rows) and len(rows)==3))
def panel(rung,cap=120,version='main',hidden=False,seed_offset=0,**options):
    clock('stage1_panel_'+rung,True);rows=[];outputs=[]
    for offset in (0,2):
        tasks=[]
        for i in range(offset,offset+2):
            p,a=plant(('EN','EN','FI','FI')[i],1234002000000+seed_offset+100*('abc'.index(rung[-1])+1)+i);p.update(options)
            if not hidden:p['crib']=a['plaintext']
            if version.startswith('native'):p['engine']='native'
            elif version.startswith('cpchart'):p['engine']='cpchart'
            elif version.startswith('cpsat'):p['engine']='cpsat'
            if p.pop('transport',False):p=transport(p)
            if rung=='1a':p['fixed_T']=a['T']
            elif rung=='1b':p['fixed_q']=a['q']
            tag=f'{version}_{rung}_{i}';write(G/f'answers/{tag}.json',a);tasks.append((tag,p,cap))
        outputs+=wave(tasks)
    # Evaluation only after every output for the panel is sealed.
    for i,(o,r) in enumerate(outputs):
        a=read(G/f'answers/{r["tag"]}.json');correct=sum(x==y for row,truth in zip(o['keys'][0]['plaintext'],a['plaintext']) for x,y in zip(row,truth)) if o['keys'] else None
        rows.append(r|dict(language=('EN','EN','FI','FI')[i],correct=correct,success=correct==1027))
    dump(f'PANEL_{version}_{rung}',dict(utc=utc(),rows=rows,passed=sum(r['success'] for r in rows)>=3,solved=sum(r['success'] for r in rows),cap=cap,all_whole_plaintext=not hidden,source_seed_offset=seed_offset));return rows
def fault():
    clock('stage1_faults',True);tasks=[]
    for i,lang in enumerate(('EN','FI')):
        p,a=plant(lang,1234002009000+i);p['crib']=a['plaintext'];p['ciphertext'][0][1]=p['ciphertext'][0][0];tasks.append((f'fault{i}',p,30))
    outputs=wave(tasks);assert all(o['status']=='UNSAT' for o,r in outputs)
    dump('FAULTS1234',dict(utc=utc(),status='PASS',rows=[r for o,r in outputs]))
def probe(rung,version,cap=120,hidden=False,**options):
    p,a=plant('EN',1234001000000+100*version+'abc'.index(rung[-1]));p.update(options)
    if p.pop('transport',False):p=transport(p)
    if not hidden:p['crib']=a['plaintext']
    if rung=='1a':p['fixed_T']=a['T']
    elif rung=='1b':p['fixed_q']=a['q']
    if options.get('q_prior'):
        counts=[[0]*83 for _ in range(83)]
        for ctrow,ptrow in zip(p['ciphertext'],p.get('crib',[])):
            for t,(y,x) in enumerate(zip(ctrow,ptrow)):
                if x is not None:counts[y][(3*x+t)%83]+=1
        p['q_order']=[sorted(range(83),key=lambda s:(-row[s],s)) for row in counts]
    tag=f'probe_v{version}_{rung}'+('_hidden' if hidden else '')
    write(G/f'answers/{tag}.json',a);return call(tag,p,cap)
if __name__=='__main__':
    if sys.argv[1]=='panel':panel(sys.argv[2],float(sys.argv[3]) if len(sys.argv)>3 else 120,sys.argv[4] if len(sys.argv)>4 else 'main')
    elif sys.argv[1]=='probe':probe(sys.argv[2],int(sys.argv[3]),float(sys.argv[4]) if len(sys.argv)>4 else 120,hidden='hidden' in sys.argv)
    else:globals()[sys.argv[1]]()
