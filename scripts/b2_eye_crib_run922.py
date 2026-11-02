"""Step922: one frozen B2 menu run; only task-owned writes, one native thread.

The pinned step921 Native.search implementation is executed unchanged. Only its
output/build directory and bookkeeping hooks are rebound to this task's paths.
No raw Eye access occurs before stage0.json certifies all freeze checks/replays.
"""
import os, sys, json, time, hashlib, datetime, random, math, collections, types
import itertools, ctypes as C, subprocess
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'results/b2_eye_crib_run_20261102'; G = R/'generated'
OLD = ROOT/'results/b2_eye_crib_20261102'
START = datetime.datetime.fromisoformat('2026-11-02T17:16:57+00:00')
for n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS',
          'MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[n] = '1'
for p in [R,G,G/'tmp',G/'cache']: p.mkdir(exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')

def read(p): return json.loads(Path(p).read_text())
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x): return hashlib.sha256(canon(x).encode()).hexdigest()
def write(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
def load(name,p):
    m=types.ModuleType(name);m.__file__=str(p);sys.modules[name]=m
    exec(compile(Path(p).read_bytes(),str(p),'exec'),m.__dict__);return m
def checkpoint(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
    assert elapsed<10800,'3H_AWAKE_CAP'
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,**kw)
    with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(row)+'\n')
    print(canon(row),flush=True)
def used():
    return sum(json.loads(s)['seconds'] for s in (R/'MACHINE.jsonl').read_text().splitlines()) if (R/'MACHINE.jsonl').exists() else 0.
def charge(stage,seconds):
    total=used()+seconds;assert total<=2700,'45_MACHINE_MIN_CAP'
    with (R/'MACHINE.jsonl').open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=total))+'\n')
def committed(p):
    rel=str(p.relative_to(ROOT));assert p.read_bytes()==subprocess.check_output(['git','show','2d71de3d:'+rel]),('COMMITTED_921',rel)
def menu_path():return OLD/'MENU.json' if (OLD/'MENU.json').exists() else G/'MENU.json'
def rebuild_menu():
    z=read(OLD/'MENU_COMPACT.json');rows={};kinds=['sentence','paragraph','chapter','letter']
    for a,entries in z['alphabets'].items():
        abc='abcdefghijklmnopqrstuvwxyz'+('äöå' if a=='30' else '')+' ';out=[]
        for i,(text,refs) in enumerate(entries):
            pp=[]
            for p in refs:
                if p[0]=='T':v=dict(kind='template',template=p[1])
                elif p[0]=='F':v=dict(kind='well_known_formula',index=p[1],phrase=p[2],source=z['formula_source'])
                else:v=dict(kind='public_opening',book=p[1],raw_offset=p[2],kinds=sorted(k for j,k in enumerate(kinds) if p[3]&(1<<j)),frequency=p[4])
                pp.append(v)
            out.append(dict(crib=text,provenance=pp,index=i,symbols=[abc.index(c) for c in text]))
        rows[a]=out
    obj={k:z[k] for k in ['statistics','templates','personas','proposed','kept','new_kept','dropped']}
    obj.update(step=921,alphabets=rows);write(G/'MENU.json',obj)
    assert sha(G/'MENU.json')==z['full_menu_sha256']
def verify():
    freeze=read(OLD/'EYE_FREEZE.json');committed(OLD/'EYE_FREEZE.json')
    if not menu_path().exists():rebuild_menu()
    checks=[]
    for p,h in {**freeze['files'],**freeze['reference_texts']}.items():
        q=menu_path() if p=='results/b2_eye_crib_20261102/MENU.json' else ROOT/p
        actual=sha(q);assert actual==h,('FREEZE_PIN',p,actual,h)
        checks.append(dict(path=p,sha256=actual))
    for row in read(OLD/'PINS.json')['files']:
        p=ROOT/row['path'];assert sha(p)==row['sha256'] and p.stat().st_size==row['bytes'],('PIN',row['path'])
        checks.append(row)
    for name in ['CONTROL_INPUTS.json','CONTROL_SEAL.json','CONTROLS.json','MENU_COMPACT.json','REJECTION_STAGES.json']:
        committed(OLD/name);checks.append(dict(path=str((OLD/name).relative_to(ROOT)),sha256=sha(OLD/name)))
    return checks
