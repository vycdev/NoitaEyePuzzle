"""Frozen component diagnosis and independently replayed synthetic selections."""
from tw1299_child import *
import copy, urllib.request, urllib.parse
defs(ROOT/'scripts/tq1283_model.py',{'train','lm_score','source','Union'},globals())
defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},globals())
defs(ROOT/'scripts/td1292_audit.py',{'projection'},globals())

def native(args,timeout=120,binary='search_A'):
    clock('native_launch',solver=True);tick=time.monotonic();ch=subprocess.Popen([str(G/binary),*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    event('CHILDREN',dict(event='native_launch',pid=ch.pid,cap=timeout))
    try:
        out,err=ch.communicate(timeout=timeout);assert ch.returncode==0,(ch.returncode,err);return out
    finally:
        if ch.poll() is None:ch.kill();ch.communicate()
        event('CHILDREN',dict(event='native_reap',pid=ch.pid,returncode=ch.returncode,seconds=time.monotonic()-tick))

def setup():
    clock('stage0_before');old=read(ROOT/'results/tcdeck_1292_20261111/PROTOCOL.json')
    for v in old['pins']+old['inherited']['inherited']:assert pin(ROOT/v['path'])==v
    books=copy.deepcopy(read(ROOT/'results/tcdeck_1292_20261111/SOURCES.json')['books'])
    for i,b in enumerate(books):
        src=ROOT/b['body']['path'];assert pin(src)==b['body'];dst=G/'books'/f'pin{i}.txt';dst.write_bytes(src.read_bytes());b['body']=pin(dst)
    dump('SOURCES',dict(books=books));train()
    previous=read(ROOT/'results/tcdeck_1292_20261111/LM.json')
    for v,o in zip(read(R/'LM.json')['models'],previous['models']):
        assert v['native_table']['sha256']==o['native_table']['sha256']
        aa=np.load(ROOT/v['tables']['path']);bb=np.load(ROOT/o['tables']['path'])
        for k in aa.files:assert np.array_equal(aa[k],bb[k])
    for src,dst in [('scripts/tq1283_search.cpp','search_A'),('scripts/tw1299_search.cpp','search_BC')]:
        clock('compile_'+dst,solver=True);subprocess.run(['clang++','-O3','-std=c++17',src,'-o',str(G/dst)],check=True,timeout=120)
    shutil.copyfile(G/'search_A',G/'search')
    rows=[]
    for n in (59,83):
        for i in range(2):
            key,_=keygen(129900000+n*10+i,n);rng=random.Random(1299000+n*10+i);pt=[[rng.randrange(27) for _ in range(l)] for l in L]
            p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=pt,language='en')
            assert decrypt(p['ciphertext'],key,n)==pt and certificate(p,key,pt)
            e=evalkey(p,key,f'control_{n}_{i}');assert e['plaintext']==pt and abs(e['objective']-projection(p,key)['objective'])<1e-7
            rows.append(dict(p=n,index=i,characters=1027,roundtrip=True,native_score_replay=True))
    bad=copy.deepcopy(p);bad['ciphertext'][1][0]=(bad['ciphertext'][1][0]+1)%n;assert not certificate(bad,key,pt)
    tag='archived_en59';p=read(ROOT/'generated/td1292/inputs/p59_en_100.json');ans=read(ROOT/'generated/td1292/answers/p59_en_100.json');oldout=read(ROOT/'generated/td1292/outputs/p59_en_100.json')
    e=projection(p,oldout['key']);true=projection(p,ans['key'])
    assert abs(e['objective']-oldout['objective'])<1e-7 and e['plaintext']==oldout['plaintext']
    e2=evalkey(p,oldout['key'],'archived_score');assert abs(e2['objective']-oldout['objective'])<1e-7
    write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
    dump('STAGE0',dict(status='PASS',utc=utc(),controls=rows,reset_fault_rejected=True,archived_selected_objective=e['objective'],archived_true_objective=true['objective'],archived_names=sum(x==y for x,y in zip(oldout['key']['q'],ans['key']['q'])),archived_moves=sum(x==y for x,y in zip(oldout['key']['T'],ans['key']['T'])),archived_identity=sum(t==list(range(59)) for t in oldout['key']['T']),old_audit=pin(G/'td1292_read_only_audit.log'),pin_count=len(old['pins']+old['inherited']['inherited']),LM_arrays_and_binary_equal=True,pins=[pin(ROOT/s) for s in ('scripts/tq1283_search.cpp','scripts/tq1283_child.py','scripts/rx1254_soft.py','scripts/nh1266_soft.py','scripts/rd1256_solver.py')]))
    checkpoint('stage0')

def evalkey(p,key,tag):
    stem=G/'tmp'/('eval_'+tag);native_input(p,str(stem)+'.in');Path(str(stem)+'.warm').write_text(' '.join(map(str,key['q']+sum(key['T'],[]))))
    native([str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',0,1283,str(stem)+'.warm'],timeout=20)
    return parse(str(stem)+'.out')

def freeze():
    clock('stage1_freeze')
    dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),limit_seconds=LIMIT,call_seconds=CAP,workers=2,law='Unchanged1283/1292 L1249 A27, nine resets; 27 readers floor(p*j/27), 3*j at83; T0identity and729no-double rules',LM=pin(R/'LM.json'),source='Unchanged1283 source function and public1279 S3 copy projection with2 edits; unused source work per language, alias checked against current committed reservations',stage1=dict(cases=['archived_en59','fresh_en59','fresh_fi59'],A='Unchanged1292 smoother120s + exact legal rounding + native annealing, fresh cases only; archived A is replay only',B='Names fixed; pinned1254 fixed-name smoother120s/240 iterations;1292 exhaustive legal rounding;1292 annealer restricted to moves',C='Moves fixed;1292 exact Hungarian fitnames on supplied whole text, followed by names-only search if necessary; exits on complete replay',decision='Per plant: names if B pass/A fail/C fail; moves if C pass/B fail; coupled if B,C pass/A fail; unexplained otherwise when B fails. A pass is no observed wall. Campaign: choose a fix only if all failing-A plants have one same diagnosed label; any unexplained/mixed label stops after TCROUND comparison.',ambiguity='The prompt also says unexplained if B fails; interpreted as fallback after its more specific C-pass/B-fail moves clause, otherwise the moves branch is unreachable.',pass_rule='Legal key re-encrypts all9 supplied texts exactly; every name correct or certified same-ciphertext legal equivalent. Exact move-row equality diagnostic only.'),stage2=dict(only_one_fix=True,cases=3,seconds=CAP,pass_rule='all3 exact all-nine-message replay with names correct or legal ciphertext-equivalent',before_run='Chosen implementation and pass rule appended to this protocol before calls'),stage3=dict(condition='Stage2 all3pass',p=83,dev='2fresh plants/language and1shuffled-text null/language; need>=1pass per language and0legal null decodes',tracked='freeze then4fresh plants;>=3/4 required',time_rule='Do not launch when cap plus300s closeout cannot fit'),separation='Procedural only; child inputs contain only authorized fixed component/text, no seeds, books, or other answers',synthetic_only=True,owner_gate_credit=0,pins=[pin(ROOT/f'scripts/tw1299_{s}') for s in ('common.py','child.py','run.py','search.cpp')]))

