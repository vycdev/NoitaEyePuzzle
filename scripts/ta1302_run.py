"""TCALT1302 synthetic naming/move basin measurements; owned files only."""
from ta1302_common import *
import copy
import concurrent.futures
import numpy as np
defs(ROOT/'scripts/tq1283_child.py', {'native_input','parse'}, globals())
defs(ROOT/'scripts/td1292_audit.py', {'projection'}, globals())
CASES=['archived2_en59','fresh2_en59','fresh2_fi59']
OLD=ROOT/'generated/tw1299'

def call(tag,cmd,cap,env=None):
    elapsed=clock('launch_'+tag,solver=True)
    assert LIMIT-elapsed>cap+180,'CLOSEOUT_RESERVE'
    log=G/'outputs'/(tag+'.log'); tick=time.monotonic()
    childenv=os.environ.copy();childenv.update(env or {})
    childenv['TQ1283_STARTED_MONO']=str(tick)
    with log.open('w') as fd:
        ch=subprocess.Popen(list(map(str,cmd)),stdout=fd,stderr=subprocess.STDOUT,env=childenv)
        event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=cap))
        try:
            ch.wait(timeout=cap)
        finally:
            if ch.poll() is None:ch.kill();ch.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=ch.pid,returncode=ch.returncode,seconds=time.monotonic()-tick))
    assert ch.returncode==0,(tag,ch.returncode,log.read_text()[-4000:])
    return dict(seconds=time.monotonic()-tick,log=pin(log))

def naming(p,T,tag):
    stem=G/'outputs'/tag;ip=stem.with_suffix('.native_input');op=stem.with_suffix('.native_output');warm=stem.with_suffix('.warm')
    native_input(p,ip);warm.write_text(' '.join(map(str,list(range(p['n']))+sum(T,[])))+'\n')
    meta=call(tag,[G/'names',ip,G/f'lm_{p["language"]}.bin',op,0,1283,warm],20,dict(TW1299_MODE='C',TA1302_NAMES_ONCE='1'))
    out=parse(op);assert out['key']['T']==T
    e=projection(p,out['key'])
    for k in ('objective','lm'):assert abs(e[k]-out[k])<1e-7
    for k in ('plaintext','reader_hits','crib_hits'):assert e[k]==out[k]
    out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=meta['seconds'])
    write(stem.with_suffix('.json'),out)
    dump('SEAL_'+tag,dict(utc=utc(),output=pin(stem.with_suffix('.json')),**meta))
    return out

def move_call(p,tag,cap=300):
    ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');write(ip,p)
    meta=call(tag,[PY,'-B','scripts/ta1302_tcround.py',ip,op,cap],cap)
    out=read(op);assert out['seconds']<=cap
    dump('SEAL_'+tag,dict(utc=utc(),output=pin(op),**meta))
    return out

def grade(p,key,answer):
    e=projection(p,key);cert=certificate(p,key,e['plaintext']);assert legal(key,p['n'])
    return dict(names_correct=sum(x==y for x,y in zip(key['q'],answer['key']['q'])),
                moves_correct=sum(x==y for x,y in zip(key['T'],answer['key']['T'])),
                certificate=cert,objective=e['objective'],reader_hits=e['reader_hits'],crib_hits=e['crib_hits'],selected_key=key)

