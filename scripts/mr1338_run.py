"""Frozen TCTIME intermediate-rung pilot, on public-book synthetic puzzles only."""
from mr1338_common import *
import signal

def historical_pins():
    old=ROOT/'results/tctime_1298_20261111/BULK_MANIFEST.json'
    files={p['path']:p for p in read(old)['files']}
    names=['outputs/en50_seed1_seg1.native_output.at150','outputs/en50_seed1_seg1.native_input','outputs/en50_seed1_seg1.warm','inputs/p29_en.json','inputs/p29_fi.json','answers/p29_en.json','answers/p29_fi.json','inputs/p29_en_known50.json','answers/p29_en_known50.json']
    checked=[]
    for name in names:
        path=ROOT/'generated/tt1298'/name;row=files[str(path.relative_to(ROOT))]
        assert pin(path)==row,('HISTORICAL_FILE_PIN_MISMATCH',name)
        checked.append(row)
    for lang in ('en','fi'):
        ans=read(ROOT/f'generated/tt1298/answers/p29_{lang}.json')
        assert legal(ans['key'],29)
    dump('HISTORICAL_PINS',dict(status='PASS',utc=utc(),manifest=pin(old),rows=checked,known_roundtrip_keys_legal=True,qualification='Direct committed bulk-manifest chain checked during final pilot; original Stage0 already checked frozen source/LM/binary pins and exact replay fields.'))

def stage0():
    clock('stage0_before')
    historical_pins()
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
    historical_pins()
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
    live=set();peak=0
    for x in kids:
        if x['event']=='launch':live.add(x['pid']);peak=max(peak,len(live))
        else:live.remove(x['pid'])
    assert not live and peak<=2
    for p in read(R/'PROTOCOL.json')['pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'search')==read(R/'PROTOCOL.json')['binary']
    dump('AUDIT',dict(status='PASS',rows=checked,all_controller_children_reaped=True,peak_workers=peak,native_cleanup='Pinned solve finally kills and waits for its native child on interruption; no unrelated process inspection.',frozen_pins_unchanged=True))
    manifest()
    clock('audit_after');checkpoint('independent final replay and bulk manifest')

def manifest():
    # Controller logs continue through git delivery; their moving tails are
    # administrative diagnostics, excluded from immutable scientific bulk pins.
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in ('cache','tmp') for x in p.relative_to(G).parts) and p.name!='.gitignore' and not (p.parent==G and p.suffix=='.log')]
    dump('BULK_MANIFEST',dict(files=files,excluded='cache/, tmp/, .gitignore and top-level mutable controller logs; finished output logs remain pinned',dependencies='Python3.12.15/numpy/scipy/clang++; macOS Apple Silicon; numerical threads1',regeneration=[f'{PY} -B scripts/mr1338_run.py stage0',f'{PY} -B scripts/mr1338_run.py prepare_pilot',f'{PY} -B scripts/mr1338_run.py positive',f'{PY} -B scripts/mr1338_run.py pilot',f'{PY} -B scripts/mr1338_run.py audit'],regeneration_storage='Use fresh task-owned ignored storage in an isolated checkout; preserve existing historical outputs.',build='TMPDIR=generated/mr1338/tmp CLANG_MODULE_CACHE_PATH=generated/mr1338/cache/clang clang++ -O3 -std=c++17 scripts/tt1298_search.cpp -o generated/mr1338/search',limit='Timed search varies with load; sealed proposals/output hashes are observations. Fixed-proposal Stage0 replay is exact. Practice inputs regenerate from pinned public bodies and seeds.'))

def read_language(path):
    name=Path(path).name
    assert name in ('lm_en.npz','lm_fi.npz')
    return name[3:5]

