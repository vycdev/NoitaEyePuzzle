"""Protocol and monotonic clock for synthetic-only selection-matched families."""
from pathlib import Path
import datetime as dt
import hashlib
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/selection_matched_families_20261028'
GEN = OUT / 'generated'
START = '2026-10-28T19:42:56+00:00'
SEED = 202610281942
LAWS = ['cycle83_swap1_100', 'cycle83_anchor_site', 'cycle83_cycle4_50',
        'cycle83_swap3_50', 'cycle83_swap2_50', 'cycle83_cycle3_50',
        'generic_anchor_site', 'generic_swap2_50', 'generic_swap1_50',
        'nonabelian_letter_permutations', 'pure_rotation']

def read(p):
    return json.loads(Path(p).read_text())

def put(p, x):
    with Path(p).open('x') as f:
        json.dump(x, f, indent=2, ensure_ascii=False)
        f.write('\n')

def pin(p):
    b = (ROOT / p).read_bytes()
    return dict(path=p, bytes=len(b), sha256=hashlib.sha256(b).hexdigest())

def clock(stage):
    p = OUT / 'CLOCK_BASE.json'
    if not p.exists():
        now = dt.datetime.now(dt.timezone.utc)
        put(p, dict(start_utc=START, anchor_monotonic_ns=time.monotonic_ns(),
                    charged_before_anchor_s=(now-dt.datetime.fromisoformat(START)).total_seconds(), cap_s=14400))
    b = read(p)
    e = b['charged_before_anchor_s'] + (time.monotonic_ns()-b['anchor_monotonic_ns'])/1e9
    row = dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), stage=stage,
               elapsed_awake_s=e, remaining_s=14400-e)
    with (OUT/'CLOCK.jsonl').open('a') as f:
        f.write(json.dumps(row)+'\n')
    if e >= 14400:
        raise TimeoutError('four-hour measured awake cap')
    return row