def freeze():
    clock('stage0_before')
    assert not (R/'PROTOCOL.json').exists()
    paths=['scripts/ta1302_common.py','scripts/ta1302_run.py','scripts/ta1302_tcround.py','scripts/ta1302_search.cpp',
           'scripts/tw1299_search.cpp','scripts/tw1299_tcround.py','scripts/rd1256_solver.py','scripts/rx1254_soft.py',
           'scripts/tc1245_sat.py','scripts/tc1245_fold.py','scripts/tc1245_model.py']
    dump('PROTOCOL',dict(frozen_utc=utc(),start_utc=START.isoformat(),limit_seconds=LIMIT,workers=2,synthetic_only=True,
      law='Unchanged L1249/A27/nine resets, fixed T0; pinned1299 LM/certifier/source',cases=CASES,
      owned=['scripts/ta1302_*','generated/ta1302/','results/tcalt_1302_20261111/','notes/TCALT_20261111.md','notes/pending/step1302_IDEAS_ROWS.md'],
      input_allowlist=['AGENTS.md','notes/TCWALL_20261111.md','notes/TCROUND_20261110.md','notes/IDEAS.md','data/research-map.json',
         'scripts/ta1302_*','scripts/td1292_audit.py and its explicitly pinned imports','scripts/tw1299_* and their explicitly pinned imports',
         'results/tcwall_1299_20261111/*.json','results/tcwall_1299_20261111/INPUTS.jsonl',
         'results/tcdeck_1292_20261111/PROTOCOL.json and read-only audit inputs','generated/tw1299/inputs/'+','.join(CASES),
         'generated/tw1299/answers/'+','.join(CASES),'generated/tw1299/lm_{en,fi}.{npz,bin}',
         'generated/tw1299/outputs/fresh2_en59_C.json','generated/tw1299/outputs/tcround_fresh2_en59.json'],
      stage1=dict(naming_k=[2,5,10,20],moves_j=[5,15,30],seeds=2,seed_recipe='130200000 + case_index*10000 + side*1000 + error_level*10 + replicate; side0 names,side1 moves',
       move_cap_seconds=300,soft_seconds=120,soft_iterations=240,legal_top_r=8,beam=64,
       perturbation='Choose exactly k distinct non-T0 rows; replace by the corresponding legal row of an independently keygen-sampled key, rejecting equality. Choose j name sites and shuffle until all j differ.',
       contraction_rule='A half contracts at a level only if its mean output fraction correct exceeds its input fraction correct across all six probes AND separately for each of the three case means. Naming compares names/59 to (26-k)/26; moves compares (exact_rows-1)/26 to (59-j)/59. Severe eligibility: naming k20 OR moves j30 contracts. Milder eligibility: both halves contract at some k<=10 and j<=15, and each of the three stored arm-A final or warm keys reaches both associated error bounds. Otherwise stop; no Stage2/3.',
       normalization='T0 is fixed; exclude it from fractional move accuracy. Original move equality is diagnostic, while legal ciphertext-equivalent keys count as recovery.',
       replay='Every selected key receives independent push/pull replay and exact Python score recount. SAT key, if any, selected first; otherwise top-ranked rounded proposal is the selection. Also report best matching top-eight and beam proposal as diagnostics only.'),
      stage2='Only after Stage1 permits: separately freeze implementation/pass rule before any call; all3 dev pass required;2400s inclusive per case,600s arm-A start.',
      stage3='Only after3/3dev: four fresh59 then four fresh83, balanced EN/FI, with two nulls per size;>=3/4plants and0legalnulls at each size.',
      caveat='Reused supplied-text basin diagnostics; not blind recovery or owner gate credit.',pins=[pin(ROOT/p) for p in paths]))