def common():
    m=load('common921_for922',ROOT/'scripts/b2_eye_crib_common.py')
    m.R=R;m.G=G;m.START=START;m.checkpoint=checkpoint;m.charge=lambda stage,s,**kw:charge(stage,s);m.used=used
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'))
    return m
def native():return common().Native()
FIELDS=['labels','label_stats','expected_words','tested_words','capped','count','hits','shared_count']

PROTOCOL='''# PROTOCOL922 — frozen before the first Eye read

Owner/orchestrator step922; start2026-11-02T17:16:57Z. Three hours awake,
45 machine minutes including builds/replays/checks and a120-second administration
reserve; one computing worker/thread, never more than two processes. All writes
in step922 paths. No916/918/920 outputs or long-job clone. Only exact pinned
917 readability source/specification may be read, never its scientific outputs.

Stage0 must hash every EYE_FREEZE file/reference and PINS file, rebuild unchanged
919 search/check and904 source/discoverer, and replay one921 true plant per
alphabet and one921 diagnostic null. Deterministic fields must match sealed921
outputs; both plants require exact keys/texts,1027 characters and full physical898
re-encryption. Any mismatch is BUILD_BLOCKED; no Eye access.

Stage1 may read data/derived/messages.json ONCE, after stage0 passes, only for
null conditioning. Its file SHA must equal repeat_map_20261029/EYE_REPEAT_MAP.json
ciphertext_sha256. Save a task-local packet from this single read. Ordered nine
bodies and header removal follow committed metadata, no interpretation fitting.
Call unchanged nulls904.output759/native null759 with the ordered Eye parent,
seeds922000000+100*A+i, i0..3, A27/30. Key field is null (unused kernel metadata).
Certify all nine lengths/histograms, fixed opening values, all36 exact opening
tree/fork relations, original discovered isomorph blocks under the kernel's
common label permutation, fixed boundary cells and no adjacent doubles. For
redraw r1..3 use base+r, record every attempt; after four failures FAILED_CONTROL.

Stage2: for each of four nulls per alphabet independently sample256 menu indices
using random.Random(922030000+100*A+i). Frozen MENU order/symbols/provenance are
unchanged. Search exhaustive OPEN_6 once; OPEN_SHARED_6 is exact filtering of
complete full-decryption outputs as921/919, bodies0/1/2. All eight null packets
must give zero keys and zero caps in both shapes. Otherwise FAILED_CONTROL and
no Eye search. Positive/fault921 controls stand, no repeats beyond stage0.

Stage3: one execution, every4096 entry in frozen order per alphabet, A27 then30;
unchanged921 Native.search and hash-pinned919 native code; no offset mode, score,
pruning, menu edits or second run.120 seconds per entry including label search.
Capped entries are unresolved, never zero. Budget exhaustion is INCOMPLETE with
attempted/resolved/unrun fractions per alphabet/shape. Preserve every emitted key
and full nine-body decryption, exact physical898 re-encryption, other-body opening
checks and associated template fixed-field/equality/fork checks. A27 complete
candidates use pinned v3 cc686780... final acceptance only; Finnish word hits are
report-only against complete null decryptions. Empty candidate populations are
reported empty, without manufactured partial plaintext or scores.

Rejection stages are exactly921's recorded fields:zero_route_labels=0 (empty
initial four-emission route/affine survivor list), keyword_stage=1 (one or more
labels, full-key search), admitted=2 if any full legal key; capped/unrun omitted
from comparative tests and preclude a complete-menu claim. label_stats, labels,
expected_words/tested_words/count/shared_count remain available for every row.
These are search stages, not per-character rejection depths. OPEN_SHARED is a
filter of OPEN_6 and shares its early-stage measurement; no independent evidence.

B2_UNFIT is available only for a complete run: one-sided scipy.stats.mannwhitneyu
(alternative='less',method='asymptotic',use_continuity=True; ties included) compares
each alphabet's4096 Eye stages with each null's256 stages. Needs p<.001 for ALL
eight comparisons, AND each of921's two true B2 control plants per alphabet,
using its255 wrong-menu entries (excluding truth/fault), must yield p>.05 against
EVERY same-alphabet null. If plants also shift earlier, B2_UNFIT is unavailable;
report only. No threshold or test change after Eye read.

Stage4 independently checker898-reencrypts every admitted key and recounts every
row/count/coverage. Hash-pinned check919.cpp independently rebuilds warmup labels
on64 random resolved Eye-zero entries per alphabet (seed922050000+A). For nonempty
labels independently enumerate every stable-order keyword and use checker898's
physical decoder and exact crib check; zero-label entries have an empty full-key
search domain, so independent warmup re-search is exhaustive. Record coverage.

Labels: EYE_MENU_EMPTY iff all entries resolved and no keys in both alphabets and
shapes, settling B2 only with this finite menu's openings. EYE_CANDIDATE iff any
exactly re-encrypting key; quote all plaintext, v3 and template results, never
call solved. B2_UNFIT only by the frozen test above. FAILED_CONTROL, BUILD_BLOCKED,
INCOMPLETE as stated; report empty cases. Owner98%+proven-equivalence rule unchanged.
'''