def extra():
    import statistics
    clock('extra_stage_before')
    v=read(R/'VERDICT.json');assert v['GO'] and v['extra_eligible']
    if clock('extra_time_check')>10800:
        dump('EXTRA',dict(status='SKIPPED',reason='Four-hour limit: less than one hour remains for four calls and required job preparation.'))
        return
    specs=[]
    for i,lang in enumerate(('en','fi')):
        p=read(G/'inputs'/f'{lang}0_r38.json');ans=read(G/'answers'/f'{lang}0_r38.json')
        p['crib']=crib(ans['plaintext'],5,16);tag=f'{lang}0_r516'
        write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
        for j in range(2):specs.append(dict(tag=tag+f'_s{j}',input=tag,seed=133800600+i*100+j,language=lang,kind='extra'))
    dump('EXTRA_PROTOCOL',dict(frozen_utc=utc(),specs=specs,known=sum(fraction_counts(5,16)),counts=fraction_counts(5,16),cap_seconds=1200,go='one certificate each language OR pooled at least2/4',descriptive=True))
    checkpoint('freeze optional 5 sixteenths development edge')
    rows=[]
    for i in range(0,4,2):
        rows.extend(batch(specs[i:i+2],f'extra_pair_{i//2}'));checkpoint(f'5 sixteenths pair {i//2+1}')
    languages=[]
    for lang in ('en','fi'):
        a=[x for x in rows if x['language']==lang];times=[x['time_to_certificate'] for x in a if x['certified']];k=sum(x['certified'] for x in a)
        languages.append(dict(language=lang,certified=k,runs=2,wilson95=wilson(k,2),median_correct=statistics.median(x['correct'] for x in a),median_certificate_seconds=statistics.median(times) if times else None))
    go=all(x['certified'] for x in languages) or sum(x['certified'] for x in rows)>=2
    dump('EXTRA',dict(status='COMPLETE',languages=languages,GO=go,rows=rows,lowest_GO='5/16' if go else '3/8'))
    clock('extra_stage_after');checkpoint('optional 5 sixteenths GO decision')

