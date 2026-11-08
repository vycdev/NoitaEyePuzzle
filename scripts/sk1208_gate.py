"""Conditional frozen puzzle gate and tested, unsubmitted continuation draft.

Importing this module never reads the Eye packet. Actual input is reachable
only after the fresh owner gate passes and FREEZE1208 is verified on origin.
"""
from sk1208_run import *
import sk1208_run as run

def load_selector():
    run.load_selector()
    globals().update({n:getattr(run,n)for n in ('grade','select')})

def decide(grades,nulls):
    return len(grades)==4 and len(nulls)==4 and sum(bool(x.get('success'))for x in grades)>=3 and not any(x['readable']for x in nulls)

def freeze(host):
    clock('stage3_freeze_before',host=host)
    assert read(R/f'PILOT_{host}1208.json')['POWERED']
    sources=read(OLD/'GATE_SOURCES1205.json');assert sources['status']=='PASS'
    for b in sources['books']:
        for k in ('raw','body'):assert pin(ROOT/b[k]['path'])==b[k]
    idx=('M1-6','CARRY','A30').index(host)
    meta=read(ROOT/'results/m16eye_1202_20261108/PINS1202.json')
    files=[ROOT/p for p in ('scripts/sk1208_run.py','scripts/sk1208_gate.py','scripts/sk1205_model.py','scripts/sk1205_selector.py','scripts/sk1205_stage1.py','scripts/rg1199_sources.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py')]
    pins=[pin(p)for p in files]+read(R/'CHECKPOINT1208.json')['verified_files']
    pins += [pin(ROOT/f'generated/sk1205/selector_{lang}.npy')for lang in ('EN','FI')]
    pins += [pin(OLD/v)for v in ('SELECTOR1205.json','READABILITY1205.json','GATE_SOURCES1205.json','RESERVATIONS1205.json')]
    f=dict(name='DECODER_FREEZE1208',host=host,model=config(host),level='S2',pins=pins,power=pin(R/f'PILOT_{host}1208.json'),
        sources=pin(OLD/'GATE_SOURCES1205.json'),
        gate=dict(languages=['EN','EN','FI','FI'],books=[b['book']for lang in ('EN','FI')for b in sources['books']if b['language']==lang],plant_seeds=[1208400000+100*idx+i for i in range(4)],null_seeds=[1208450000+100*idx+i for i in range(4)],cap_seconds=1800,rule='>=3/4 selected plants>=1007/1027; both planted and selected legal keys must exactly reencrypt every body, certifying all residual differences in ciphertext equivalence class. Unique plaintext implies exact recovery. Four matched structural nulls must give no readable text by frozen A27v3. All8outputs sealed before any answer. Caps fail plants and remain UNKNOWN.',separation='Procedural separate inputs/answers, one executor; not OS isolation.'),
        Eye=dict(packet_source=meta['packet_source_metadata'],expected_sha256=meta['packet_sha256'],cap_seconds=3600,parent_nulls=4,null_seeds=[1208500000+100*idx+i for i in range(4)],one_frozen_call=True,admission='Fresh owner gatePASS and pushedFREEZE1208 before any Eye byte or hash; any legal key is independently replayed and ALERTed immediately.'),
        Eye_bytes_read=False,gate_plants_generated=False,source_law='Frozen1205/1183 segmented prose with imposed opening,mask andcopiedcores',null_law=read(OLD/'SKELETON1205.json')['null'])
    write(R/'DECODER_FREEZE1208.json',f);write(R/'GATE_FREEZE1208.json',f|dict(name='GATE_FREEZE1208'))
    checkpoint('freeze powered S2 decoder and fresh owner gate before plants')
    return f

def verify_freeze():
    f=read(R/'DECODER_FREEZE1208.json')
    for p in f['pins']:assert pin(ROOT/p['path'])==p,('FREEZE_DRIFT',p['path'])
    assert read(ROOT/f['power']['path'])['POWERED']
    return f

def request(f,reason):
    req=dict(name='REQUEST_DRAFT_1208',status='DRAFT_NOT_SUBMITTED',host=f['host'],reason=reason,decoder=pin(R/'DECODER_FREEZE1208.json'),gate=pin(R/'GATE_FREEZE1208.json'),gate_calls=8,gate_cap_seconds=1800,Eye_calls=1,Eye_parent_nulls=4,Eye_cap_seconds=3600,serial_search_seconds=32400,two_worker_search_seconds=18000,closeout_reserve_seconds=1200,requested_budget_seconds=36000,command=f'{PY} scripts/sk1208_gate.py execute --owner-direction SKELR1208_CONTINUE',no_job_submitted=True,gate_plants_generated=(R/'GATE_INPUT1208.json').exists(),Eye_bytes_read=(R/'EYE_ACCESS1208.json').exists())
    write(R/'REQUEST_DRAFT_1208.json',req)
    if not(R/'GATE1208.json').exists()or read(R/'GATE1208.json').get('status')!='PASS':
        write(R/'GATE1208.json',dict(status='NOT_RUN_TIME_LIMIT',POWERED=True,reason=reason,Eye='NOT_RUN',Eye_bytes_read_or_hashed=False,owner_gate_credit=False))
    tests=request_test()
    write(R/'REQUEST_TEST1208.json',tests)
    (ROOT/'notes/REQUEST_DRAFT_1208.md').write_text('# REQUEST_DRAFT_1208 — not submitted\n\n'+reason+'\n\nThe powered host '+f['host']+' and frozen S2 decoder need eight1800second gate calls, followed only on PASS and a pushed freeze by one3600second Eye call and four parent nulls. Worst search time is32400seconds serial or18000seconds with two workers, plus1200seconds closeout. A later explicit owner/orchestrator task is required; no queue submission was made.\n\nTest: `'+PY+' scripts/sk1208_gate.py test`\n\nFuture command: `'+req['command']+'`\n')
    checkpoint('tested REQUEST_DRAFT1208; never submitted')