def stage0():
    checkpoint('stage0_before');t=time.monotonic();checks=verify()
    c=common();builds=[]
    for src,dst in [(c.OLD/'search919.cpp','search921.dylib'),(c.OLD/'check919.cpp','check921.dylib'),(c.D/'source759_904.cpp','source921.dylib'),(c.D/'detect759_904.cpp','detect759.dylib')]:
        subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(G/dst)],check=True)
        builds.append(dict(source=str(src.relative_to(ROOT)),source_sha256=sha(src),binary=dst,binary_sha256=sha(G/dst)))
    n=c.Native();inputs=read(OLD/'CONTROL_INPUTS.json');seal=read(OLD/'CONTROL_SEAL.json');replays=[]
    for case in ['plant_27_0','plant_30_0','null_27_0']:
        row=next(v for v in inputs['rows'] if v['case']==case);sr=next(v for v in seal['outputs'] if v['case']==case)
        ip=OLD/f'generated/control_inputs/{case}.json';op=OLD/f'generated/control_outputs/{case}.jsonl'
        assert sha(ip)==row['input_sha256'] and sha(op)==sr['output_sha256']
        q=read(ip);prior=[json.loads(s) for s in op.read_text().splitlines()]
        ix=next(i for i,h in enumerate(q['searches']) if h['id']=='inserted_true') if row['kind']=='PLANT' else 0
        h=q['searches'][ix];actual=n.search(q['ciphertext'],q['A'],h['crib'])
        for k in FIELDS:assert actual[k]==prior[ix][k],('REPLAY',case,k)
        if row['kind']=='PLANT':
            ap=OLD/f'generated/control_answers/{case}.json';assert sha(ap)==row['answer_sha256'];ans=read(ap)
            assert actual['count']==1 and not actual['capped'] and actual['hits'][0]['key']==ans['key'] and actual['hits'][0]['plaintext']==ans['plaintext']
            assert c.PH.physical(ans['plaintext'],ans['key'])==q['ciphertext']
            assert c.PH.physical(q['ciphertext'],ans['key'],True)==ans['plaintext']
        else:assert actual['count']==0 and not actual['capped']
        replays.append(dict(case=case,A=q['A'],count=actual['count'],capped=actual['capped'],characters=1027 if row['kind']=='PLANT' else 0,deterministic_fields_equal=True,full_reencryption=row['kind']=='PLANT',seconds=actual['seconds'],tested_words=actual['tested_words']))
    (R/'PROTOCOL922.md').write_text(PROTOCOL)
    write(R/'STAGE0.json',dict(passed=True,pins=checks,builds=builds,replays=replays,freeze_sha256=sha(OLD/'EYE_FREEZE.json'),protocol_sha256=sha(R/'PROTOCOL922.md'),raw_eye_reads=0))
    charge('stage0_verify_build_replay',time.monotonic()-t);checkpoint('stage0_complete',passed=True,raw_eye_reads=0)