def stage0():
    clock('stage0_checks')
    old=read(ROOT/'results/tcdeck_1292_20261111/PROTOCOL.json')
    pins=old['pins']+old['inherited']['inherited']
    for v in pins:assert pin(ROOT/v['path'])==v
    for v in read(ROOT/'results/tcwall_1299_20261111/TCROUND_COMPARISON_PROTOCOL.json')['pins']:assert pin(ROOT/v['path'])==v
    assert (ROOT/'scripts/ta1302_tcround.py').read_text().replace('from ta1302_common import *','from tw1299_common import *')==(ROOT/'scripts/tw1299_tcround.py').read_text()
    original=(ROOT/'scripts/tw1299_search.cpp').read_text();ours=(ROOT/'scripts/ta1302_search.cpp').read_text()
    addition='\n // TCALT: expose exactly one unchanged C-arm naming assignment.\n if(getenv("TA1302_NAMES_ONCE")){auto e=evaluate(current,true);save(argv[3],current,e,0,0,0,chrono::duration<double>(Clock::now()-start).count(),0);return 0;}'
    assert ours.replace(addition,'')==original
    audit=read(G/'td1292_audit.json');assert audit['status']=='PASS'
    for lang in ('en','fi'):
        for suffix in ('npz','bin'):
            src=OLD/f'lm_{lang}.{suffix}';dst=G/src.name;shutil.copyfile(src,dst)
            saved=next(x for x in read(ROOT/'results/tcwall_1299_20261111/LM.json')['models'] if x['language']==lang)
            assert pin(src)==saved['tables' if suffix=='npz' else 'native_table']
    call('compile_names',['clang++','-O3','-std=c++17','scripts/ta1302_search.cpp','-o',G/'names'],120)
    controls=[]
    for n in (59,83):
        key,_=keygen(13020000+n,n);rng=random.Random(130200+n)
        pt=[[rng.randrange(27) for _ in range(l)] for l in L]
        p=dict(n=n,a=27,readers=readers(n),crib=pt,ciphertext=encrypt(pt,key,n),language='en')
        assert certificate(p,key,pt)
        named=naming(p,key['T'],'control_names'+str(n));assert named['certificate'] and named['key']==key
        m=move_call(dict(p,fixed_q=key['q'],fixed_actions={str(j):t for j,t in enumerate(key['T'])}),'control_moves'+str(n),30)
        got=m['keys'][0];assert certificate(p,dict(q=inverse(got['q']),T=got['T']),pt)
        controls.append(dict(n=n,characters=1027,names_roundtrip=True,TCROUND_roundtrip=True,objective=named['objective']))
    p=read(OLD/'inputs/fresh2_en59_C.json');out=read(OLD/'outputs/fresh2_en59_C.json')
    selected=next(x for x in read(ROOT/'results/tcwall_1299_20261111/SELECTIONS.json')['rows'] if x['tag']=='fresh2_en59_C')
    assert pin(OLD/'outputs/fresh2_en59_C.json')==selected['output']
    replay=naming(p,p['fixed_T'],'replay_fresh_EN_C');assert replay['key']==out['key']
    for k in ('objective','lm'):assert abs(replay[k]-out[k])<1e-7
    comp=read(ROOT/'results/tcwall_1299_20261111/TCROUND_COMPARISON.json')['rows'][0]
    p=read(OLD/'inputs/fresh2_en59.json');e=projection(p,comp['selected_key'])
    assert certificate(p,comp['selected_key'],e['plaintext']) and abs(e['objective']-comp['selected_objective'])<1e-7
    raw=read(OLD/'outputs/tcround_fresh2_en59.json');assert raw['keys'][0]['T']==comp['selected_key']['T']
    assert inverse(raw['keys'][0]['q'])==comp['selected_key']['q']
    dump('STAGE0',dict(status='PASS',utc=utc(),pins_checked=len(pins),unchanged_C_function=True,unchanged_TCROUND_adapter=True,read_only_audit=pin(G/'td1292_audit.json'),controls=controls,
      fresh_EN_C_objective=replay['objective'],TCROUND_objective=e['objective'],exact_score_replays=True))
    checkpoint('stage0')

def make_probes():
    clock('stage1_prepare')
    for v in read(R/'PROTOCOL.json')['pins']:assert pin(ROOT/v['path'])==v
    probes=[]
    for ci,case in enumerate(CASES):
        p=read(OLD/'inputs'/(case+'.json'));answer=read(OLD/'answers'/(case+'.json'))
        write(G/'inputs'/(case+'.json'),p);write(G/'answers'/(case+'.json'),answer)
        for side,levels in [(0,[2,5,10,20]),(1,[5,15,30])]:
            for level in levels:
                for rep in range(2):
                    seed=130200000+ci*10000+side*1000+level*10+rep;rng=random.Random(seed)
                    tag=f'{case}_{"names" if side==0 else "moves"}_{level}_{rep}'
                    if side==0:
                        T=copy.deepcopy(answer['key']['T']);sites=rng.sample(range(1,27),level);replacement,_=keygen(seed+10**13,59)
                        for j in sites:
                            while replacement['T'][j]==T[j]:replacement,_=keygen(rng.randrange(10**15),59)
                            T[j]=replacement['T'][j]
                        assert sum(x!=y for x,y in zip(T,answer['key']['T']))==level
                        packet=dict(p,fixed_T=T)
                    else:
                        q=answer['key']['q'][:];sites=rng.sample(range(59),level);values=[q[j] for j in sites];shuffled=values[:]
                        while any(x==y for x,y in zip(shuffled,values)):rng.shuffle(shuffled)
                        for j,v in zip(sites,shuffled):q[j]=v
                        assert sum(x!=y for x,y in zip(q,answer['key']['q']))==level
                        packet=dict(p,fixed_q=q)
                    write(G/'inputs'/(tag+'.json'),packet)
                    probes.append(dict(tag=tag,case=case,side=side,level=level,replicate=rep,seed=seed,sites=sites,input=pin(G/'inputs'/(tag+'.json'))))
    dump('PROBES',dict(utc=utc(),rows=probes));return probes

