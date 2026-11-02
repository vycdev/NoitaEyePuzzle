"""Stage930 ciphertext-only build, controls, timing, pilot and frozen gate."""
from c1k1_keygate930_common import *
import ctypes as C
import subprocess
import numpy as np
from c1k1_keygate930_encoder import encode,draw_key
from c1k1_keygate930_source import natural,fetch,null_from,certify_null
from c1k1_keygate930_readability import model as lm_model,features

LIB=None
def native():
    global LIB
    if LIB is None:
        LIB=C.CDLL(str(G/'census.dylib'));p=C.c_void_p
        LIB.census930.argtypes=[C.c_int,p,p,C.c_int,p,C.c_double,C.c_int,C.c_int,
            C.c_int,C.c_int,p,p,p,C.c_int,C.c_double,p]
        LIB.init930()
    return LIB

def array(v,dtype=np.int32):return np.ascontiguousarray(v,dtype=dtype)
def ptr(a):return a.ctypes.data

def solve(packet,seconds=120,naming=(0,6806),internal=None,with_features=True):
    # The only search inputs: model, ciphertext arrays, reset/length/tree constants and A27.
    assert not any(k in packet for k in ['crib','key','book','plaintext','source_seed'])
    model=packet['model'];ct=packet['ciphertext'];n=sum(map(len,ct))
    bound=13122 if model=='C1' else 19683
    internal=internal or (0,bound)
    lengths=array(list(map(len,ct)));flat=array(flatten(ct));lp=lm_model()['lp']
    capacity=10000
    keys=np.empty((capacity,5),np.int32);pts=np.empty((capacity,n),np.int32)
    scores=np.empty(capacity,np.float64);stats=np.zeros(10,np.uint64)
    start=time.monotonic()
    count=native().census930(model=='K1',ptr(flat),ptr(lengths),len(ct),ptr(lp),
        lm_model()['base']['ngram_floor'],*naming,*internal,ptr(keys),ptr(pts),ptr(scores),
        capacity,seconds,ptr(stats))
    assert count>=0
    candidates=[]
    for j in range(count):
        off=0;pt=[]
        for length in lengths:pt.append(pts[j,off:off+length].tolist());off+=int(length)
        f=features(pt) if with_features else dict(score=float(scores[j]),accepted_v3=None)
        assert abs(f['score']-float(scores[j]))<1e-7
        candidates.append(dict(key=keys[j,:(3 if model=='K1' else 5)].tolist(),
            plaintext=pt,features=f,native_score=float(scores[j])))
    accepted=[j for j,c in enumerate(candidates) if c['features']['accepted_v3']]
    selected=min(accepted,key=lambda j:(-candidates[j]['features']['score'],candidates[j]['key'])) if accepted else None
    return dict(model=model,status='CAPPED_UNKNOWN' if stats[5] or stats[6] else 'EXHAUSTIVE',
        candidates=candidates,accepted_indices=accepted,selected=selected,
        stats=dict(zip(['named_domain_covered','inverse_trials','full_legal','ngram_rejected',
            'ngram_passed','time_cap','capacity_cap','legal_xor64','legal_sum64','reserved'],map(int,stats))),
        seconds=time.monotonic()-start,cap_seconds=seconds,naming_range=naming,internal_range=internal,
        supplied_plaintext_characters=0,ranking='A27 v3 accepted candidates by904 T-only4gram score descending, then full numeric key ascending')

def build():
    checkpoint('stage2_before_build_controls');start=time.monotonic()
    command=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts/c1k1_keygate930_native.cpp'),'-o',str(G/'census.dylib')]
    subprocess.run(command,check=True,timeout=60,env=os.environ)
    lm_model();native()
    write(R/'BUILD.json',dict(command=command,seconds=time.monotonic()-start,
        binary_sha256=sha(G/'census.dylib'),lm_sha256=sha(G/'lm27.npy'),single_worker=True))
    charge('stage2_build',time.monotonic()-start)
    checkpoint('stage2_build_complete')