def stage1():
    checkpoint('stage1_before');t=time.monotonic();s0=read(R/'STAGE0.json');assert s0['passed']
    assert sha(R/'PROTOCOL922.md')==s0['protocol_sha256'];verify()
    assert not (G/'EYE_INPUT.json').exists(),'NO_SECOND_EYE_READ'
    # This is the only read of the committed Eye ciphertext in this experiment.
    raw=(ROOT/'data/derived/messages.json').read_bytes();rawsha=hashlib.sha256(raw).hexdigest()
    reference=read(ROOT/'results/repeat_map_20261029/EYE_REPEAT_MAP.json')
    assert rawsha==reference['ciphertext_sha256'],'EYE_SHA_MISMATCH'
    names=reference['names'];data=json.loads(raw)['messages'];cipher=[data[n]['values'][1:] for n in names]
    c=common();assert [len(b) for b in cipher]==c.L
    assert all(isinstance(x,int) and 0<=x<83 for b in cipher for x in b)
    for i,j,f in c.TREE:assert cipher[i][:f]==cipher[j][:f] and cipher[i][f]!=cipher[j][f]
    write(G/'EYE_INPUT.json',dict(names=names,ciphertext=cipher,source_sha256=rawsha,indexing='original c1 onward; drop c0'))
    f=c.filler();kernel=c.kernel(f);flat=c.arr(sum(cipher,[]));cap=128
    while True:
        hs=(kernel.Hit*cap)();nh=kernel.D.discover881(c.ptr(flat),hs,cap)
        if nh>=0:break
        cap=max(cap*2,-nh)
    blocks=[{k:getattr(h,k) for k in ['i','j','s','t','u','v','d','n','rich','literal']} for h in hs[:nh]]
    rows=[];attempts=[]
    for A in [27,30]:
        for i in range(4):
            base=922000000+100*A+i;ok=False
            for redraw in range(4):
                seed=base+redraw
                try:
                    q=kernel.output759(dict(A=A,key=None,ciphertext=cipher),seed);out=q['ciphertext'];perm=q['receipt']['permutation']
                    assert sorted(perm)==list(range(83)) and q['receipt']['hits']==nh
                    assert [len(b) for b in out]==c.L
                    for b in range(9):
                        assert collections.Counter(out[b])==collections.Counter(cipher[b])
                        assert all(x!=y for x,y in zip(out[b],out[b][1:]))
                        for j in range(c.L[b]):
                            pos=c.OFF[b]+j
                            if q['fixed'][pos]:assert out[b][j]==cipher[b][j]
                            elif q['mask'][pos]:assert out[b][j]==perm[cipher[b][j]]
                    for bi,bj,n in c.TREE:assert out[bi][:n]==out[bj][:n] and out[bi][n]!=out[bj][n]
                    # Every original discovered block, even when overlapping,
                    # retains the exact conjugated bijection and all positions.
                    for h in hs[:nh]:
                        mapping={};inv={}
                        for j in range(h.n):
                            x,y=out[h.i][h.s+j],out[h.j][h.u+j]
                            assert x==perm[cipher[h.i][h.s+j]] and y==perm[cipher[h.j][h.u+j]]
                            assert mapping.get(x,y)==y and inv.get(y,x)==x;mapping[x]=y;inv[y]=x
                        assert len(mapping)==h.n-h.rich
                    case=f'null_{A}_{i}';write(G/(case+'.json'),q)
                    rows.append(dict(case=case,A=A,index=i,seed=seed,redraws=redraw,sha256=sha(G/(case+'.json')),ciphertext_sha256=digest(out),lengths=c.L,histograms_equal=True,fixed_openings_equal=True,opening_tree_relations=36,isomorph_blocks_preserved=nh,mask_positions=sum(q['mask']),fixed_positions=sum(q['fixed']),no_adjacent_doubles=True,permutation=perm,kernel_receipt=q['receipt']['info']))
                    attempts.append(dict(A=A,index=i,seed=seed,redraw=redraw,passed=True));ok=True;break
                except Exception as e:
                    attempts.append(dict(A=A,index=i,seed=seed,redraw=redraw,passed=False,error=repr(e)))
            if not ok:
                write(R/'NULL_CERTIFICATION.json',dict(passed=False,rows=rows,attempts=attempts));raise RuntimeError('FAILED_CONTROL: null certification')
    write(R/'NULL_CERTIFICATION.json',dict(passed=True,eye_sha256=rawsha,reference_sha_match=True,original_eye_reads=1,ordered_names=names,body_lengths=c.L,opening_tree=c.TREE,eye_histograms=[dict(sorted(collections.Counter(b).items())) for b in cipher],blocks=blocks,discovered_blocks=nh,rows=rows,attempts=attempts,protocol_sha256=sha(R/'PROTOCOL922.md'),runner_sha256=sha(Path(__file__)),eye_input_sha256=sha(G/'EYE_INPUT.json')))
    charge('stage1_literal_eye_nulls',time.monotonic()-t);checkpoint('stage1_complete',passed=True,eye_sha256=rawsha,nulls=len(rows),blocks=nh)