def request_test():
    f=verify_freeze();req=read(R/'REQUEST_DRAFT_1208.json')
    assert 8*1800+5*3600==req['serial_search_seconds']
    assert 4*1800+3600+2*3600==req['two_worker_search_seconds']
    assert req['requested_budget_seconds']>32400+1200
    yes=[dict(success=True)]*4;no=[dict(success=False)];nulls=[dict(readable=False)]*4
    assert decide(yes,nulls) and decide(yes[:3]+no,nulls)
    assert not decide(yes[:2]+no*2,nulls)
    assert not decide(yes,nulls[:3]+[dict(readable=True)])
    assert not decide(yes,nulls[:3])
    assert not (R/'EYE_ACCESS1208.json').exists()
    return dict(status='PASS',freeze_pins=True,gate_decision_cases=5,cap_arithmetic=True,Eye_read=False,no_job_submitted=True,powered_host=f['host'])

def generate(f):
    clock('stage3_generate_before');assert not(R/'GATE_INPUT1208.json').exists()
    source=(ROOT/'scripts/rg1199_sources.py').read_text().replace("R/'SOURCES1199.json'","OLD/'GATE_SOURCES1205.json'").replace("x.get('role')!='plant'","x.get('role')!='gate'")
    ns=globals().copy();nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in{'Corpus','source_packet'}]
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen1208_gate_source','exec'),ns)
    sk=read(OLD/'SKELETON1205.json')['levels']['S2'];packets=[]
    for i,(lang,book,seed,nseed)in enumerate(zip(f['gate']['languages'],f['gate']['books'],f['gate']['plant_seeds'],f['gate']['null_seeds'])):
        pt,pr=ns['source_packet'](lang,seed,mode='A30'if f['host']=='A30'else'A27',book=book)
        k,s=draw(f['model'],seed^0x12080000);ct=encode(f['model'],k,s,pt);assert ties_hold(pt,sk)
        nu,cert=structural_null(ct,nseed)
        ip=G/f'inputs/gate_packet_{i}.json';ap=G/f'answers/gate_{i}.json';npth=G/f'inputs/gate_null_packet_{i}.json'
        write(ip,dict(ct=ct));write(npth,dict(ct=nu,certificate=cert));write(ap,dict(plaintext=pt,key=k,sigma=s,provenance=pr))
        packets.append(dict(plant=pin(ip),answer=pin(ap),null=pin(npth),language=lang,book=book))
    write(R/'GATE_INPUT1208.json',dict(packets=packets,freeze=pin(R/'GATE_FREEZE1208.json'),before_decode=True));checkpoint('seal4 fresh gate plants and4 matched nulls before decode')

def null_grade(o,c,ct,sk):
    check(o,c,ct,sk)
    n=dict(status=o['status'],readable=False)
    if o['status']=='SAT':
        q,sel=select(o,c,ct,sk);ft=readability(q['plaintext'],c['alphabet']);n.update(readable=bool(ft['accepted_v3']),features=ft,selector=sel)
    return n

def gate(f):
    clock('stage3_gate_before');pp=read(R/'GATE_INPUT1208.json')['packets'];sk=read(OLD/'SKELETON1205.json')['levels']['S2'];oo=[];jobs=[]
    for i,p in enumerate(pp):
        for n in (False,True):jobs.append((dict(config=f['model'],ct=read(ROOT/p['null'if n else'plant']['path'])['ct'],ties=sk),1800,f'gate_{i}'+('_null'if n else'')))
    workers=read(R/'MATCHED1208.json').get('next_workers',2)
    for pos in range(0,8,workers):
        oo.extend(wave(jobs[pos:pos+workers],workers=workers));write(R/f'GATE_PARTIAL_SEAL_{pos}1208.json',dict(outputs=[compact(o)for o in oo],answers_unopened=True));checkpoint('seal gate output wave before any answer')
    write(R/'GATE_OUTPUT_SEAL1208.json',dict(outputs=[compact(o)for o in oo],all8_sealed_before_answers=True));checkpoint('all8 gate outputs sealed before reveal')
    load_selector();grades=[];nulls=[]
    for i,p in enumerate(pp):
        assert oo[2*i]['status']!='UNSAT','FAILED_CONTROL known legal plant UNSAT'
        grades.append(grade(oo[2*i],read(ROOT/p['answer']['path']),f['model'],read(ROOT/p['plant']['path'])['ct'],sk,f'gate_{i}'))
        nulls.append(null_grade(oo[2*i+1],f['model'],read(ROOT/p['null']['path'])['ct'],sk))
    passed=decide(grades,nulls);write(R/'GATE1208.json',dict(status='PASS'if passed else'FAIL',grades=grades,nulls=nulls,successes=sum(g['success']for g in grades),all8_sealed=True));checkpoint('fresh owner gate '+('PASS'if passed else'FAIL'))
    return passed