def freeze():
    c = clock('stage0 before freeze')
    assert c['elapsed_awake_s'] < 1800
    previous = read(ROOT/'results/idea_marathon_5_20261028/PROTOCOL.json')
    paths = ['AGENTS.md', 'scripts/isomorph_selection_matched_20261028.cjs',
             'scripts/idea_marathon_5_20261028.cjs', 'scripts/family_discrimination_20261027.cjs',
             'scripts/family_discrimination_r2_20261028.cjs', 'scripts/anomaly_scan_20261025.py',
             'scripts/anomaly_scan_20261025.cjs', 'scripts/related_text_models_20261025.cjs',
             'scripts/near_class_hybrid_20261025.cjs',
             'results/idea_marathon_5_20261028/generated/INPUT.json',
             'results/idea_marathon_5_20261028/OBSERVED_REPLAY.json',
             'results/idea_marathon_5_20261028/OBSERVED_STATS.json',
             'results/isomorph_selection_matched_20261028/DETECTOR_REPLAY.json',
             'results/family_discrimination_r2_20261028/OBSERVED.json']
    p = dict(created_utc=c['utc'], start_utc=START, cap_awake_s=14400, tier=1, seed=SEED,
        stage_caps_s=dict(freeze=1800, null=4500), closeout_reserve_s=1200,
        laws=LAWS, priors=['P1', 'P2'], plants_per_law_prior=4096,
        source=dict(books=previous['source']['books'],
            normalization='Unchanged iteration59 normalize; uppercase alphabet EN A-Z plus space, FI A-Z ÄÖÅ plus space; recognized Gutenberg bounds. No cross-book excerpt.',
            P1='Unchanged R.source(c,R.cells()[25],rng), using the unchanged natural_tree function to construct each book corpus. Exact naturally occurring opening tree, all-template nominal .12 opportunity edits. No manufactured forks. Draws must use disjoint original natural excerpts across cases and priors, except intentional paired reuse across laws. Exhaustive support upper bound: each case needs 3 distinct at24 positions from eligible roots; floor(union eligible at24 positions/3) summed over books bounds disjoint cases even ignoring interval overlap. If <4096, P1 is impossible under requested disjointness: record BLOCKED, generate no substituted P1 plants; all P1 results remain unavailable. Do not relax disjointness or replace prior.',
            P2='Unchanged iteration59 edited-source algorithm: one 200-character book window copied nine times, exact tree manufactured before independent12% uniform substitutions after OPEN+1. Allocate nonoverlapping 200-character slots by seeded shuffle in each book, without replacement; books trial mod9. Main4096, power18, control40 use consecutive fresh slot indices; paired across laws, no source reuse between splits. Reserve all natural-tree support intervals before P2 allocation so P1 support cannot overlap P2.',
            seeds='source=SEED+300000000+trial*107, source-slot shuffle=SEED+310000000+bookIndex*1009; keys=SEED+400000000+lawIndex*900001+priorIndex*70000000+trial*109. Main trial0..4095; power4096..4113; control4114..4153. Pair book/source/key RNG streams across laws (lawIndex term gives independent law keys).',
            failure='No extra books/downloads. No resampling based on selected passages; empty plants retained as zero. If disjoint source support or runtime fails, unavailable counts stay missing and validation cannot pass.'),
        detector='Import iteration58 detect unchanged; do not detect raw Eyes or replay saved Eyes again. Main plants/nulls use all canonical detected passages. Saved iteration59 packet used only for null construction; saved windows/statistics for observed comparison.',
        endpoints=['passage_count','extras','strength_ge5_extras','max_distinct_pair_offsets',
                   'timed_zero_offset_closures','off_overlap_agreements','R4_noncommuting_count','F3_vector'],
        endpoint_definitions='First7 use iteration59 stage1stats/groupoid/rapid unchanged, including exact-A-E-coordinate exception for extras/R4 in every packet. Timed closure counts every elementary zero-offset relation with >=1 timed position; off_overlap is groupoid off_time_agreements. F3 generalizes round2 rotation() to ALL detector-selected maps, one unknown shift per map over F83, returning forced-coordinate-collision fraction, cycle-rank/number maps, within-map conflict fraction, defined-commutator-failure fraction; empty denominators zero. No fixed-coordinate synthetic F3 mismatch. F3 is secondary only.',
        primary=dict(name='joint two-sided passage/closure nonconformity', reference=[0,512], calibration=[512,4096],
            rule='For each of passage_count and timed_zero_offset_closures, reference two-sided inclusive add-one tail q=min(1,2*min((1+#reference<=x)/513,(1+#reference>=x)/513)). T=-log(min(q_passage,q_closure)). Raw primary p=(1+#3584 calibration T>=test T)/3585. No metric fitted, no weights, no dropping empty plants or changing ties. Calibrate separately per law and prior. Secondary endpoints descriptive ranks/quantiles only, no secondary rejection claims.'),
        decision='Bonferroni M=22 (11laws x2priors), corrected=min(1,22*raw primary). Per-prior compatible iff corrected>=.05 (central95% after multiplicity adjustment), disfavored otherwise. Overall compatible iff at least one completed prior compatible; overall disfavored only if both completed and disfavored. Missing prior prevents overall disfavor. Failed/incomplete validation makes all classifications descriptive only. No law singled out unless validation passes and exactly one overall compatible law remains.',
        null=dict(chains=8, burn_in_proposals=65536, thinning_proposals=256, retained_per_chain=2048,
            dispersed_starts='Identity plus seven legal perfect matchings maximizing seeded independent uniform assignment weights on the allowed graph, produced before burn-in; record pairwise distances. A source label u can map to a iff all9 protected demands fit residual counts and opening/block fixed boundaries differ. These are exactly iteration59 legal global block bijections.',
            transition='Independent implementation, no import/call of iteration59 sampler. 15/16 proposals are uniform output transpositions;1/16 uniformly chooses a cycle length2..83 and uniform ordered distinct source labels and rotates images. Accept iff every reassigned edge is allowed. Symmetric proposals, uniform feasible-bijection stationary law; positive probability of every alternating-cycle flip connects all perfect matchings, self-loops ensure aperiodicity. Dispersed starts do not claim stationarity.',
            residual='Given P, preserve openings and common-P transformed A-E blocks, shuffle exact residual per-message multisets uniformly and reject no-doubles failures, cap100000/body. Verify exact counts, tree, no doubles, common block-P on all16384. Target is uniform legal P then uniform no-double residual conditional on P (not uniform over all final packets).',
            diagnostics='Rank-normalized split R-hat and folded split R-hat, take maximum, for changed protected-position count and extra count; require both<1.05 and bulk ESS>=400 and tail ESS>=400 each;8chains and16384samples must complete within75min. Constant across all chains is Rhat1/ESS=N; differing constants fail. Passing is empirical mixing certification under this frozen rule, never a proof of finite-time stationarity.',
            tests='Upper inclusive add-one raw p on extras>=13, strength>=5 extras>=3, global max distinct offsets>=4 (selection-adjusted W1/E2 cluster). Bonferroni3; report numerator/N+1, raw and corrected; if mixing fails use UNCERTIFIED and do not label p-values certified. Compare independent sampler legality against old sampler afterward only; no production old-sampler use.',
            seeds='chain seed=SEED+100000000+chain*1000003; assignment seed=SEED+110000000+chain*1009; residual chain-stream RNG continues after proposals.'),
        validation=dict(power_cases=36, control_cases=80,
            power='18fresh cases/prior, true law=i mod11 for i0..17. Score against all11laws under generating prior. Success iff own raw primary p strictly above median of10other raw p. Need>=24/36, incomplete means not passed. Report actual denominators and missing cases.',
            control='40fresh cases/prior, true law=i mod11; own-law raw primary p<.05 is false rejection. Pass<=8/80 (10%); also report corrected rejections. No reuse of training/calibration/main/source windows. Incomplete means not passed.',
            no_retune='Validation results cannot change endpoints/splits/sources/laws; failure means descriptive only.'),
        stage5='Only begin with >=2400seconds remaining after Stage4. For each compatible completed prior/law retain source pair same-offset equality fraction after openings and source longest repeated-substring count; summarize richest detected pair offsets (ties lexicographic pair), fixed W1/E2 reference[-25,5,10,40]. Analyze all matching plants with corrected primary>=.05; do not tune source or generate additional Eye values. No Eye plaintext inference.',
        scope='All9Eyes/windows already exposed. No key/plaintext/LM fit, decryption attempt or recovery gate credit. No raw Eye read/hash. Stop/report any readable Eye candidate. All known natural plaintexts in supplied-key tests are planted public controls and do not constitute an Eye candidate.',
        workers='One Node compute worker v8-pool-size1, or one Python numerical worker BLASthreads1; at most6total workers/threads including controller. All helper processes owned/awaited; no subagents or unrelated process access. Repository-local temporary/cache/bulk only.',
        input_allowlist=paths+[b['path'] for b in previous['source']['books']]+['notes/IDEAS.md','data/research-map.json'],
        pins=[pin(x) for x in paths], stage0_clock=c)
    put(OUT/'PROTOCOL.json',p)
    put(OUT/'FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(), protocol_sha256=pin('results/selection_matched_families_20261028/PROTOCOL.json')['sha256'], detector_sha256=pin('scripts/isomorph_selection_matched_20261028.cjs')['sha256'], new_statistics_before_freeze=0))
    print(json.dumps(read(OUT/'FREEZE.json')))
    print(json.dumps(clock('stage0 freeze checkpoint')))

if __name__=='__main__':
    if sys.argv[1]=='freeze':
        freeze()
    elif sys.argv[1]=='clock':
        print(json.dumps(clock(' '.join(sys.argv[2:]))))
    else:
        raise ValueError('command')