def make_case(tag,n,lang,seed,book,shuffled=False):
    assert pin(ROOT/book['body']['path'])==book['body'];pt,draws=source((ROOT/book['body']['path']).read_text(),seed,shuffled)
    key,tries=keygen(seed+10**13,n);p=dict(n=n,a=27,readers=readers(n),ciphertext=encrypt(pt,key,n),crib=pt,language=lang)
    ans=dict(key=key,plaintext=pt,seed=seed,book=book['id'],draw_offsets=draws,rejection_attempts=tries,kind='shuffled' if shuffled else 'plant')
    assert certificate(p,key,pt);write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans)
    event('INPUTS',dict(tag=tag,input=pin(G/'inputs'/(tag+'.json')),answer=pin(G/'answers'/(tag+'.json')),book=book['id'],seed=seed))

def prepare_arm(case,arm):
    tag=case+'_'+arm;p=read(G/'inputs'/(case+'.json'));ans=read(G/'answers'/(case+'.json'));p['arm']=arm
    if arm=='B':p['fixed_q']=ans['key']['q']
    if arm=='C':p['fixed_T']=ans['key']['T']
    write(G/'inputs'/(tag+'.json'),p);return tag

def batch(tags):
    assert len(tags)<=2;children=[]
    for tag in tags:
        elapsed=clock('launch_'+tag,solver=True);assert LIMIT-elapsed>CAP+300,'TASK_LIMIT_CLOSEOUT_RESERVE'
        op=G/'outputs'/(tag+'.json');assert not op.exists();fd=op.with_suffix('.log').open('w');start=time.monotonic();env=os.environ.copy();env['TQ1283_STARTED_MONO']=str(start)
        ch=subprocess.Popen([PY,'-B','scripts/tw1299_child.py',str(G/'inputs'/(tag+'.json')),str(op),str(CAP)],stdout=fd,stderr=subprocess.STDOUT,env=env)
        children.append(dict(tag=tag,ch=ch,fd=fd,op=op,start=start));event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=CAP))
    try:
        while any(c['ch'].poll() is None for c in children):
            for c in children:
                if c['ch'].poll() is None and time.monotonic()-c['start']>CAP:
                    c['ch'].terminate()
                    try:c['ch'].wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        c['ch'].terminate()
                        try:c['ch'].wait(timeout=5)
                        except subprocess.TimeoutExpired:c['ch'].kill();c['ch'].wait()
                    c['cap_reason']='STRICT_INCLUSIVE_CAP'
            time.sleep(1)
        rows=[]
        for c in children:
            rc=c['ch'].wait();c['fd'].close();op=c['op']
            assert not rc and op.exists() and 'cap_reason' not in c,(c['tag'],rc,op.with_suffix('.log').read_text()[-4000:])
            row=dict(tag=c['tag'],pid=c['ch'].pid,returncode=rc,seconds=time.monotonic()-c['start'],output=pin(op),log=pin(op.with_suffix('.log')));rows.append(row);event('CHILDREN',dict(event='reap',**row))
    finally:
        for c in children:
            if c['ch'].poll() is None:c['ch'].terminate();c['ch'].wait(timeout=10)
            c['fd'].close()
    seal='SEAL_'+'_'.join(tags);dump(seal,dict(sealed_utc=utc(),rows=rows));return seal