def stage_of(s):return 2 if s['count'] else 1 if s['labels'] else 0
def stage_counts(rows):
    return dict(entries=len(rows),zero_route_labels=sum(not s['labels'] for s in rows),keyword_stage=sum(bool(s['labels']) for s in rows),admitted=sum(s['count']>0 for s in rows),caps=sum(s['capped'] for s in rows),median_warmup_labels=float(__import__('numpy').median([len(s['labels']) for s in rows])) if rows else None,median_words=float(__import__('numpy').median([s['tested_words'] for s in rows])) if rows else None)
def rows_at(p):return [json.loads(s) for s in Path(p).read_text().splitlines()]
def new_output(path):return Path(path).open('x')
def runrow(n,cipher,A,e):return dict(menu_index=e['index'],literal=e['crib'],crib=e['symbols'],**n.search(cipher,A,e['symbols'],cap=120.))

def stage2():
    checkpoint('stage2_before');t=time.monotonic();cert=read(R/'NULL_CERTIFICATION.json');assert cert['passed'];verify()
    assert sha(R/'PROTOCOL922.md')==cert['protocol_sha256'];menu=read(menu_path());n=native();packets=[];passed=True
    for nr in cert['rows']:
        A=nr['A'];case=nr['case'];ip=G/(case+'.json');assert sha(ip)==nr['sha256'];q=read(ip)
        seed=922030000+100*A+nr['index'];indices=random.Random(seed).sample(range(4096),256);entries=menu['alphabets'][str(A)];op=G/(case+'_search.jsonl');out=[]
        with new_output(op) as f:
            for j in indices:
                assert used()+time.monotonic()-t<2400,'MACHINE_RESERVE'
                s=runrow(n,q['ciphertext'],A,entries[j]);f.write(canon(s)+'\n');out.append(s)
        stats=stage_counts(out);good=all(not s['capped'] and s['count']==0 and s['shared_count']==0 for s in out);passed &= good
        packets.append(dict(case=case,A=A,subsample_seed=seed,menu_indices=indices,output_sha256=sha(op),passed=good,OPEN_6=dict(entries=256,keys=sum(s['count'] for s in out),caps=stats['caps']),OPEN_SHARED_6=dict(entries=256,keys=sum(s['shared_count'] for s in out),caps=stats['caps']),rejection_stages=stats))
        print(canon(dict(null=case,passed=good,stages=stats)),flush=True)
        write(R/'CONTROL_PROGRESS.json',dict(packets=packets,completed=False))
    write(R/'CONTROLS.json',dict(passed=passed,packets=packets,all_outputs_sealed=True,freeze_sha256=sha(OLD/'EYE_FREEZE.json'),protocol_sha256=sha(R/'PROTOCOL922.md'),stand_on_pinned921_positives=read(OLD/'CONTROLS.json')['alphabets']))
    charge('stage2_menu_size_null_controls',time.monotonic()-t);checkpoint('stage2_complete',passed=passed,rows=2048)
    assert passed,'FAILED_CONTROL: matched nulls'