def eye(f):
    clock('stage3_eye_admission_before')
    assert read(R/'GATE1208.json')['status']=='PASS'
    assert not(R/'EYE_ACCESS1208.json').exists()
    if remaining()<3600+1200:
        request(f,'Gate passed but a full3600second Eye call plus closeout does not fit. No Eye access.')
        return
    write(R/'FREEZE1208.json',f|dict(gate=pin(R/'GATE1208.json'),Eye_bytes_read=False))
    checkpoint('PASS push FREEZE1208 before any Eye byte')
    remote=subprocess.check_output(['git','show','origin/main:results/skelr3_1208_20261108/FREEZE1208.json'])
    assert remote==(R/'FREEZE1208.json').read_bytes()
    p=Path(f['Eye']['packet_source']);raw=p.read_bytes();assert hashlib.sha256(raw).hexdigest()==f['Eye']['expected_sha256']
    x=json.loads(raw);ct=x.get('ct',x.get('ciphertext'));assert list(map(len,ct))==L
    write(G/'inputs/Eye_cached.json',dict(ct=ct));write(R/'EYE_ACCESS1208.json',dict(utc=utc(),freeze_pushed=True,packet=pin(G/'inputs/Eye_cached.json'),one_call=True))
    sk=read(OLD/'SKELETON1205.json')['levels']['S2'];c=f['model']
    o=wave([(dict(config=c,ct=ct,ties=sk),3600,'Eye')],workers=1)[0];check(o,c,ct,sk)
    if o['status']=='SAT':
        # Independent scalar physical encoder checks all1027 glyphs immediately.
        load_selector();q,sel=select(o,c,ct,sk);ft=readability(q['plaintext'],c['alphabet']);write(G/'outputs/ALERT_Eye1208.json',q)
        write(R/'ALERT1208.json',dict(status='LEGAL_EYE_KEY',Tier=2,all1027_reencrypted=True,readable=bool(ft['accepted_v3']),selector=sel,features=ft,output=pin(G/'outputs/ALERT_Eye1208.json')))
        (ROOT/'notes/SKELR3_20261108.md').write_text('# SKELR3 — immediate ALERT checkpoint\n\nA legal Eye key was returned and independently re-encrypted all1,027 cells. Readable='+str(bool(ft['accepted_v3']))+'. The complete receipt is [ALERT1208](../results/skelr3_1208_20261108/ALERT1208.json). Search stops here for Tier2 handling.\n')
        checkpoint('ALERT legal Eye key independently replayed immediately');return
    jobs=[];cts=[]
    for i,seed in enumerate(f['Eye']['null_seeds']):
        nu,cert=structural_null(ct,seed);cts.append(nu);write(G/f'inputs/Eye_parent_packet_{i}.json',dict(ct=nu,certificate=cert));jobs.append((dict(config=c,ct=nu,ties=sk),3600,f'Eye_null_{i}'))
    oo=wave(jobs,workers=2);write(R/'EYE_OUTPUT_SEAL1208.json',dict(Eye=compact(o),nulls=[compact(v)for v in oo]))
    load_selector();nulls=[null_grade(v,c,nu,sk)for v,nu in zip(oo,cts)]
    write(R/'EYE1208.json',dict(status=o['status'],Eye=compact(o),nulls=nulls,readable_Eye=False));checkpoint('single frozen Eye call and4 parent nulls complete')

def admit(host):
    f=freeze(host)
    workers=read(R/'MATCHED1208.json').get('next_workers',2)
    if remaining()<math.ceil(8/workers)*1800+1200:
        request(f,'The full frozen fresh gate does not fit before the1200second closeout reserve.');return
    generate(f)
    if gate(f):eye(f)

if __name__=='__main__':
    if sys.argv[1]=='test':print(json.dumps(request_test()))
    elif sys.argv[1]=='execute':
        assert sys.argv[2:]==['--owner-direction','SKELR1208_CONTINUE']
        START=dt.datetime.now(dt.timezone.utc);DEADLINE=START+dt.timedelta(seconds=36000)
        import sk1208_run as run
        run.START=START;run.DEADLINE=DEADLINE
        request_test();f=verify_freeze()
        if not(R/'GATE_INPUT1208.json').exists():generate(f)
        if (R/'GATE1208.json').exists():assert read(R/'GATE1208.json')['status']=='PASS','Failed gate never rerun'
        elif not gate(f):raise SystemExit(0)
        eye(f)
    else:raise SystemExit('Unknown command')
