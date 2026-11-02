from runtime898 import *
import itertools,math,statistics

def costs():
    checkpoint('stage5_cost_before');t=time.monotonic();b=read('BENCHMARK.json');cols=list(itertools.permutations(range(6)));rows=[]
    rates={A:min(r['checks_per_second'] for r in b['rows'] if r['A']==A) for A in [27,30]}
    for A in [27,30]:
        rs=[]
        for r in b['rows']:
            if r['A']!=A:continue
            words=0
            for ri,m,o in r['labelset']:
                c=cols[ri];desc=sum(x>y for x,y in zip(c,c[1:]));words+=math.comb(A+5-desc,6)
            sec=r['label_filter']['seconds']+words/rates[A]
            rs.append({'seed':r['seed'],'label_candidates':len(r['labelset']),'full_word_evaluations_after_exact_filter':words,'forecast_one_worker_seconds':sec,'forecast_two_worker_hours':sec/7200})
        nominal=A**6*6806;slow=rates[A];price=max(r['forecast_one_worker_seconds'] for r in rs)
        rows.append({'A':A,'nominal_full_key_tuples':nominal,'bits':math.log2(nominal),'route_affine_checks_per_packet':720*6806,'conservative_words_per_second_per_worker':slow,'seconds_per_evaluated_word':1/slow,'case_forecasts':rs,'forecast_one_worker_seconds_max':price,'forecast_two_worker_hours_max':price/7200,'forecast_two_worker_seconds_max':price/2,'unpruned_one_worker_hours':nominal/slow/3600,'unpruned_two_worker_hours':nominal/slow/7200,'six_rule_union_nominal_tuples':6*nominal,'six_rule_union_after_filter_evaluations_max':6*max(r['full_word_evaluations_after_exact_filter'] for r in rs),'six_rule_union_one_worker_seconds_forecast_max':6*price,'six_rule_union_two_worker_hours_forecast_max':6*price/7200})
    out={'alphabets':rows,'reachability':'Benchmark-conditioned forecast, using exact count of all stable-order words for every ciphertext-only surviving label candidate, divided by the slowest measured width-five production rate in that alphabet. No full unknown-word search was run to make this forecast. These are not worst-case ciphertext bounds. Initial label filter costs included; ideal two-worker scaling only.','six_rule_union_assumption':'Report-only B2-equivalent per-evaluation price for B2/B3/H2/H3/L1/T1. Same warmup/label interface makes label filtering common; other five action expansion and candidate rates are unmeasured. Multiply nominal/evaluated counts by six; this is a planning extrapolation, not six implemented solvers.','gate_runs':all(r['forecast_one_worker_seconds_max']<=360 for r in rows),'seconds':time.monotonic()-t}
    dump('COST.json',out);checkpoint('stage5_cost_complete',gate_runs=out['gate_runs']);return out