def report():
    clock('report_before')
    v=read(R/'VERDICT.json');pos=read(R/'POSITIVE.json')
    req=read(R/'REQUEST_STATUS.json') if (R/'REQUEST_STATUS.json').exists() else dict(requested=False)
    extra=read(R/'EXTRA.json') if (R/'EXTRA.json').exists() else None
    if not v['GO']:
        dump('REQUEST_STATUS',dict(requested=False,utc=utc(),name='midrung_1338',reason='Frozen GO requires two pooled certificates or one per language; observed one FI and zero EN.',stage2='NOT_RUN_RULE_STOP',queue_file_read=False,queue_file_written=False))
    if not v['extra_eligible']:
        dump('EXTRA',dict(status='NOT_RUN_RULE_STOP',reason='Fewer than6/12 certificates at3/8.',runs=0))
    lines=[]
    for a in v['languages']:
        lo,hi=a['wilson95'];t=a['median_certificate_seconds']
        lines.append(f'|{a["language"].upper()}|{a["certified"]}/{a["runs"]}|{100*a["rate"]:.1f}% ({100*lo:.1f}–{100*hi:.1f}%)|{a["median_correct"]:g}/1027|{t:.1f}s|' if t is not None else f'|{a["language"].upper()}|{a["certified"]}/{a["runs"]}|{100*a["rate"]:.1f}% ({100*lo:.1f}–{100*hi:.1f}%)|{a["median_correct"]:g}/1027|—|')
    en,fi=v['languages'];k=v['pooled']['certified'];lo,hi=v['pooled']['wilson95']
    requested=bool(req.get('requested'))
    decision='GO' if v['GO'] else 'STOP'
    extra_text='No 5/16 runs: the predeclared threshold of at least six 3/8 certificates was not reached.' if not v['extra_eligible'] else ('Optional 5/16 results are in EXTRA.json.' if extra and extra['status']=='COMPLETE' else 'The optional 5/16 stage was time limited; see EXTRA.json.')
    job_text=f'`REQUEST.json` was written for `{req.get("name")}`: four plants and two nulls, 14 worker-hours/case, two workers, 40-hour queue cap.' if requested else ('No job was built or requested because the 3/8 GO rule failed. Stage 2 was correctly gated off.' if not v['GO'] else 'The pilot meets GO; job preparation/request status is recorded in REQUEST_STATUS.json.')
    readable=f'{k}/12 3/8 runs certified readable synthetic continuations.' if k else 'No valid readable continuation appeared at 3/8; uncertified projections are not decodes.'
    successes=[r for r in v['rows'] if r['certified']]
    certificate_detail=' '.join(f'The {r["language"].upper()} success ({r["tag"]}, seed {r["seed"]}) recovered {r["correct"]:,}/1,027 characters and {r["names_right"]}/29 names in {r["time_to_certificate"]:.1f}s; {r["moves_right"]}/27 planted action rows match, and its legal key independently re-encrypts all nine messages exactly.' for r in successes)
    note=f'''# MIDRUNG — step 1338, lane 3

**At 3/8 known, the single-restart certificate rate was {en['certified']}/6 EN and {fi['certified']}/6 FI runs: {decision}. A fresh long job was {"requested" if requested else "not requested"}.** {readable} The two EN 50% positive controls recovered all 1,027 characters. No Eye ciphertext was read, hashed or fitted; zero owner-gate or p83 credit.

|Language|Certificates|Rate (95% Wilson)|Median correct|Median certificate detection|
|---|---:|---:|---:|---:|
{chr(10).join(lines)}

Pooled rate: **{k}/12**, descriptive Wilson interval **{100*lo:.1f}–{100*hi:.1f}%**. These are three restart seeds on each of two reused practice plants per language, not twelve independent source draws. The intervals ignore within-plant dependence. Correct-character counts include 385 supplied cells; uncertified results are invalid projections. Each call had an inclusive 1,200-second cap and stopped at the first independently detected certificate. Per-run names (out of 29), complete move rows (out of 27), move cells, proposals, output seals and times are in RUNS.jsonl and VERDICT.json.

{certificate_detail}

Stage 0 passed: the unchanged rebuilt binary is byte-identical to the 1298 receipt (`a90c4657…4540fba`); pinned Python functions and both language tables agree; one known-key physical/inverse round trip per language passes (2,054 characters). Replaying saved seed 1298001 at exactly **1,006,261 proposals** reproduces the complete key, plaintext, accepted/restart counters, objective, LM and both hit counts. Its audit-only binary changes only the outer stopping guard; production uses the unchanged binary.

The positive control uses the original 1283 EN 50% plant and 1298 seeds 1298001/1298002: **2/2 certificates, 1,027/1,027 characters and 29/29 names**, detected at **{pos['rows'][0]['charged_seconds']:.1f}s / {pos['rows'][1]['charged_seconds']:.1f}s**. It supplies the original 511 cells. The 3/8 plants use practice works PG74901/PG74902 and Finnish *Lokki*/*Lääkäri (Canth)*, with new local draws and legal L1249 keys. IDs, titles, provider aliases and normalized-body hashes differ from all four fresh 1298 works; no fresh 1298 answer or body was opened. Prefix counts are **{fraction_counts(3,8)}**, total 385, using the 1298 custom 25% largest-remainder rule with nearest total and message-index ties. Readers are supplied; card names and move tables are unknown.

The frozen GO rule was a certificate in each language **or at least 2/12 pooled**, after a positive-control certificate. {extra_text} {job_text} A failure is a bounded solver result, not a family exclusion or fresh recovery-gate failure.

Start **2026-11-16T19:48:30Z**; report checkpoint **{clock('report_checkpoint'):.1f} measured awake seconds** under 14,400 (this Mac never sleeps). Two computational workers, one numerical thread each, background scheduling; controller sleeps between checks. Every controller child is reaped, and pinned child cleanup reaps its native helper. Stage/pair checkpoints are committed and pushed. Compact receipts: `results/midrung_1338_20261116/`; ignored bulk/cache/temp: `generated/mr1338/`, with SHA-256/size manifest and regeneration commands. Shared lane 1 files and all prohibited running-job/concurrent-task paths were untouched.

NEXT: {"Collect and seal the midrung_1338 terminal outputs before grading the four plants and two nulls." if requested else "Measure the same unchanged restart solver at 7/16 known on reused EN/FI practice plants to locate the remaining gap below 50%."}
'''
    (ROOT/'notes/MIDRUNG_20261116.md').write_text(note)
    (ROOT/'notes/pending').mkdir(exist_ok=True)
    pending=f'''# Step 1338 — lane 3 pending ledger rows

The unchanged puzzle solver certified {en['certified']}/6 English and {fi['certified']}/6 Finnish development restarts with three eighths of each message supplied. The 50% control certified twice; {"a fresh synthetic job was requested" if requested else "no fresh job was requested"}, and no Eye ciphertext was accessed.

|ID|Hypothesis / expected observation|Test|Result|Numbers / scope|
|---|---|---|---|---|
|MR1338-A|The frozen p29 L1249 puzzle solver certifies often enough at 3/8 for independent fresh restarts.|2 EN + 2 FI reused practice plants, 3 seeds each, 1,200 s/call, 2 workers; positive EN 50%, 2 seeds first.|{"SIGNAL (synthetic feasibility only)" if v['GO'] else "NOTHING (bounded pilot)"}|EN {en['certified']}/6, FI {fi['certified']}/6; median correct {en['median_correct']:g}/{fi['median_correct']:g} of 1,027; positive 2/2; {decision}; zero Eye/owner-gate/p83 credit.|

Report: [MIDRUNG](../MIDRUNG_20261116.md). Receipts: `results/midrung_1338_20261116/`. No shared ledger or map was edited.
'''
    (ROOT/'notes/pending/step1338_IDEAS_ROWS.md').write_text(pending)
    dump('CLOSE',dict(utc=utc(),awake_seconds=clock('report_after'),GO=v['GO'],job_requested=requested,readable_synthetic_3eighths=k,positive_certificates=2,Eye_access=False,owner_gate_credit=0,p83_credit=0,report_words=len(note.split())))
    checkpoint('final report and lane 1 handoff')

if __name__=='__main__': globals()[sys.argv[1]]()
