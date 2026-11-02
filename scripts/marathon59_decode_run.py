"""Step927 bounded build, controls and input-only native decode orchestration."""
from marathon59_decode_common import *
import ctypes as C
import subprocess
import itertools
import numpy as np
from marathon59_decode_encoder import encode,draw_key,loom_step,trits
from marathon59_decode_check import consume_report,inverse,physical_encode,matrix_action,states,emission
from marathon59_decode_source import natural,fetch,null_from,certify_null
from marathon59_decode_readability import features,independent_features,model as lm_model

LIB=None

def native():
    global LIB
    if LIB is None:
        LIB=C.CDLL(str(G/'decode927.dylib'))
        p=C.c_void_p
        LIB.decode927.argtypes=[C.c_int,p,p,p,C.c_int,p]
        LIB.solve927.argtypes=[C.c_int,p,p,C.c_int,p,C.c_int,p,p,C.c_int,C.c_double,p]
    return LIB

def array(values):
    return np.ascontiguousarray(values,dtype=np.int32)

def ptr(a):
    return a.ctypes.data

def supplied_decode(name,key,ct):
    flat=array(flatten(ct));lengths=array([len(b) for b in ct]);k=array(key)
    out=np.empty(len(flat),np.int32)
    valid=native().decode927(name=='K1',ptr(k),ptr(flat),ptr(lengths),len(ct),ptr(out))
    if not valid:return None
    offset=0;pt=[]
    for n in lengths:
        pt.append(out[offset:offset+n].tolist());offset+=int(n)
    return pt

def solve_call(packet,seconds=90,with_scores=True):
    name=packet['model'];ct=packet['ciphertext'];total=sum(map(len,ct))
    lengths=array([len(b) for b in ct]);flat=array(flatten(ct));crib=array(packet['crib'])
    capacity=19683;keys=np.empty((capacity,5),np.int32);pts=np.empty((capacity,total),np.int32)
    stats=np.zeros(6,np.int64);start=time.monotonic()
    found=native().solve927(name=='K1',ptr(flat),ptr(lengths),len(ct),ptr(crib),len(crib),
        ptr(keys),ptr(pts),capacity,seconds,ptr(stats))
    assert found>=0
    candidates=[]
    for j in range(found):
        off=0;pt=[]
        for n in lengths:pt.append(pts[j,off:off+n].tolist());off+=int(n)
        k=keys[j,:(3 if name=='K1' else 5)].tolist()
        f=features(pt) if with_scores else {}
        candidates.append(dict(key=k,plaintext=pt,features=f))
    selected=(min(range(found),key=lambda j:(-candidates[j]['features']['score'],
        candidates[j]['key'])) if found and with_scores else 0 if found else None)
    elapsed=time.monotonic()-start
    capped=bool(stats[3] or stats[4])
    return dict(model=name,status='CAPPED_UNKNOWN' if capped else 'EXHAUSTIVE',
        candidates=candidates,selected=selected,stats=stats.tolist(),seconds=elapsed,
        internal_domain=19683 if name=='K1' else 13122,
        named_domain=133962498 if name=='K1' else 89308332,
        affine_elimination_exact=True,cap_seconds=seconds)

def seal_code():
    paths=[Path(__file__),ROOT/'scripts/marathon59_decode_common.py',
        ROOT/'scripts/marathon59_decode_encoder.py',ROOT/'scripts/marathon59_decode_native.cpp',
        ROOT/'scripts/marathon59_decode_check.py',ROOT/'scripts/marathon59_decode_source.py',
        ROOT/'scripts/marathon59_decode_readability.py',R/'ADMISSION.md',R/'PROPOSALS.md']
    write(R/'CODE_PINS.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        paths={str(p.relative_to(ROOT)):sha(p) for p in paths},
        binary_sha256=sha(G/'decode927.dylib'),lm_sha256=sha(G/'lm27.npy'),
        fresh_secret_cases_generated=False))

def verify_pins():
    pins=read(R/'CODE_PINS.json')
    for p,h in pins['paths'].items():assert sha(ROOT/p)==h,('changed_frozen_code',p)
    assert sha(G/'decode927.dylib')==pins['binary_sha256']
    assert sha(G/'lm27.npy')==pins['lm_sha256']