def controls():
    from c1k1_keygate930_check import inverse,physical_encode,consume_report
    checkpoint('stage2_before_reduced_controls');start=time.monotonic();rows=[]
    rng=random.Random(930099000);pt=[[rng.randrange(27) for _ in range(12)] for _ in range(2)]
    # Distinctly written literal27-next-symbol inverse in _check, not native algebra/tables.
    for model in ['C1','K1']:
        domain=[]
        for naming in range(4):
            for setting in range(4):
                domain.append(([1,0,setting] if model=='C1' else [setting])+[naming//83+1,naming%83])
        comparisons=[]
        for key in [domain[0],domain[5],domain[-1]]:
            ct=encode(model,key,pt)
            expected=[]
            for k in domain:
                decoded=inverse(model,k,ct)
                if decoded is not None:
                    assert physical_encode(model,k,decoded)==ct
                    expected.append((tuple(k),digest(decoded)))
            # Score floor must be disabled for the finite physical census control.
            base=lm_model()['base'];old=base['ngram_floor'];base['ngram_floor']=-1e100
            try:out=solve(dict(model=model,ciphertext=ct),naming=(0,4),internal=(0,4),with_features=False)
            finally:base['ngram_floor']=old
            actual=[(tuple(c['key']),digest(c['plaintext'])) for c in out['candidates']]
            assert out['status']=='EXHAUSTIVE' and sorted(actual)==sorted(expected)
            comparisons.append(dict(expected=len(expected),found=len(actual),key_text_set_agrees=True))
        source=natural(98,930099100+(model=='K1'));truth=source['plaintext']
        k=draw_key(model,rng);ct=encode(model,k,truth);wrong=k.copy();wrong[0]=2 if model=='C1' else (wrong[0]+1)%19683
        saved=dict(input=dict(model=model,ciphertext=ct,crib=[]),
            output=dict(candidates=[dict(key=wrong,plaintext=truth)],selected=0))
        faultpath=G/'controls'/f'{model}_wrong_key.json';write(faultpath,saved);saved=read(faultpath)
        decision=consume_report(saved['input'],saved['output'])
        assert not decision['pass_consumer'] and 'physical_reencryption:0' in decision['errors']
        rows.append(dict(model=model,toy_named_keys=16,comparisons=comparisons,wrong_key_fault_detected=decision))
    write(R/'CONTROLS.json',dict(pass_controls=True,rows=rows,seconds=time.monotonic()-start,
        independence='Literal27-way Python next-emission inverse and independent matrix update, copied and namespace-isolated from927; no native inverse imported.'))
    charge('stage2_reduced_controls',time.monotonic()-start)
    checkpoint('stage2_controls_complete',pass_controls=True)

def cost():
    assert read(R/'CONTROLS.json')['pass_controls']
    checkpoint('stage2_before_16_timed_shards');start=time.monotonic();rows=[]
    for mi,model in enumerate(['C1','K1']):
        source=natural(98,930099200+mi);key=draw_key(model,random.Random(930099300+mi))
        packet=dict(model=model,ciphertext=encode(model,key,source['plaintext']))
        calls=[]
        for shard in range(16):
            begin=6806*shard//16;end=6806*(shard+1)//16
            out=solve(packet,120,naming=(begin,end));write(G/'controls'/f'{model}_cost_{shard}.json',out)
            assert out['status']=='EXHAUSTIVE'
            calls.append(dict(shard=shard,naming_range=[begin,end],seconds=out['seconds'],stats=out['stats']))
        seconds=sum(c['seconds'] for c in calls)
        rows.append(dict(model=model,shards=calls,full_domain_forecast_seconds=seconds,
            forecast_method='Sum of16 disjoint exhaustive timing shards covering the complete named domain once; not a worst-case bound.',
            maximum_shard_scaled_seconds=max(c['seconds']*6806/(c['naming_range'][1]-c['naming_range'][0]) for c in calls),
            label='COST_READY' if seconds<=120 else 'GATE_TOO_BIG'))
        print(model,'whole domain seconds',seconds,flush=True)
    write(R/'COST.json',dict(rows=rows,seconds=time.monotonic()-start,per_call_cap_seconds=120))
    charge('stage2_sixteen_shards_per_model',time.monotonic()-start)
    checkpoint('stage2_cost_complete',summaries=[{k:v for k,v in r.items() if k!='shards'} for r in rows])

def prepare(cohort,models,books,seeds,nullseeds):
    manifest=[];certificates=[]
    for mi,model in enumerate(models):
        for i,bid in enumerate(books):
            seed=seeds+i # Same source seed across models; literal keys have a disjoint namespace.
            p=natural(bid,seed);k=draw_key(model,random.Random(seed+1000000+10000*mi))
            ct=encode(model,k,p['plaintext']);validate_framing(ct)
            null,tries=null_from(ct,nullseeds+i+10000*mi)
            cert=certify_null(ct,null);cert.update(model=model,index=i,seed=nullseeds+i+10000*mi,tries=tries)
            certificates.append(cert)
            for kind,cipher in [('PLANT',ct),('NULL',null)]:
                label=f'{cohort}_{model}_{i}_{kind}';packet=dict(label=label,model=model,ciphertext=cipher)
                path=G/'inputs'/f'{label}.json';write(path,packet)
                manifest.append(dict(label=label,input_sha256=sha(path)))
            write(G/'answers'/f'{cohort}_{model}_{i}.json',dict(key=k,**p))
    write(R/f'{cohort}_NULL_CERTIFICATES.json',dict(rows=certificates,certified_before_search=True))
    write(R/f'{cohort}_INPUT_COMMITMENT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=manifest,answers={p.name:sha(p) for p in sorted((G/'answers').glob(cohort+'_*.json'))},
        supplied_plaintext_characters=0,procedural_separation='Solver receives input arrays only. Same executor generates sources; not OS-enforced blindness.'))

def search_all(cohort):
    rows=[]
    for c in read(R/f'{cohort}_INPUT_COMMITMENT.json')['inputs']:
        label=c['label'];path=G/'inputs'/f'{label}.json';assert sha(path)==c['input_sha256']
        out=solve(read(path));op=G/'outputs'/f'{label}.json';write(op,out)
        rows.append(dict(label=label,output_sha256=sha(op),status=out['status'],seconds=out['seconds'],
            full_legal=out['stats']['full_legal'],ngram_passed=len(out['candidates']),accepted=len(out['accepted_indices'])))
        print(label,out['status'],out['stats']['full_legal'],len(out['accepted_indices']),out['seconds'],flush=True)
    path=R/('OUTPUT_SEAL.json' if cohort=='GATE' else 'PILOT_OUTPUT_SEAL.json')
    write(path,dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),rows=rows,
        input_commitment_sha256=sha(R/f'{cohort}_INPUT_COMMITMENT.json'),all_outputs_sealed_before_answer_reveal=True))

