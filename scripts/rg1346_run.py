"""RUNG716: unchanged 1298 puzzle solver, synthetic intermediate-rung test."""
from rg1346_common import *
import signal

def child():
    # Execute precisely the pinned preparation and solve functions under our
    # own storage/clock. No historical common module is imported.
    from scipy.optimize import linear_sum_assignment
    ns=globals();ns.update(linear_sum_assignment=linear_sum_assignment,signal=signal)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    ns['solve'](sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]))

def batch(specs,label):
    clock('before_'+label)
    active=[];results=[];pending=list(specs)
    try:
        while active or pending:
            while pending and len(active)<2:
                s=pending.pop(0)
                clock('launch_'+s['tag'],solver=True)
                op=G/'outputs'/(s['tag']+'.json');assert not op.exists()
                fd=op.with_suffix('.log').open('w');start=time.monotonic()
                env=os.environ.copy();env['TT1298_STARTED_MONO']=str(start)
                c=subprocess.Popen([PY,'-B',str(Path(__file__).relative_to(ROOT)),'child',str(G/'inputs'/(s['input']+'.json')),str(op),'1200',str(s['seed'])],stdout=fd,stderr=subprocess.STDOUT,env=env)
                active.append(dict(c=c,fd=fd,start=start,op=op,s=s,seen={}))
                event('CHILDREN',dict(event='launch',tag=s['tag'],pid=c.pid))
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

def run_rows():return [json.loads(s) for s in (R/'RUNS.jsonl').read_text().splitlines()]

def wilson(k,n):
    z=1.959963984540054;d=1+z*z/n;center=(k/n+z*z/(2*n))/d;half=z*math.sqrt(k/n*(1-k/n)/n+z*z/(4*n*n))/d
    return [max(0,center-half),min(1,center+half)]

def copied(src,dest,expected):
    raw=Path(src).read_bytes()
    assert len(raw)==expected['bytes'] and hashlib.sha256(raw).hexdigest()==expected['sha256'], str(src)
    Path(dest).parent.mkdir(parents=True,exist_ok=True)
    Path(dest).write_bytes(raw)
    return dict(source=str(src),receipt=expected,local=pin(dest))

def stage0():
    clock('stage0_before',solver=True)
    lane=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3')
    old=ROOT/'results/tctime_1298_20261111'; mr=ROOT/'results/midrung_1338_20261116'
    protocol=read(old/'PROTOCOL.json'); captures=[]
    dependencies=read(mr/'PROTOCOL.json')['pins']
    for row in dependencies:assert pin(ROOT/row['path'])==row,row['path']
    dump('DEPENDENCIES',dict(status='PASS',utc=utc(),pins=dependencies,binary_expected=protocol['binary']['sha256']))
    for row in protocol['pins']:
        assert pin(ROOT/row['path'])==row, row['path']
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tt1298_search.cpp'),'-o',str(G/'search')],check=True,timeout=120)
    assert pin(G/'search')['sha256']==protocol['binary']['sha256'], 'REBUILT_BINARY_MISMATCH'
    for row in protocol['LM']['models']:
        for field in ('tables','native_table'):
            receipt=row[field]
            captures.append(copied(lane/'generated/mr1338'/Path(receipt['path']).name,G/Path(receipt['path']).name,receipt))
    manifest={p['path']:p for p in read(mr/'BULK_MANIFEST.json')['files']}
    for spec in read(mr/'PILOT_INPUTS.json')['rows']:
        for field,folder in (('input','inputs'),('answer','answers')):
            receipt=spec[field]
            captures.append(copied(lane/receipt['path'],G/folder/Path(receipt['path']).name,receipt))
    for folder in ('inputs','answers'):
        rel=f'generated/mr1338/{folder}/positive_en50.json'
        captures.append(copied(lane/rel,G/folder/'positive_en50.json',manifest[rel]))
    ttmanifest={p['path']:p for p in read(old/'BULK_MANIFEST.json')['files']}
    stem='generated/tt1298/outputs/en50_seed1_seg1'
    for suffix in ('.native_input','.native_output.at150','.warm'):
        rel=stem+suffix
        captures.append(copied(lane/rel,G/'replay'/Path(rel).name,ttmanifest[rel]))
    trips=[]
    for lang in ('en','fi'):
        packet=read(G/f'inputs/{lang}0_r38.json');ans=read(G/f'answers/{lang}0_r38.json')
        assert legal(ans['key'],29)
        assert encrypt(ans['plaintext'],ans['key'],29)==packet['ciphertext']
        assert physical(ans['plaintext'],ans['key'],29)==packet['ciphertext']
        assert decrypt(packet['ciphertext'],ans['key'],29)==ans['plaintext']
        trips.append(dict(language=lang,messages=9,characters=1027,status='PASS'))
    receipt=parse(G/'replay/en50_seed1_seg1.native_output.at150'); count=receipt['proposals']
    code=(ROOT/'scripts/tt1298_search.cpp').read_text();assert code.count('while(elapsed()<cap){')==1
    (G/'replay.cpp').write_text(code.replace('while(elapsed()<cap){',f'while(iterations<{count}){{'))
    subprocess.run(['clang++','-O3','-std=c++17',str(G/'replay.cpp'),'-o',str(G/'replay_search')],check=True,timeout=120)
    clock('proposal_replay_before',solver=True)
    op=G/'outputs/replay.native'
    subprocess.run([str(G/'replay_search'),str(G/'replay/en50_seed1_seg1.native_input'),str(G/'lm_en.bin'),str(op),'1200','1298001',str(G/'replay/en50_seed1_seg1.warm')],check=True,timeout=600)
    actual=parse(op);fields=['key','plaintext','proposals','accepted','restarts','objective','lm','reader_hits','crib_hits']
    assert all(actual[k]==receipt[k] for k in fields), 'PROPOSAL_REPLAY_MISMATCH'
    counts=fraction_counts(7,16);assert sum(counts)==round(7/16*1027)==449
    dump('STAGE0',dict(status='PASS',start_utc=START.isoformat(),binary=pin(G/'search'),source=pin(ROOT/'scripts/tt1298_search.cpp'),pins=protocol['pins'],copied=captures,roundtrips=trips,replay=dict(seed=1298001,proposals=count,fields_exact=fields,output=pin(op),audit_only_guard_changed=True),prefix_counts=counts,known=sum(counts),rounding='largest remainder; nearest total; message-index ties',awake_seconds=clock('stage0_after')))
    print(json.dumps(dict(stage0='PASS',prefix_counts=counts,total=sum(counts))),flush=True)
    checkpoint('Stage 0 exact binary round trips and proposal replay')