def build():
    checkpoint('stage3_compile_before');start=time.monotonic()
    command=['clang++','-O3','-std=c++17','-dynamiclib',
        str(ROOT/'scripts/marathon59_decode_native.cpp'),'-o',str(G/'decode927.dylib')]
    subprocess.run(command,check=True,timeout=60,env=os.environ)
    lm_model();seal_code()
    write(R/'BUILD.json',dict(command=command,pass_build=True,one_compiler_worker=True,
        seconds=time.monotonic()-start,python=sys.version,dependency_numpy=np.__version__))
    charge('stage3_compile_and_score_model',time.monotonic()-start)
    checkpoint('stage3_build_complete')

def controls():
    verify_pins();checkpoint('stage3_controls_before');start=time.monotonic();rows=[]
    domains={
        'C1':[list(k) for k in itertools.product([1,2],[0,1],[0,1],[1,2],[0,1])],
        'K1':[list(k) for k in itertools.product(range(27),[1,2],[0,1])]}
    rng=random.Random(9270500)
    toypt=[[rng.randrange(27) for _ in range(n)] for n in [12,13]]
    for name,domain in domains.items():
        # Every key in each finite toy domain, then exact admitted-set comparisons.
        for k in domain:
            ct=encode(name,k,toypt)
            assert inverse(name,k,ct)==toypt
            assert supplied_decode(name,k,ct)==toypt
            assert physical_encode(name,k,toypt)==ct
        comparisons=[]
        for target in [domain[0],domain[len(domain)//3],domain[-2],domain[-1]]:
            ct=encode(name,target,toypt);p=dict(model=name,ciphertext=ct,crib=toypt[0][:8])
            oracle={tuple(k) for k in domain if encode(name,k,toypt)==ct}
            result=solve_call(p,60,False)
            actual={tuple(c['key']) for c in result['candidates'] if c['key'] in domain}
            assert result['status']=='EXHAUSTIVE' and actual==oracle
            assert consume_report(p,result,framing=False)['pass_consumer']
            comparisons.append(dict(expected=len(oracle),found=len(actual),
                all_domain_internal_visited=result['stats'][0],pass_exact_set=True))
        full=[]
        for i in range(16):
            source=natural(98,9270600+i)
            k=draw_key(name,rng);pt=source['plaintext'];ct=encode(name,k,pt)
            report=dict(candidates=[dict(key=k,plaintext=supplied_decode(name,k,ct))],selected=0)
            p=dict(model=name,ciphertext=ct,crib=pt[0][:8])
            path=G/'controls'/f'{name}_known_{i}.json'
            write(path,dict(input=p,output=report))
            saved=read(path);decision=consume_report(saved['input'],saved['output'])
            assert decision['pass_consumer'] and report['candidates'][0]['plaintext']==pt
            full.append(dict(index=i,characters=1027,pass_consumer=True))
        badct=encode(name,k,pt,fault=True)
        assert badct!=ct
        badp=dict(model=name,ciphertext=badct,crib=pt[0][:8])
        faultpath=G/'controls'/f'{name}_wrong_action.json'
        write(faultpath,dict(input=badp,output=dict(candidates=[dict(key=k,plaintext=pt)],selected=0)))
        saved=read(faultpath);bad=consume_report(saved['input'],saved['output'])
        assert not bad['pass_consumer'] and 'physical_reencryption:0' in bad['errors']
        # One genuinely unknown-key continuation on a throwaway public-book plant.
        mi=0 if name=='C1' else 1
        source=natural(98,9271000+mi);truth=source['plaintext']
        truekey=draw_key(name,random.Random(9271000+mi+100000))
        p=dict(model=name,ciphertext=encode(name,truekey,truth),crib=truth[0][:8])
        out=solve_call(p,60)
        write(G/'controls'/f'{name}_secret_output.json',out)
        seal=sha(G/'controls'/f'{name}_secret_output.json')
        assert out['seconds']<60 and out['status']=='EXHAUSTIVE'
        assert consume_report(p,out)['pass_consumer']
        chosen=out['candidates'][out['selected']]['plaintext'] if out['selected'] is not None else None
        correct=sum(chosen[b][t]==truth[b][t] for b in range(9) for t in range(L[b])
            if (b,t) not in implied_crib_positions()) if chosen else 0
        assert correct>0
        rows.append(dict(model=name,toy_domain=len(domain),toy_all_keys_roundtrip=True,
            toy_exact_set_comparisons=comparisons,full_size_known_keys=full,
            fault_detected=bad,power=dict(status=out['status'],seconds=out['seconds'],
                legal_keys=len(out['candidates']),unsupplied_correct=correct,unsupplied_total=991,
                output_sha256=seal,selected_exact=chosen==truth),pass_controls=True))
        print(name,'control power',correct,'/991',flush=True)
    # Local exhaustive carrier source bijections and independent board action.
    carry_cells=0
    for u in [u for u in range(1,27) if math.gcd(u,27)==1]:
        for v in range(27):
            for r in range(27):
                digits=[(u*a+v+r)%27 for a in range(27)]
                assert len(set(digits))==27;carry_cells+=27
    loom_cells=0
    for phase in range(19683):
        x=trits(phase)
        for a in [0,1,13,26]:
            assert tuple(loom_step(x,a))==matrix_action(tuple(x),a);loom_cells+=1
    result=dict(pass_controls=all(r['pass_controls'] for r in rows),rows=rows,
        carry_exhaustive_source_cells=carry_cells,loom_all_states_four_actions=loom_cells,
        seconds=time.monotonic()-start,known_text_key_fits_recovery_credit=0,
        controls_before_main=True)
    write(R/'CONTROLS.json',result)
    assert result['seconds']+read(R/'BUILD.json')['seconds']<600
    charge('stage3_controls_and_power',result['seconds'])
    checkpoint('stage3_complete',pass_controls=True,seconds=result['seconds'])

def prepare():
    verify_pins();assert read(R/'CONTROLS.json')['pass_controls']
    checkpoint('stage4_prepare_before');start=time.monotonic()
    source=read(R/'SOURCES.json');source['rows'] += [fetch(bid) for bid in [161,105]]
    write(R/'SOURCES.json',source)
    certificates=[];manifest=[]
    for mi,name in enumerate(['C1','K1']):
        for i,bid in enumerate([161,105]):
            seed=9272000+100*mi+i;p=natural(bid,seed);k=draw_key(name,random.Random(seed+100000))
            ct=encode(name,k,p['plaintext']);validate_framing(ct)
            null,tries=null_from(ct,9273000+100*mi+i)
            cert=certify_null(ct,null)
            cert.update(model=name,index=i,seed=9273000+100*mi+i,attempts=tries,
                parent_sha256=digest(ct),null_sha256=digest(null))
            certificates.append(cert)
            for kind,cipher in [('PLANT',ct),('NULL',null)]:
                label=f'{name}_{i}_{kind}';inp=dict(label=label,model=name,
                    ciphertext=cipher,crib=p['plaintext'][0][:8],framing='OPENINGS_ONLY_WORD_WINDOWS')
                write(G/'inputs'/f'{label}.json',inp)
                manifest.append(dict(label=label,input_sha256=sha(G/'inputs'/f'{label}.json')))
            write(G/'answers'/f'{name}_{i}.json',dict(key=k,**p))
    write(R/'NULL_CERTIFICATES.json',dict(certified_before_search=True,rows=certificates))
    write(R/'INPUT_COMMITMENT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=manifest,answers={p.name:sha(p) for p in sorted((G/'answers').glob('*.json'))},
        answer_contents_not_opened_by_search=True,admission_sha256=sha(R/'ADMISSION.md')))
    charge('stage4_prepare',time.monotonic()-start)
    checkpoint('stage4_inputs_and_nulls_certified',inputs=len(manifest))

def solve_all():
    verify_pins();checkpoint('stage4_search_before');start=time.monotonic();seals=[]
    commitment=read(R/'INPUT_COMMITMENT.json')
    for row in commitment['inputs']:
        label=row['label'];inp=G/'inputs'/f'{label}.json'
        assert sha(inp)==row['input_sha256']
        p=read(inp);out=solve_call(p,90)
        path=G/'outputs'/f'{label}.json';write(path,out)
        seals.append(dict(label=label,output_sha256=sha(path),status=out['status'],
            legal_keys=len(out['candidates']),seconds=out['seconds'],stats=out['stats']))
        print(label,out['status'],len(out['candidates']),round(out['seconds'],4),flush=True)
    write(R/'OUTPUT_SEAL.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        all_outputs_sealed_before_answer_reveal=True,rows=seals,
        input_commitment_sha256=sha(R/'INPUT_COMMITMENT.json')))
    elapsed=time.monotonic()-start
    assert elapsed<720
    charge('stage4_eight_recovery_calls_and_seal',elapsed)
    checkpoint('stage4_complete',outputs=len(seals),seconds=elapsed)

if __name__=='__main__':
    dict(build=build,controls=controls,prepare=prepare,solve=solve_all)[sys.argv[1]]()