def grade(tag,seal):
    s=next(x for x in read(R/(seal+'.json'))['rows'] if x['tag']==tag);op=G/'outputs'/(tag+'.json');assert pin(op)==s['output'];out=read(op);p=read(G/'inputs'/(tag+'.json'));case,arm=tag.rsplit('_',1);ans=read(G/'answers'/(case+'.json'));key=out['key']
    e=projection(p,key);t=projection(p,ans['key']);assert e['plaintext']==out['plaintext']
    for k in ('objective','lm'):assert abs(e[k]-out[k])<1e-7,(tag,k,e[k],out[k])
    cert=certificate(p,key,out['plaintext']);assert cert==out['certificate'];assert legal(key,p['n'])
    row=dict(tag=tag,case=case,arm=arm,p=p['n'],language=p['language'],certified=cert,success=cert,names_correct=sum(x==y for x,y in zip(key['q'],ans['key']['q'])),names_total=p['n'],move_rows_exact=sum(x==y for x,y in zip(key['T'],ans['key']['T'])),identity_count=sum(x==list(range(p['n'])) for x in key['T']),true_identity_count=sum(x==list(range(p['n'])) for x in ans['key']['T']),true_objective=t['objective'],selected_objective=e['objective'],true_LM=t['lm'],selected_LM=e['lm'],crib_hits=e['crib_hits'],reader_hits=e['reader_hits'],seconds=out['seconds'],proposals=out['proposals'],ciphertext_equivalence_certified=cert,all9_reencrypt=cert,seal=seal,selected_key=key)
    dump('GRADE_'+tag,dict(utc=utc(),row=row));return row

def stage1():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS';protocol=read(R/'PROTOCOL.json')
    for x in protocol['pins']:assert pin(ROOT/x['path'])==x
    for role in ('inputs','answers'):
        shutil.copyfile(G/role/'archived_en59.json',G/role/'archived2_en59.json')
    for lang in ('en','fi'):
        b=next(b for b in read(R/'RESERVATIONS.json')['books'] if b['language']==lang)
        make_case('fresh2_'+lang+'59',59,lang,1299000100000+(lang=='fi'),b)
    cases=['archived2_en59','fresh2_en59','fresh2_fi59'];tags=[]
    # Cheap exact name controls run first; all outputs still seal before grading.
    for arm in ('C','B','A'):
        for case in cases:
            if arm=='A' and case.startswith('archived'):continue
            tags.append(prepare_arm(case,arm))
    seals=[]
    # Avoid pairing the third cheap C with a1200s B: preserve worker utilization.
    for ts in (tags[:2],tags[2:3],tags[3:5],tags[5:7],tags[7:]):
        if ts:seals.append((ts,batch(ts)));checkpoint('stage1_batch_'+str(len(seals)))
    rows=[grade(tag,seal) for ts,seal in seals for tag in ts]
    old=read(R/'STAGE0.json');rows.append(dict(case=cases[0],arm='A',p=59,language='en',success=False,certified=False,names_correct=old['archived_names'],names_total=59,move_rows_exact=old['archived_moves'],identity_count=old['archived_identity'],true_objective=old['archived_true_objective'],selected_objective=old['archived_selected_objective'],seconds=1197.1,source='1292 archived selection, exact independent replay; no rerun'))
    labels={}
    for case in cases:
        d={r['arm']:r for r in rows if r['case']==case};a,b,c=[d[k]['success'] for k in 'ABC']
        labels[case]='no_observed_wall' if a else 'names' if b and not c else 'moves' if c and not b else 'coupled' if b and c else 'unexplained'
    failed={v for v in labels.values() if v!='no_observed_wall'}
    decision=next(iter(failed)) if len(failed)==1 else 'mixed' if failed else 'no_observed_wall'
    dump('STAGE1',dict(status='COMPLETE',utc=utc(),rows=rows,labels=labels,decision=decision,all_outputs_sealed_before_grading=True));checkpoint('stage1')
    print('STAGE1',decision,labels,flush=True)

if __name__=='__main__':
    if sys.argv[1]=='setup':setup()
    elif sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='stage1':stage1()