def pilot():
    checkpoint('stage2_before_fresh_pilot');start=time.monotonic()
    models=[r['model'] for r in read(R/'COST.json')['rows'] if r['label']=='COST_READY']
    prepare('PILOT',models,[161,105],930100000,930110000)
    search_all('PILOT')
    charge('stage2_fresh_pilot_generation_search_seal',time.monotonic()-start)
    checkpoint('stage2_pilot_outputs_sealed',seconds=time.monotonic()-start)

def freeze():
    checkpoint('stage3_before_freeze_and_source_pins');start=time.monotonic()
    pilot=read(R/'PILOT.json')['summaries']
    models=[m for m in ['C1','K1'] if pilot[m]['label']=='PILOT_PASSES']
    assert models
    sources=[fetch(bid) for bid in [60,62,209,421]]
    write(R/'GATE_SOURCES.json',dict(rows=sources))
    paths=sorted((ROOT/'scripts').glob('c1k1_keygate930*'))
    pins={str(p.relative_to(ROOT)):sha(p) for p in paths if p.is_file()}
    pins.update({str((G/'census.dylib').relative_to(ROOT)):sha(G/'census.dylib'),
        str((G/'lm27.npy').relative_to(ROOT)):sha(G/'lm27.npy'),
        'results/small_key_longjob_20261102/READABILITY_V3.md':sha(ROOT/'results/small_key_longjob_20261102/READABILITY_V3.md')})
    text='''# Frozen ciphertext-only C1/K1 A27 gate — step930

Freeze before any gate case is generated. Models: MODELS. Full literal domains:
C1 18*27*27*82*83=89,308,332; K1 3^9*82*83=133,962,498. All fields unknown.
The pinned equations, A27 alphabet a–z then space, affine output labels mod83,
and per-body reset previous internal output82 are unchanged from927. No crib.
The solver receives only the model, nine ciphertext arrays, lengths
[98,102,117,101,136,123,118,119,113], reset, opening tree and frozen A27 model.
Source identities, offsets, seeds, plaintext and keys are evaluator-only.

The exact census partitions all6,806 affine namings and all13,122 C1 or19,683 K1
internal settings. C1 rejects an entire naming only when an inverse increment
falls outside1..27; K1 rejects impossible source/tag emissions. Complete every
legal decode. Only after completion apply unchanged917 A27 v3 (SHA256
cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69).
The native ngram floor is one exact conjunct of that rule, not partial-language
pruning. All candidates passing it receive all remaining v3 checks. Select among
v3 accepted texts by904 T-only four-gram score descending, then full numeric key
ascending. No accepted candidate means empty. No candidate truncation is allowed:
the10,000 ngram-pass buffer filling or120s/call means UNKNOWN, never rejection.
Shared reset openings must be exactly2/all,5/six-body,9/four-body,20/E4-W4-E5,
24/E1-W1-E2. This source frame uses word windows and no late-passage constraints.

Books in order: PG60, PG62, PG209, PG421, public Gutenberg downloads and exact
normalized hashes in GATE_SOURCES.json. Each seam is a verbatim word-aligned
window, with book, offset, length and body coordinate recorded. For case i=0..3,
source seed930200000+i; key seed931200000+i+10000*model_index (C1=0,K1=1).
Null seed930300000+i for BOTH models. Nulls use the unchanged K927 conditional
tail shuffle: fix OPEN+fork, preserve nine histograms and exact opening tree,
reject adjacent doubles and identity, maximum1,000 tries/body. Certify actual
outputs before any search. No regeneration or replacement after seeing a decode.

Seal ALL outputs from BOTH models before opening ANY gate answer. Same-executor
procedural input separation is not OS-enforced blindness. Each model passes only
if at least3/4 fresh plants recover>=98% of1,027 characters, every residual
difference is certified by a legal recovered key that re-encrypts the ENTIRE
ciphertext exactly in all nine bodies, all admitted keys independently replay,
all4 nulls yield no v3-readable text, and all eight calls complete. Original-key
equality is separate. A unique plaintext class requires exact recovery; a
nonexact admitted alternative plus the planted legal text explicitly proves a
nontrivial class. Caps count as gate failures and remain UNKNOWN for exclusion.

Budget: one numerical worker,120s/call, at most1,200 numerical seconds for gate
generation/search/recount together, and3,000 inclusive numerical seconds for
the entire step. Hard measured-awake end22:40:01UTC (3.5h from19:10:01UTC).
The16-shard total forecasts are in COST.json; no parameter/threshold tuning.
Independent recount imports no production module: independent forward-table
census of all literal keys, full legal count plus two64-bit key/text decision
fingerprints, exact ngram-pass key/text-set comparison, independent physical
replay of every admitted key, scalar v3 decisions and selection.

If earned, the later Eye package keeps this EXACT solver, model, A27, ranking,
frame and120s cap. As explicitly required by the owner task, Eye-parent nulls
use the904/759 kernel (seeds930900000+i), rather than the openings-only K927
pilot/gate null. The richer kernel protects every detected late isomorph and
borders as well as the same histogram/opening/no-double invariants; this
predeclared null-kernel difference must remain visible. Nulls must all build and
certify before any Eye search. No Eye input is read or searched in this step.

Stage1 predictions and their limitations are in EYE_FACT_SCREEN.json. C1 must
have one affine slope putting every consecutive difference in m*{1,...,27} mod83.
K1 must satisfy every inverse tag and skip constraint; it gave0/288 repeat-rich
shifted passage matches (one weak equality match), so it is empirically poor
under this source construction, without a universal impossibility proof.

The exact code/binary/model/source pins and this document SHA256 are in
GATE_FREEZE.json. Changing any pin invalidates the frozen run.
'''.replace('MODELS',', '.join(models))
    (R/'GATE_C1K1_A27.md').write_text(text)
    write(R/'GATE_FREEZE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),models=models,
        document_sha256=sha(R/'GATE_C1K1_A27.md'),pins=pins,source_manifest_sha256=sha(R/'GATE_SOURCES.json'),
        fresh_gate_cases_generated=False,models_frozen_before_generation=True))
    charge('stage3_fetch_pin_freeze',time.monotonic()-start)
    checkpoint('stage3_gate_frozen',sha256=sha(R/'GATE_C1K1_A27.md'))