def run_probe(rec):
    tag=rec['tag'];p=read(G/'inputs'/(tag+'.json'))
    if rec['side']==0:
        out=naming(p,p['fixed_T'],tag);key=out['key'];extra=dict(seconds=out['seconds'],status='ASSIGNED')
    else:
        out=move_call(p,tag);key=dict(q=p['fixed_q'],T=out['rounding']['best_T'])
        if out['keys']:key=dict(q=inverse(out['keys'][0]['q']),T=out['keys'][0]['T'])
        extra=dict(seconds=out['seconds'],status=out['status'],reason=out['reason'],soft_seconds=out['soft']['seconds'],soft_iterations=out['soft']['iterations'])
    answer=read(G/'answers'/(rec['case']+'.json'));row=dict(**rec,**extra,**grade(p,key,answer))
    if rec['side']==0:
        row.update(input_fraction=(26-rec['level'])/26,output_fraction=row['names_correct']/59)
    else:
        row.update(input_fraction=(59-rec['level'])/59,output_fraction=(row['moves_correct']-1)/26)
        choices=out['rounding']['top_choices'];T=answer['key']['T']
        row['top8_original_move_covered']=sum(any(c['row']==T[int(j)] for c in cs) for j,cs in choices.items())
    row['fraction_gain']=row['output_fraction']-row['input_fraction']
    dump('GRADE_'+tag,dict(graded_utc=utc(),row=row));return row

def decision(rows):
    levels=[]
    for side,ls in [(0,[2,5,10,20]),(1,[5,15,30])]:
        for level in ls:
            rr=[r for r in rows if r['side']==side and r['level']==level]
            means={case:sum(r['fraction_gain'] for r in rr if r['case']==case)/2 for case in CASES}
            gain=sum(r['fraction_gain'] for r in rr)/len(rr)
            levels.append(dict(side=side,level=level,mean_input_fraction=rr[0]['input_fraction'],mean_output_fraction=sum(r['output_fraction'] for r in rr)/len(rr),gain=gain,case_gains=means,contracts=gain>0 and all(g>0 for g in means.values()),counts=[r['names_correct'] if side==0 else r['moves_correct'] for r in rr]))
    severe=any(r['contracts'] for r in levels if (r['side'],r['level']) in ((0,20),(1,30)))
    starts=[]
    for case in CASES:
        a=read(G/'answers'/(case+'.json'))
        oldrow=next(r for r in read(ROOT/'results/tcwall_1299_20261111/STAGE1.json')['rows'] if r['case']==case and r['arm']=='A')
        keys=[dict(names_errors=59-oldrow['names_correct'],move_errors=27-oldrow['move_rows_exact'],source='arm_A_final')]
        path=OLD/'outputs'/(case+'_A.warm')
        if path.exists():
            vals=list(map(int,path.read_text().split()));key=dict(q=vals[:59],T=[vals[59+j*59:59+(j+1)*59] for j in range(27)])
            keys.append(dict(names_errors=sum(x!=y for x,y in zip(key['q'],a['key']['q'])),move_errors=sum(x!=y for x,y in zip(key['T'],a['key']['T'])),source='arm_A_warm'))
        starts.append(dict(case=case,keys=keys))
    mild=[]
    for n in levels:
        for m in levels:
            if n['side']==0 and n['level']<=10 and n['contracts'] and m['side']==1 and m['level']<=15 and m['contracts']:
                reaches=all(any(k['move_errors']<=n['level'] and k['names_errors']<=m['level'] for k in s['keys']) for s in starts)
                mild.append(dict(k=n['level'],j=m['level'],all_starts_reach=reaches))
    return dict(utc=utc(),status='COMPLETE',levels=levels,arm_A_starts=starts,severe_pass=severe,mild_pairs=mild,allows_stage2=severe or any(p['all_starts_reach'] for p in mild),rows=rows)

def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before');probes=make_probes();rows=[]
    # Two single-thread numerical children maximum; coordinator only waits.
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        futures={pool.submit(run_probe,rec):rec for rec in probes}
        for future in concurrent.futures.as_completed(futures):
            row=future.result();rows.append(row)
            dump('STAGE1_PROGRESS',dict(utc=utc(),completed=len(rows),total=len(probes),rows=rows))
            print('PROBE',row['tag'],row['names_correct'],row['moves_correct'],row['status'],round(row['seconds'],2),flush=True)
    rows.sort(key=lambda r:r['tag']);result=decision(rows);dump('STAGE1',result);checkpoint('stage1')
    print('STAGE1_ALLOWS_STAGE2',result['allows_stage2'],flush=True)

if __name__=='__main__':
    background()
    if sys.argv[1]=='freeze':freeze()
    elif sys.argv[1]=='stage0':stage0()
    elif sys.argv[1]=='stage1':stage1()