def protocol():
    out=costs();assert out['gate_runs']
    names=['independent898.py','search898.cpp','runtime898.py','solve898.py','cohort898.py','nulls898.py','source759_898.cpp','detect759_898.cpp','SCORE.md','SCORE27.json','SCORE30.json','COST.json','REPLACEMENT_SETTINGS.json']
    pins={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in names}
    used=sum(json.loads(x)['seconds'] for x in (ROOT/'MACHINE.jsonl').read_text().splitlines())
    assert used+16*111+180<3600,'INSUFFICIENT_FROZEN_GLOBAL_MACHINE_BUDGET'
    text='''# Frozen B2 recovery gate, step898

Written and hash-pinned before gate plant generation. Model: B2 only, A27 English and A30 Finnish, independent public reader bank floor(83*a/A),83-cycle origin0, delayed3 reader naming, six uniform keyword symbols, uniform multiplier1..82 and offset0..82, stable six-column route, regional reflection matchings on14/13 sites. No supplied keyword symbols, labels, actions, plaintext, source equalities or hidden encoder state enter the solver. Framing is nine reset bodies of lengths98/102/117/101/136/123/118/119/113 (1,027 characters).

Four fresh replacement plants: two English Gutenberg1661 and two Finnish10481, natural consecutive normalized text split at the declared lengths. Draw offsets uniformly within the85–100% source interval, disjoint from calibration/held-out/pilot intervals. Keys are independent uniform B2 tuples. Seeds89807000..89807003. Generated only after this protocol is frozen. Training books and score are exactly SCORE.md; thresholds do not move. All choices use exposed public Eye lengths, alphabets and the committed B2 interface; no raw Eye input is read/hash/fitted. The natural-book source is an explicit prior; this does not reproduce881 REAL plan geometry. The prior entire cohort is uncredited because the executor opened one answer before cohort sealing; EXPOSURE.json and EXPOSED_GATE_* preserve the incident. This fresh freeze changes only seeds and the cap, not the model, scorer or selection.

Solver: exhaustively test720 route orders ×82 multipliers ×83 offsets against the first four unkeyed outputs of every body. Enumerate all six-symbol words consistent with each surviving stable column order. Decode with exact lazy card-location updates; reject any illegal read. Score by the whole-message statistic in SCORE.md. Prune only when the accumulated nonpositive log score falls below the final whole-message floor. Select the highest whole-message score, with the first deterministic traversal key breaking exact ties. No truth-dependent selection or reranking.

Budget:110 measured worker seconds per record for keyword enumeration, plus the fixed measured label scan (expected<1 second). Native cooperative cap is checked every4,096 words; capped records fail recovery and remain UNKNOWN for exclusion. One worker is used for this execution; forecasts for two workers assume ideal partitioning. Four plants and twelve matched nulls mean at most1,776 worker seconds including at most1 second per label scan. The global cumulative machine cap remains3,600 seconds, with an additional180-second verification reserve checked before launch. The cap is reduced from120 to110 only to retain this global reserve after replacing the exposed cohort. Every solve exports only its input packet; answers are separate evaluator files. All16 outputs are hash-sealed as a cohort before evaluator answer access. This is procedural separation under one executor, not OS-enforced experimenter blindness.

Matched nulls: for each plant, one independent B2 key on881 NONE_0 geometry generated by the unchanged75932-sweep model; one unchanged759 output null of that plant preserving histograms, inherited opening/fork positions and committed881 detected copy maps; one uniform no-double output packet. Every null has the same A, lengths, unknown-key solver,110-second cap and whole-message floor as its matched plant. NONE plaintext is a language-generated model source, a deliberately difficult and potentially score-positive null; no exception is made for it.

Owner's four criteria: at least3 of4 fresh planted cases must recover>=98% characters (at least1,007/1,027) within budget; every difference must have an explicit ciphertext-equivalence certificate from a legal recovered B2 key; the selected key must exactly re-encrypt all nine bodies; every matched null must produce no readable text. Operational readable rule is a complete legal decode, exact re-encryption and score at or above the frozen whole-message floor. Capped nulls are unresolved and cannot pass the null condition. Models shown to have a unique plaintext require exact text. Exact recovery automatically supplies the trivial equivalence certificate.

Decision: GATE_PASSED only if all four conditions hold; otherwise GATE_FAILED. The reduced-width pilot is not a gate. No family weights move and no Eye trial is run in this step, even following a pass. The full-search cost forecasts in COST.json were made without an exhaustive full unknown-word study; the six-rule union is report-only under B2-rate assumptions.
'''
    (ROOT/'GATE_PROTOCOL.md').write_text(text)
    dump('GATE_FREEZE.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'protocol_sha256':hashlib.sha256((ROOT/'GATE_PROTOCOL.md').read_bytes()).hexdigest(),'pins':pins,'machine_seconds_before_gate':used,'maximum_gate_seconds_including_labels':1776,'verification_reserve':180,'source_interval':[.85,1.0],'per_case_keyword_cap_seconds':110})
    checkpoint('gate_protocol_frozen',protocol_hash=hashlib.sha256((ROOT/'GATE_PROTOCOL.md').read_bytes()).hexdigest())

if __name__=='__main__':protocol()