def gate():
    checkpoint('stage3_before_frozen_gate_generation');start=time.monotonic()
    freeze=read(R/'GATE_FREEZE.json')
    assert sha(R/'GATE_C1K1_A27.md')==freeze['document_sha256']
    for p,h in freeze['pins'].items():assert sha(ROOT/p)==h,('frozen_pin_changed',p)
    assert sha(R/'GATE_SOURCES.json')==freeze['source_manifest_sha256']
    for row in read(R/'GATE_SOURCES.json')['rows']:
        assert sha(G/'books'/f"text{row['book']}.txt")==row['normalized_sha256']
    # The gate intentionally uses exactly the requested null seed per model.
    for mi,model in enumerate(freeze['models']):
        # prepare's per-list model index is zero; offset only the key namespace.
        pass
    manifest=[];certificates=[]
    for mi,model in enumerate(freeze['models']):
        for i,bid in enumerate([60,62,209,421]):
            source=natural(bid,930200000+i)
            key=draw_key(model,random.Random(931200000+i+10000*mi))
            ct=encode(model,key,source['plaintext']);validate_framing(ct)
            null,tries=null_from(ct,930300000+i);cert=certify_null(ct,null)
            cert.update(model=model,index=i,seed=930300000+i,tries=tries);certificates.append(cert)
            for kind,cipher in [('PLANT',ct),('NULL',null)]:
                label=f'GATE_{model}_{i}_{kind}';path=G/'inputs'/f'{label}.json'
                write(path,dict(label=label,model=model,ciphertext=cipher));manifest.append(dict(label=label,input_sha256=sha(path)))
            write(G/'answers'/f'GATE_{model}_{i}.json',dict(key=key,**source))
    write(R/'GATE_NULL_CERTIFICATES.json',dict(rows=certificates,certified_before_search=True))
    write(R/'GATE_INPUT_COMMITMENT.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
        inputs=manifest,answers={p.name:sha(p) for p in sorted((G/'answers').glob('GATE_*.json'))},
        freeze_sha256=sha(R/'GATE_FREEZE.json'),supplied_plaintext_characters=0))
    search_all('GATE')
    elapsed=time.monotonic()-start;assert elapsed<1200
    charge('stage3_frozen_gate_generation_search_seal',elapsed)
    checkpoint('stage3_all_gate_outputs_sealed',seconds=elapsed)

if __name__=='__main__':
    dict(build=build,controls=controls,cost=cost,pilot=pilot,freeze=freeze,gate=gate)[sys.argv[1]]()