def prepare_pilot():
    clock('stage1_prepare_before')
    assert read(R/'STAGE0.json')['status']=='PASS'
    inputs=[];specs=[]
    for lang in ('en','fi'):
        for i in range(2):
            src=f'{lang}{i}_r38';tag=f'{lang}{i}_r716'
            p=read(G/f'inputs/{src}.json');ans=read(G/f'answers/{src}.json')
            p['crib']=crib(ans['plaintext'],7,16)
            assert certificate(p,ans['key'],ans['plaintext'])
            write(G/f'inputs/{tag}.json',p);write(G/f'answers/{tag}.json',ans)
            inputs.append(dict(tag=tag,book=ans['book'],input=pin(G/f'inputs/{tag}.json'),answer=pin(G/f'answers/{tag}.json')))
            for j in range(3):
                # Preserve 1338 restart seeds to make the descriptive comparison paired.
                specs.append(dict(tag=f'{tag}_s{j}',input=tag,seed=133800100+100*(lang=='fi')+10*i+j,language=lang,kind='development'))
    positive=dict(tag='positive_en50_s1',input='positive_en50',seed=1298001,language='en',kind='positive')
    dump('PROTOCOL',dict(frozen_utc=utc(),model='L1249 p29 A27, supplied readers, unknown card names and moves',binary=pin(G/'search'),cap_seconds=1200,workers=2,numerical_threads=1,pilot=specs,positive=positive,inputs=inputs,prefix_counts=fraction_counts(7,16),known=449,go='positive certificate AND at least 4/12 pilot certificates AND at least one in each language',restart_seeds='Same seeds as 1338; three independent initializations per reused plant; queue replaces each finished call immediately, maximum two workers',certificate='legal key; physical re-encryption of every message; inverse decoding and supplied-prefix agreement',fresh_stage='GO only; separately committed FREEZE before fresh generation',synthetic_only=True))
    dump('INPUT_SCOPE',dict(owned=['scripts/rg1346_common.py','scripts/rg1346_run.py','generated/rg1346/','results/rung716_1346_20261117/','notes/RUNG716_20261117.md','notes/IDEAS.md','notes/pending/','research map generated by scripts/build_research_map.py'],copied_only=read(R/'STAGE0.json')['copied'],forbidden_paths_accessed=False,Eye_access=False,other_clone_writes=False))
    checkpoint('freeze 7 sixteenths reused-plant pilot')

def pilot():
    protocol=read(R/'PROTOCOL.json')
    rows=run_rows() if (R/'RUNS.jsonl').exists() else []
    if not any(r['kind']=='positive' for r in rows):
        positives=batch([protocol['positive']],'positive_control')
        dump('POSITIVE',dict(status='PASS' if positives[0]['certified'] else 'STOP',rows=positives))
        checkpoint('positive control')
    assert read(R/'POSITIVE.json')['status']=='PASS', 'POSITIVE_CONTROL_FAILED_STOP'
    # Alternate languages in each pair, and checkpoint every pair.
    specs=protocol['pilot'];ordered=[]
    en=[s for s in specs if s['language']=='en'];fi=[s for s in specs if s['language']=='fi']
    for a,b in zip(en,fi):ordered.extend([a,b])
    done={r['tag'] for r in run_rows()}
    todo=[s for s in ordered if s['tag'] not in done]
    if todo:batch(todo,'pilot_twelve_restarts')
    rows=[r for r in run_rows() if r['kind']=='development']
    languages=[dict(language=lang,certified=sum(r['certified'] for r in rows if r['language']==lang),runs=6) for lang in ('en','fi')]
    k=sum(r['certified'] for r in rows);go=k>=4 and all(r['certified']>=1 for r in languages)
    dump('PILOT',dict(status='GO' if go else 'STOP',GO=go,languages=languages,pooled=dict(certified=k,runs=12,rate=k/12,wilson95=wilson(k,12)),rows=rows,awake_seconds=clock('stage1_after')))
    checkpoint('Stage 1 pilot '+('GO' if go else 'STOP'))

if __name__=='__main__': globals()[sys.argv[1]]()
