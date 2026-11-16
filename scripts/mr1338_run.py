"""Frozen TCTIME intermediate-rung pilot, on public-book synthetic puzzles only."""
from mr1338_common import *
import signal

def stage0():
    clock('stage0_before')
    old = ROOT/'results/tctime_1298_20261111'
    protocol = read(old/'PROTOCOL.json')
    checked=[]
    for row in protocol['pins']:
        assert pin(ROOT/row['path']) == row, ('PIN_MISMATCH',row['path'])
        checked.append(row)
    assert pin(G/'search')['sha256'] == protocol['binary']['sha256'], 'REBUILT_BINARY_MISMATCH'
    assert pin(ROOT/protocol['binary']['path']) == protocol['binary']
    functions=[]
    for rel in ('tt1298_child.py','tq1283_child.py','rx1254_soft.py','nh1266_soft.py','tq1283_common.py'):
        path=ROOT/'scripts'/rel
        # Whole-file pins above or the original precheck anchor each AST digest.
        expected=next(p for p in protocol['pins']+read(old/'STAGE0_PRECHECK.json')['checked_pins'] if p['path']==str(path.relative_to(ROOT)))
        assert pin(path)==expected
        for node in ast.parse(path.read_text()).body:
            if isinstance(node,(ast.FunctionDef,ast.ClassDef)):
                functions.append(dict(file=rel,name=node.name,sha256=hashlib.sha256(ast.dump(node,include_attributes=False).encode()).hexdigest()))
    for row in protocol['LM']['models']:
        for k in ('tables','native_table'):
            assert pin(ROOT/row[k]['path']) == row[k]
            shutil.copyfile(ROOT/row[k]['path'],G/Path(row[k]['path']).name)
    roundtrips=[]
    for lang in ('en','fi'):
        p=read(ROOT/f'generated/tt1298/inputs/p29_{lang}.json')
        ans=read(ROOT/f'generated/tt1298/answers/p29_{lang}.json')
        assert encrypt(ans['plaintext'],ans['key'],29)==p['ciphertext']
        assert decrypt(p['ciphertext'],ans['key'],29)==ans['plaintext']
        assert physical(ans['plaintext'],ans['key'],29)==p['ciphertext']
        roundtrips.append(dict(language=lang,characters=1027,status='PASS'))
    assert fraction_counts(1,4)==[25,26,29,25,34,31,29,30,28]
    counts=fraction_counts(3,8)
    practice=[b for b in read(old/'SOURCES.json')['books'] if b['role']=='plant']
    fresh=read(old/'LONGJOB_RESERVATIONS.json')['books']
    for b in practice:
        for f in fresh:
            assert b['id'] != f['id'] and b['title'].casefold()!=f['title'].casefold()
            assert not set(b.get('PG_aliases',[])) & set(f.get('PG_aliases',[]))
            assert b['body']['sha256'] != f['body']['sha256']
    dump('DEVELOPMENT_SOURCES',dict(practice=practice,excluded_fresh=[dict(id=b['id'],title=b['title'],aliases=b.get('PG_aliases',[])) for b in fresh],disjoint_by_id_title_alias_body_hash=True,fresh_bodies_opened=False))
    # Replay a saved pilot snapshot at precisely its proposal count. Only the
    # outer stopping guard changes in this audit binary; puzzle/RNG functions do not.
    stem=ROOT/'generated/tt1298/outputs/en50_seed1_seg1'
    receipt=parse(str(stem)+'.native_output.at150');count=receipt['proposals']
    code=(ROOT/'scripts/tt1298_search.cpp').read_text()
    assert code.count('while(elapsed()<cap){')==1
    replay=code.replace('while(elapsed()<cap){',f'while(iterations<{count}){{')
    src=G/'replay.cpp';src.write_text(replay)
    subprocess.run(['clang++','-O3','-std=c++17',str(src),'-o',str(G/'replay')],check=True)
    op=G/'outputs/replay.native'
    subprocess.run([str(G/'replay'),str(stem)+'.native_input',str(G/'lm_en.bin'),str(op),'1200','1298001',str(stem)+'.warm'],check=True)
    actual=parse(op)
    fields=['key','plaintext','proposals','accepted','restarts','objective','lm','reader_hits','crib_hits']
    assert all(actual[k]==receipt[k] for k in fields), 'EXACT_PROPOSAL_REPLAY_MISMATCH'
    dump('STAGE0',dict(status='PASS',checked_pins=checked,binary=pin(G/'search'),function_hashes=functions,roundtrips=roundtrips,replay=dict(seed=1298001,proposals=count,fields_exact=fields,reference=pin(Path(str(stem)+'.native_output.at150')),output=pin(op),audit_only_change='outer stopping guard replaced by saved proposal count; solver functions unchanged'),rounding=dict(rule='1298 custom 25% largest remainder, nearest integer total; ties by message index',quarter=fraction_counts(1,4),three_eighths=counts,known=sum(counts),half_original=[n//2 for n in L])))
    clock('stage0_after')
    checkpoint('Stage 0 exact binary and proposal replay')

def child():
    # Execute precisely the pinned preparation and solve functions under our
    # own storage/clock. No historical common module is imported.
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns.update(linear_sum_assignment=linear_sum_assignment,signal=signal)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    ns['solve'](sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))

def prepare_pilot():
    clock('stage1_freeze_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    # A resumed Stage 0 invocation can predate this supplemental source check.
    old=ROOT/'results/tctime_1298_20261111'
    practice=[b for b in read(old/'SOURCES.json')['books'] if b['role']=='plant']
    fresh=read(old/'LONGJOB_RESERVATIONS.json')['books']
    for b in practice:
        for f in fresh:
            assert b['id']!=f['id'] and b['title'].casefold()!=f['title'].casefold()
            assert not set(b.get('PG_aliases',[])) & set(f.get('PG_aliases',[]))
            assert b['body']['sha256']!=f['body']['sha256']
    dump('DEVELOPMENT_SOURCES',dict(practice=practice,excluded_fresh=[dict(id=b['id'],title=b['title'],aliases=b.get('PG_aliases',[])) for b in fresh],disjoint_by_id_title_alias_body_hash=True,fresh_bodies_opened=False))
    positives=[dict(tag=f'positive_en50_s{i}',input='positive_en50',seed=1298000+i,language='en',kind='positive') for i in (1,2)]
    precheck=read(R/'STAGE0.json');precheck['development_source_check']=pin(R/'DEVELOPMENT_SOURCES.json');write(R/'STAGE0.json',precheck)
    specs=[]
    for lang in ('en','fi'):
        for i in range(2):
            for j in range(3):
                specs.append(dict(tag=f'{lang}{i}_r38_s{j}',input=f'{lang}{i}_r38',seed=133800100+100*(lang=='fi')+10*i+j,language=lang,kind='development'))
    dump('PROTOCOL',dict(frozen_utc=utc(),model='L1249 p29/A27, names unknown, readers supplied; unchanged 1298 mathematics',cap_seconds=1200,workers=2,positives=positives,pilot=specs,rounding=dict(rule='1298 custom25 largest remainder, nearest total, message-index tie break',counts=fraction_counts(3,8),known=sum(fraction_counts(3,8))),go='at least one certificate per language OR pooled >=2/12; positive >=1/2 required',extra='if >=6/12 then EN+FI at5/16, two seeds each if time allows; same GO rule (both languages or pooled>=2/4)',selection='frozen objective; certificate priority; first independently verified certificate ends run',certificate='legal key; all nine texts physically re-encrypt exactly; independent inverse decode; all supplied letters agree',fresh_job='GO only; four new works and two nulls; independent1200s restarts;50400s/case;40h queue cap',pins=[pin(ROOT/'scripts'/n) for n in ('tt1298_child.py','tt1298_search.cpp','tq1283_child.py','tq1283_common.py','rx1254_soft.py','nh1266_soft.py')],binary=pin(G/'search'),synthetic_only=True,owner_gate_credit=0,p83_credit=0))
    shutil.copyfile(ROOT/'generated/tt1298/inputs/p29_en_known50.json',G/'inputs/positive_en50.json')
    shutil.copyfile(ROOT/'generated/tt1298/answers/p29_en_known50.json',G/'answers/positive_en50.json')
    rows=[]
    for lang in ('en','fi'):
        for i,b in enumerate(b for b in practice if b['language']==lang):
            body=ROOT/b['body']['path'];assert pin(body)==b['body']
            dest=G/'books'/body.name;shutil.copyfile(body,dest)
            seed=1338030000000+100*(lang=='fi')+i
            pt,draws=source(dest.read_text(),seed);key,tries=keygen(seed+10**13,29)
            assert physical(pt,key,29)==encrypt(pt,key,29)
            tag=f'{lang}{i}_r38'
            p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=crib(pt,3,8),language=lang)
            ans=dict(plaintext=pt,key=key,seed=seed,draw_offsets=draws,book=b['id'],law='L1249',rejection_attempts=tries)
            write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
            rows.append(dict(tag=tag,book=b['id'],input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json'))))
    dump('PILOT_INPUTS',dict(rows=rows,development_only=True))
    clock('stage1_freeze_after');checkpoint('freeze 3 eighths development pilot')

def batch(specs,label):
    assert len(specs)<=2
    clock('before_'+label)
    active=[];results=[]
    try:
        for s in specs:
            op=G/'outputs'/(s['tag']+'.json');assert not op.exists()
            fd=op.with_suffix('.log').open('w');start=time.monotonic()
            env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
            c=subprocess.Popen([PY,'-B',str(Path(__file__).relative_to(ROOT)),'child',str(G/'inputs'/(s['input']+'.json')),str(op),'1200',str(s['seed'])],stdout=fd,stderr=subprocess.STDOUT,env=env)
            active.append(dict(c=c,fd=fd,start=start,op=op,s=s,seen={}))
            event('CHILDREN',dict(event='launch',tag=s['tag'],pid=c.pid))
        while active:
            for x in list(active):
                c=x['c'];elapsed=time.monotonic()-x['start'];early=None
                native=Path(str(x['op'].with_suffix(''))+'.native_output')
                if c.poll() is None:
                    for path in [native]+sorted(native.parent.glob(native.name+'.at*')):
                        if not path.exists():continue
                        stamp=path.stat().st_mtime_ns
                        if x['seen'].get(str(path))==stamp:continue
                        x['seen'][str(path)]=stamp
                        out=parse(path);p=read(G/'inputs'/(x['s']['input']+'.json'))
                        if certificate(p,out['key'],out['plaintext']):early=out;break
                if early is not None:
                    c.send_signal(signal.SIGINT);c.wait(timeout=30)
                    early.update(certificate=True,seconds=elapsed,seed=x['s']['seed']);write(x['op'],early)
                elif c.poll() is None and elapsed>1200:
                    c.send_signal(signal.SIGINT);c.wait(timeout=30)
                if c.poll() is None:continue
                c.wait();x['fd'].close();active.remove(x)
                event('CHILDREN',dict(event='reap',tag=x['s']['tag'],pid=c.pid,returncode=c.returncode,seconds=elapsed))
                assert x['op'].exists(),('CHILD_FAILED',x['s']['tag'])
                # Seal each development output before grading it.
                seal=pin(x['op']);event('SEALS',dict(tag=x['s']['tag'],output=seal))
                out=read(x['op']);p=read(G/'inputs'/(x['s']['input']+'.json'));ans=read(G/'answers'/(x['s']['input']+'.json'))
                row=dict(**x['s'],**grade(p,ans,out),charged_seconds=out['seconds'],time_to_certificate=out['seconds'] if out['certificate'] else None,output=seal)
                event('RUNS',row);results.append(row)
            if active:time.sleep(5)
    finally:
        for x in active:
            if x['c'].poll() is None:x['c'].send_signal(signal.SIGINT)
            x['c'].wait(timeout=30);x['fd'].close()
    clock('after_'+label);return results

def positive():
    p=read(R/'PROTOCOL.json');rows=batch(p['positives'],'positive_control')
    ok=any(x['certified'] for x in rows)
    dump('POSITIVE',dict(status='PASS' if ok else 'STOP',rows=rows,required_certificates=1))
    checkpoint('positive control '+('PASS' if ok else 'STOP'))
    assert ok,'POSITIVE_CONTROL_FAILED_STOP'

def pilot():
    assert read(R/'POSITIVE.json')['status']=='PASS'
    specs=read(R/'PROTOCOL.json')['pilot']
    for i in range(0,len(specs),2):
        done={x['tag'] for x in run_rows()} if (R/'RUNS.jsonl').exists() else set()
        todo=[s for s in specs[i:i+2] if s['tag'] not in done]
        if todo:batch(todo,f'pilot_pair_{i//2}')
        checkpoint(f'3 eighths pair {i//2+1}')
    summarize()

def run_rows():return [json.loads(s) for s in (R/'RUNS.jsonl').read_text().splitlines()]
def wilson(k,n):
    z=1.959963984540054;d=1+z*z/n;center=(k/n+z*z/(2*n))/d;half=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))/d
    return [max(0,center-half),min(1,center+half)]
def summarize():
    import statistics
    clock('stage1_summary_before')
    rows=[r for r in run_rows() if r['kind']=='development'];assert len(rows)==12
    langs=[]
    for lang in ('en','fi'):
        a=[r for r in rows if r['language']==lang];k=sum(r['certified'] for r in a)
        times=[r['time_to_certificate'] for r in a if r['certified']]
        langs.append(dict(language=lang,certified=k,runs=len(a),rate=k/len(a),wilson95=wilson(k,len(a)),median_correct=statistics.median(r['correct'] for r in a),median_certificate_seconds=statistics.median(times) if times else None))
    k=sum(r['certified'] for r in rows);go=all(r['certified']>=1 for r in langs) or k>=2
    dump('VERDICT',dict(rung='3/8',known=sum(fraction_counts(3,8)),languages=langs,pooled=dict(certified=k,runs=12,rate=k/12,wilson95=wilson(k,12)),GO=go,extra_eligible=k>=6,job_requested=False,rows=rows,limit='Development practice books, repeated seeds within four plants; Wilson intervals are descriptive run-level intervals and ignore within-plant dependence. Certificate rate is not a fresh98% success rate.'))
    clock('stage1_summary_after');checkpoint('3 eighths restart rate and GO decision')

def audit():
    clock('audit_before')
    from types import SimpleNamespace
    tables=model_tables()
    # Frozen independent physical projection, with the same bit-exact arrays
    # held in memory instead of unpacking their NPZ archive at every letter.
    ns=dict(globals());ns['np']=SimpleNamespace(load=lambda path:tables[read_language(path)],argmax=np.argmax)
    defs(ROOT/'scripts/tq1283_replay.py',{'projection'},ns)
    checked=[]
    for row in run_rows():
        path=ROOT/row['output']['path'];assert pin(path)==row['output']
        p=read(G/'inputs'/(row['input']+'.json'));out=read(path);ans=read(G/'answers'/(row['input']+'.json'))
        replay=ns['projection'](p,out['key'])
        assert replay['text']==out['plaintext']
        assert abs(replay['objective']-out['objective'])<1e-7
        assert replay['reader_hits']==out['reader_hits'] and replay['crib_hits']==out['crib_hits']
        assert all(row[k]==v for k,v in grade(p,ans,out).items())
        checked.append(dict(tag=row['tag'],projection_exact=True,certificate=row['certified'],physical_reencrypt=row['certified']))
    kids=[json.loads(s) for s in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(x['pid'] for x in kids if x['event']=='launch')==sorted(x['pid'] for x in kids if x['event']=='reap')
    for p in read(R/'PROTOCOL.json')['pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'search')==read(R/'PROTOCOL.json')['binary']
    dump('AUDIT',dict(status='PASS',rows=checked,all_controller_children_reaped=True,native_cleanup='Pinned solve finally kills and waits for its native child on interruption; no unrelated process inspection.',frozen_pins_unchanged=True))
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in ('cache','tmp') for x in p.relative_to(G).parts) and p.name!='.gitignore']
    dump('BULK_MANIFEST',dict(files=files,dependencies='Python3.12.15/numpy/scipy/clang++; macOS Apple Silicon; numerical threads1',regeneration=[f'{PY} -B scripts/mr1338_run.py stage0',f'{PY} -B scripts/mr1338_run.py prepare_pilot',f'{PY} -B scripts/mr1338_run.py positive',f'{PY} -B scripts/mr1338_run.py pilot',f'{PY} -B scripts/mr1338_run.py audit'],build='TMPDIR=generated/mr1338/tmp CLANG_MODULE_CACHE_PATH=generated/mr1338/cache/clang clang++ -O3 -std=c++17 scripts/tt1298_search.cpp -o generated/mr1338/search',limit='Timed search varies with load; sealed proposals/output hashes are observations. Fixed-proposal Stage0 replay is exact. Practice inputs regenerate from pinned public bodies and seeds.'))
    clock('audit_after');checkpoint('independent final replay and bulk manifest')

def read_language(path):
    name=Path(path).name
    assert name in ('lm_en.npz','lm_fi.npz')
    return name[3:5]

if __name__=='__main__': globals()[sys.argv[1]]()