def summarize_eye(out):
    result={}
    for mode,key in [('OPEN_6','count'),('OPEN_SHARED_6','shared_count')]:
        resolved=sum(not s['capped'] for s in out);keys=sum(s[key] for s in out)
        result[mode]=dict(M=4096,attempted=len(out),resolved=resolved,capped=sum(s['capped'] for s in out),unrun=4096-len(out),resolved_fraction=resolved/4096,admitted_keys=keys,entries_with_keys=sum(s[key]>0 for s in out))
    result['rejection_stages']=stage_counts(out);return result

def stage3():
    checkpoint('stage3_before');t=time.monotonic();controls=read(R/'CONTROLS.json');assert controls['passed'];verify()
    assert controls['protocol_sha256']==sha(R/'PROTOCOL922.md');cert=read(R/'NULL_CERTIFICATION.json')
    assert sha(G/'EYE_INPUT.json')==cert['eye_input_sha256'];q=read(G/'EYE_INPUT.json');menu=read(menu_path());n=native();summary={};stop=False
    assert not (R/'EYE_RUN_STARTED.json').exists(),'SINGLE_FROZEN_EYE_RUN_ONLY'
    write(R/'EYE_RUN_STARTED.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),protocol_sha256=sha(R/'PROTOCOL922.md'),menu_sha256=sha(menu_path()),original_eye_reads=1))
    for A in [27,30]:
        op=G/f'eye_{A}.jsonl';out=[]
        with new_output(op) as f:
            for e in menu['alphabets'][str(A)]:
                if stop or used()+time.monotonic()-t>2400 or (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()>10300:
                    stop=True;break
                s=runrow(n,q['ciphertext'],A,e);f.write(canon(s)+'\n');out.append(s)
                if s['count']:print(canon(dict(EYE_CANDIDATE=True,A=A,menu_index=e['index'],hits=s['hits'])),flush=True)
                if len(out)%256==0:
                    f.flush();print(canon(dict(eye_A=A,entries=len(out),keys=sum(r['count'] for r in out),caps=sum(r['capped'] for r in out),elapsed_seconds=time.monotonic()-t)),flush=True)
        summary[str(A)]=dict(output_sha256=sha(op),**summarize_eye(out));write(R/'EYE_PROGRESS.json',dict(alphabets=summary,complete=False))
    write(R/'EYE_SEAL.json',dict(alphabets=summary,all_outputs_sealed=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),budget_stop=stop))
    charge('stage3_single_frozen_eye_run',time.monotonic()-t);checkpoint('stage3_complete',budget_stop=stop,alphabets=summary)

def comparisons():
    # Reuse sealed921 wrong-entry control outputs; never re-run their searches.
    from scipy.stats import mannwhitneyu
    eye=read(R/'EYE_SEAL.json');control=read(R/'CONTROLS.json');oldseal=read(OLD/'CONTROL_SEAL.json');oldinputs=read(OLD/'CONTROL_INPUTS.json');results={};eligible=True
    for A in [27,30]:
        erows=rows_at(G/f'eye_{A}.jsonl');estages=[stage_of(s) for s in erows if not s['capped']];plantrows=[]
        for i in range(2):
            case=f'plant_{A}_{i}';ref=next(v for v in oldseal['outputs'] if v['case']==case);op=OLD/f'generated/control_outputs/{case}.jsonl'
            assert sha(op)==ref['output_sha256'];rr=[s for s in rows_at(op) if s['id'].startswith('menu')];assert len(rr)==255 and all(not s['capped'] for s in rr)
            plantrows.append((case,rr))
        pairs=[];plants=[]
        for p in control['packets']:
            if p['A']!=A:continue
            op=G/(p['case']+'_search.jsonl');assert sha(op)==p['output_sha256'];nr=rows_at(op);ns=[stage_of(s) for s in nr];assert len(ns)==256
            def test(xs):
                u=mannwhitneyu(xs,ns,alternative='less',method='asymptotic',use_continuity=True)
                return dict(U=float(u.statistic),p=float(u.pvalue))
            e=test(estages) if estages else None
            pairs.append(dict(null=p['case'],eye=e,null_stages=stage_counts(nr)))
            if e is None or not e['p']<.001:eligible=False
            for case,rr in plantrows:
                v=test([stage_of(s) for s in rr]);plants.append(dict(plant=case,null=p['case'],stages=stage_counts(rr),**v))
                if not v['p']>.05:eligible=False
        complete=len(estages)==4096
        eligible &= complete
        results[str(A)]=dict(complete=complete,eye_stages=stage_counts(erows),eye_null_comparisons=pairs,plant_null_comparisons=plants)
    write(R/'REJECTION_STAGES.json',dict(alphabets=results,B2_UNFIT=bool(eligible),test='one-sided Mann-Whitney eye/plant earlier; asymptotic, continuity correction, ties',rule='Eye p<.001 against all four nulls in BOTH alphabets; each of two plants/A wrong255 p>.05 against every null; complete Eye coverage required',scope='Two recorded search stages plus admission, not character depths; OPEN_SHARED is derived from OPEN_6'))
    return bool(eligible)

def stage4():
    checkpoint('stage4_before');t=time.monotonic();c=common();cert=read(R/'NULL_CERTIFICATION.json');controls=read(R/'CONTROLS.json');seal=read(R/'EYE_SEAL.json');menu=read(menu_path());cipher=read(G/'EYE_INPUT.json')['ciphertext'];routes=list(itertools.permutations(range(6)));counts=collections.Counter();audits=[];candidates=[]
    lib=C.CDLL(str(G/'check921.dylib'));lib.warmcheck919.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p]
    for A in [27,30]:
        allsets=[('EYE',G/f'eye_{A}.jsonl',cipher,seal['alphabets'][str(A)]['output_sha256'])]
        for p in controls['packets']:
            if p['A']==A:allsets.append((p['case'],G/(p['case']+'_search.jsonl'),read(G/(p['case']+'.json'))['ciphertext'],p['output_sha256']))
        zeros=[]
        for case,path,ci,h in allsets:
            assert sha(path)==h;rr=rows_at(path)
            for s in rr:
                e=menu['alphabets'][str(A)][s['menu_index']];assert s['crib']==e['symbols'] and s['literal']==e['crib']
                expected=sum(c.routewords(A,int(r)) for r,m,o in s['labels']);assert s['expected_words']==expected
                assert s['capped'] or s['tested_words']==expected;assert s['tested_words']<=expected and s['count']==len(s['hits'])
                shared=0;seen=set()
                for hit in s['hits']:
                    k=hit['key'];assert k['A']==A and len(k['w'])==6 and all(0<=v<A for v in k['w']) and 1<=k['mul']<83 and 0<=k['off']<83
                    assert canon(k) not in seen;seen.add(canon(k));pt=c.PH.physical(ci,k,True)
                    assert pt==hit['plaintext'] and c.PH.physical(pt,k)==ci and pt[0][:6]==s['crib'];shared+=all(pt[b][:6]==s['crib'] for b in [0,1,2]);counts['admitted_keys_physically_reencrypted']+=1
                    candidates.append(dict(case=case,A=A,menu_index=s['menu_index'],key=k,plaintext=[''.join(c.alphabet(A)[x] for x in b) for b in pt],shared=all(pt[b][:6]==s['crib'] for b in [0,1,2]),template_ids=[p['template'] for p in e['provenance'] if p['kind']=='template']))
                assert shared==s['shared_count'];counts['rows_recounted']+=1
                if case=='EYE' and not s['capped'] and s['count']==0:zeros.append(s)
            if case=='EYE':assert summarize_eye(rr)=={k:v for k,v in seal['alphabets'][str(A)].items() if k!='output_sha256'}
        picks=random.Random(922050000+A).sample(zeros,min(64,len(zeros)))
        for s in picks:
            flat=c.arr(sum(cipher,[]));known=c.arr(c.known(s['crib']));out=c.np.empty(720*6806*3,c.np.int32);nn=lib.warmcheck919(c.ptr(flat),c.ptr(known),A,c.ptr(out));labels=out[:3*nn].reshape(-1,3).tolist();assert labels==s['labels'];words=0;hits=0
            # In the nonempty case this deliberately uses an independent physical
            # implementation, not production eval919/search919.
            for r,m,o in labels:
                route=routes[r]
                def visit(depth,lo,w):
                    if depth==6:yield w[:];return
                    j=route[depth];low=lo+int(depth>0 and route[depth-1]>j)
                    for x in range(low,A):w[j]=x;yield from visit(depth+1,x,w)
                for w in visit(0,0,[0]*6):
                    words+=1;k=dict(A=A,w=w,mul=m,off=o);pt=c.PH.physical(cipher,k,True)
                    hits+=pt is not None and pt[0][:6]==s['crib']
            assert hits==0 and words==s['tested_words']==s['expected_words']
            audits.append(dict(A=A,menu_index=s['menu_index'],surviving_labels=nn,tested_words=words,admitted_keys=hits,coverage_matches=True,full_independent_zero_domain_search=True))
        counts[f'independent_eye_zero_entries_A{A}']=len(picks)
    # All generated null certifications are independently re-evaluated.
    for p in cert['rows']:
        path=G/(p['case']+'.json');assert sha(path)==p['sha256'];q=read(path);after=q['ciphertext'];perm=q['receipt']['permutation']
        for b in range(9):
            assert collections.Counter(after[b])==collections.Counter(cipher[b]);assert all(x!=y for x,y in zip(after[b],after[b][1:]))
            for j in range(c.L[b]):
                pos=c.OFF[b]+j
                if q['fixed'][pos]:assert after[b][j]==cipher[b][j]
                elif q['mask'][pos]:assert after[b][j]==perm[cipher[b][j]]
        counts['null_preservation_packets_rechecked']+=1
    unfit=comparisons();write(R/'CANDIDATES.json',dict(rows=candidates,eye_candidates=sum(p['case']=='EYE' for p in candidates),A27_v3='EMPTY: no full candidates' if not any(p['A']==27 for p in candidates) else 'PENDING',Finnish_word_hits='EMPTY: no full candidates/null decryptions' if not any(p['A']==30 for p in candidates) else 'PENDING'))
    assert not candidates,'Complete candidate reporting/readability required before closing'
    write(R/'RECHECK.json',dict(passed=True,counts=dict(counts),independent_eye_zeros=audits,scope='Independent check919 warmup exhaustive labels plus physical898 enumeration of all admitted keyword domains; empty domains have zero keyword completions. Every search row and exact coverage recounted; all admitted keys reencrypted.',B2_UNFIT=unfit))
    charge('stage4_independent_check_and_statistics',time.monotonic()-t);checkpoint('stage4_complete',passed=True,counts=dict(counts),B2_UNFIT=unfit)

def pipeline():
    for f in [stage1,stage2,stage3,stage4]:f()

if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        write(R/'ERROR.json',dict(stage=sys.argv[1],error=repr(e),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
        raise
