print('794_DELIVERY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common794 import *
import re,runpy,contextlib,io

NEXT='Implement and independently validate the exact one-card eight-swap acceptance kernel under an explicitly iid draw reference, keeping actual seeded-cap probabilities separate.'
IDEAS=[
 (20,.95,'Exact source-independent one-card acceptance kernel with the actual floor buckets and cross-branch mass under an explicitly iid reference; do not substitute it for seeded cap success.'),
 (35,.70,'Analytic joint law of mandatory read-preimage count and orbit-prefix rank under the unchanged TC109 frame prior, without drawing or selecting replacement keys.'),
 (40,.60,'New source-independent discriminant: derive a support-cut/parity transport constraint and determine whether equality-only ciphertext observations can expose it without plaintext or key fitting.'),
 (60,.80,'Checkable finite-state RNG phase-class certificate or bounds for actual capped acceptance, retaining all correlations between the24 draws and successive attempts.'),
 (45,.55,'Exact eight-step reachability on the disconnected/bipartite proposal graphs at zero/one cross chance, as a counterfactual theorem only, not a rescued cipher.'),
 (60,.65,'Source-conditioned tied-return prediction using fixed book histories and confined-support overlap, preserving pending queues and every source stratum.'),
]

def fold_pending():
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[]
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        body=p.read_text()
        # The moved Markdown lives one directory higher; preserve link targets.
        body=re.sub(r'\]\(\.\./([^)]*)\)',lambda m:']('+m.group(1)+')',body)
        marker='### Administrative fold: '+p.name
        if marker not in text:
            text+='\n\n'+marker+'\n\n'+body.rstrip()+'\n'
        # Write and verify the fold before deleting an authorized pending handoff.
        ledger.write_text(text)
        assert marker in ledger.read_text()
        folded.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),control_qualifications_preserved=True))
        p.unlink()
    if folded:
        old=read(D/'PENDING_FOLD.json') if (D/'PENDING_FOLD.json').exists() else []
        write(D/'PENDING_FOLD.json',old+folded)
    return folded

def report_note():
    v=read(D/'VALIDATION.json');assert v['status']=='PASS'
    c=read(D/'CENSUS.json');f=read(D/'FINITE.json');p=read(D/'PILOT.json');label=read(D/'FINAL_LABEL.json')
    arbitrary=c['distributions']['pooled/arbitrary_min_WF'];prefix=c['distributions']['pooled/orbit_prefix_min_WF']
    bits=c['distributions']['pooled/prefix_word_description_delta_bits']
    table=[]
    for name,n in f['by_N'].items():
        impossible=n['frames']-n['possible_frames']
        assert n.get('impossible_frames',impossible)==impossible
        table.append(f"|{name}|{n['frames']:,}|{n['letters']:,}|{n['possible_frames']:,}|{impossible:,}|")
    mt=[]
    for lang in ('en','fi','pooled'):
        a=c['distributions'][lang+'/arbitrary_min_WF'];b=c['distributions'][lang+'/orbit_prefix_min_WF']
        mt.append(f"|{lang}|{a['n']}|{a['minimum']}–{a['maximum']} / {a['median']:g}|{b['minimum']}–{b['maximum']} / {b['median']:g}|2|")
    ideas='\n'.join(f"{i}. {s} Estimated {m}min; subjective plausibility {q:.2f}; cheapness×plausibility {60*q/m:.3f}. **UNBUILT; not started.**" for i,(m,q,s) in enumerate(IDEAS,1))
    text=f'''# Legal small supports for unchanged K0 — step794, lane1

No unknown readable text appeared or was sought. **{label['label']}** is the first-match label. The accepted-tape language has a complete constructive criterion and independent exhaustive agreement; the literal seeded generator's capped acceptance and minimum supports remain partial. Zero automatic family points, actual key bits, recovery credit or Eye-run authorization.

## Result and quantifiers

Let R be the read bank, S the supplied frame permutation, W=WF∪WN the shared swap support, and P={{p∈R:S[p]∈R}}. For each letter a independently, t=S⁻¹(read[a]); acceptance is exactly T⁻¹(t)∉R because the unchanged action is U=S∘T, or U[p]=S[T[p]]. The per-letter criterion for a legal exactly-eight-step word is

    |W|≥2 and (t∉R or (t∈W and W\\R≠∅ and |W|≥3)).

All letters can use separate accepted tapes on that same support iff |W|≥2 and either P is empty or P⊆W, W\\R≠∅ and |W|≥3. A single common T for every letter is not required. The N5/read3 shared-support fixture explicitly exercises this distinction.

Every distinct supported pair has positive local branch support, including cross-region pairs; no self-swap is admitted. Exactly eight non-self swaps have even parity and transposition distance at most8. If t is already outside R, repeat a pair eight times. Otherwise pick q∈W\\R and z distinct from t,q, use (t,q),(t,z), then three genuine two-step inverse pairs. This gives T[q]=t and exactly eight legal swaps. If t∈R\\W, every legal T fixes t, independently proving788's obstruction. Empty pair languages, no escape site and two-site parity supply the additional conditions. Minimal nondegenerate escape counterexample: N2, S=id, R={{0}}, W={{0,1}}; eight swaps are identity. N1 supplies the smaller degenerate empty-language counterexample.

TC109 has R⊆F. A restricted generator is defined as a legal permutation on every random branch only when |WF|,|WN|≥2. Within that actual well-defined two-pool domain, the criterion simplifies to **P⊆WF**. Thus788's obstruction is sufficient there for tape-language feasibility, although it says nothing about cap success. Full quantified proof, exact reachability theorem, constructive witnesses and finite-state procedure: [THEORY](../results/k0_support_criterion_20261101/THEORY.md).

## Minimum supports, including the domain boundary

For a total well-defined restricted generator, the exact proposal-language minima are (max(2,|P|),2) with arbitrary sets, and (max({{2}}∪{{one-based F-orbit-rank(p):p∈P}}),2) with788's prescribed orbit-prefix supports. S is never assumed to be an83-cycle: the read[0] cycle is walked first, followed by unseen cycles by numeric root. A late mandatory F site forces inclusion of all earlier F sites, including those on preceding cycles; the legal swap graph itself permits cross-cycle moves.

The separate bare-word question does not impose valid pools on every unused random branch. In the full-size TC109 domain, if p=|P|≥2, the valid-word Pareto minima include (p,1) and (p+1,0), using an F\\R escape for the latter; minimum total support is p+1. At p=1, three total sites are needed. These degenerate pool allocations have positive-support valid words but permit undefined y pools on other branches; they are not total lawful generators and are not substituted for the reported two-pool minima. Empty-read feasibility is explicitly vacuous. This distinction prevents an unstated extra minimum assumption.

Saved-frame minima below are exact in the **well-defined generator / legal-word** scope. They are certified lower bounds for the literal seeded/capped question, whose feasible upper bounds are not asserted.

|Stratum|Frames|Arbitrary WF range / median|Orbit-prefix WF range / median|Minimum WN|
|---|---:|---|---|---:|
{chr(10).join(mt)}

The pooled arbitrary mean is {arbitrary['mean']:.8f}; the prefix mean is {prefix['mean']:.8f}. Exactly2360/4096 frames require all41 F sites in the prescribed prefix. Increasing WN alone cannot fix a missing mandatory F site. This explains why total support size alone is misleading:21/20 can fail even when a differently allocated support has a valid tape.

## Controls and independent finite reconstruction

Start **2026-11-01T04:20:06Z**, hard awake cap10800s; the never-sleeping Mac's UTC elapsed is charged awake. The first1500s stage cap and final1500s delivery reserve were respected. Stage clocks/checkpoints are in CLOCK.jsonl. The observer was written and SHA-frozen before constructor-code comparison. The exact pinned constructor sources are machine740.cjs, its vendored TC109/core.cjs/encoders.cjs, and788's restricted keys788 adapter; their historical manifest hashes match. No nearby guessed constructor or source law was substituted.

Before any enumeration, all11 legal/impossible/parity/empty/shared-support cases passed real JSON parsing, legal tape replay, criterion, JSON round trip, actual first-match finalizer, rendered Markdown, rendered report parser and independent physical/certificate validation. All6 labels were rehearsed. Eleven mutations reject composition reversal, omitted inverse, forward-image preimages, unrestricted swaps, illegal self-swap padding, cap-as-proof, existential-as-likely, missing-as-zero, rendered probability substitution, false recovery credit and missing finalizer state. All4 exact retained788 frames and their10 completed/obstructed native replay tapes also passed before enumeration. No missing/failed control or late-control exemption occurred.

The frozen finite domain contains every S permutation at N0–5, every read subset, every F superset of that read bank, and every W subset. The independent implementation expands physical permutation breadth layers through exactly eight actual branch-admitted distinct-site swaps; merging equal endpoints exhausts tapes without treating their probabilities as equal. Every criterion verdict is compared. Across all supports there are197 final permutation endpoints and14928 breadth transitions;1365 branch/support configurations independently recover the move alphabet. Degenerate pools are retained as valid-word boundary cases, explicitly separated from the58176 total-defined frames.

|N|Frames|Letter verdicts|Simultaneously feasible|Impossible|
|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Totals: **965599 frames,1598018 letter verdicts, zero disagreement**;911788 positive tapes physically replayed. The intentionally incomplete fixed-preimage-only rule gives126377 false-positive frame verdicts on this domain, including omitted parity, missing escape and empty pair language. Pilot32479 frames passed both feasible/impossible separation and omitted-constraint detection; conservative full forecast {p['forecast_full_s_conservative']:.3f}s, actual {f['elapsed_s']:.3f}s. Finite absence is never used as a general theorem.

## Saved unconditional frame census

All4096 saved K0 frames were replayed through788's exact generated manifest, with2048EN/2048FI, original unit prior weights and all {len(c['saved_cycle_type_counts'])} saved cycle-type strata preserved. Key-file prefixes project S/read/regions only; packet, ciphertext, source and answer artifacts were not used. No replacement frame, source, ciphertext cohort, rejection campaign or support-size sweep was drawn.

|Prescribed support|Conclusive structural impossibility|Possible|Unresolved|Saved feasible-mass bounds|
|---|---:|---:|---:|---|
|14/13|4096/4096 (100%)|0|0|[0,0]|
|21/20|4096/4096 (100%)|0|0|[0,0]|

There are91625 individual universal fixed-preimage certificates. Each is independently replayed. The per-frame exact minima use formula decisions rather than a size search, with a predeclared100000-site-test decision ceiling per frame and separate physical witness verification. Every one of233472 accepted minimum-support tapes is independently replayed through physical cards and the actual vendored tape routine. This is a census of exposed saved frames, not fresh significance or a universal statement about future TC109 frames.

The nominal log2 count of ordered eight-pair proposal words changes by8A log2(w(w−1)/(83·82)) at a prefix minimum w=|WF|+2. Its saved range is {bits['minimum']:.6f} to {bits['maximum']:.6f} bits, mean {bits['mean']:.6f}. This excludes frame descriptions, retry coding, acceptance conditioning and PRNG seed entropy. It is neither accepted-key entropy nor recovered key bits; actual key bits removed remain0.

## Why the general label stays partial

The real generator is a deterministic32-bit seeded stream, not an iid source. Twenty-four correlated below() draws form one proposal; rejected attempts and accepted letters carry the same evolving state. A legal word's existence therefore does not establish its joint probability under that stream, the value of one-proposal acceptance, or success by100000 attempts. All positive language receipts keep acceptance_probability and cap_success_probability at NOT_MEASURED. Structural impossibility does give exact zero for the prescribed supports under every valid stream.

An executable exact finite decision procedure is supplied in seeded_decision794.cjs: enumerate the permitted initial states (one fixed trial state, or all2³² under an expressly uniform-state prior), replay actual draws and predicates, and carry state through the actual cap and letters. Partial ranges/budgets remain unresolved. Its independent supplied-stream replay matches the already-used RA12 constructor control exactly, with0 additional seeds/proposals/supports; no new campaign is run. The full literal-seeded characterization and feasible minimum upper bounds remain unproved. A conditional iid one-card M⁸ formula is given only as a mathematical reference in THEORY, never as an actual cap estimate.

## Validation, runtime and preservation

All real controls and the full finite domain were rebuilt in **empty task storage**; control receipts and the entire finite verdict CSV hash are identical. A separate Node parser joins every saved key trial/index, independently reconstructs S cycles and mandatory sets, replays every positive tape, checks every obstruction and minimum, and rechecks the nominal arithmetic. Scientific errors0; missing/censored saved frames0; STARTUP_STALL0; no relaunches. One delivery-only report writer stopped before writing because Counter omitted the empty-universe zero-impossibility key; the display now derives it from frames minus possible frames and checks any stored value. No scientific receipt or label changed. Every historical input/constructor hash and all4096 saved key-file hashes are preserved.

One serial numerical worker was used. The absolute owner Python ran through unchanged754 -I -S -B bootstrap, non-login pipes, entry markers/faulthandler and one-thread libraries; Node used --single-threaded --v8-pool-size=1 with inherited alarms disabled. Direct-child collection and actual SIGTERM forwarding through the launcher were proven before numerical work. Only newly created owned children/groups were addressed; no process inventory or historical helper was inspected or signalled. All completed watcher receipts are collected at delivery.

Operational qualification: the initial clang launcher compile did not explicitly override TMPDIR, so its transient compiler paths were not audited. Python/Node task temp/cache/bulk paths are task-local, bytecode is disabled, and the later scoped compile uses task-local TMPDIR. This does not change scientific code or measured outputs. No global installation, external acquisition/contact/post, game/login/save access, settings/power change, Eye read/hash/reconstruction, private fixture or historical answer access occurred. AGENTS.md is unchanged.

Stage/label receipts, generated hashes and exact regeneration commands are in results/k0_support_criterion_20261101/. Lane1 folds every pending handoff, including793 with its CONTROL_ORDER_MISSED qualification, into IDEAS before deletion. A clean delivery rebase also brought796: its FAILED_CONTROL budget-pilot stop and UNKNOWN production counts are preserved in the ledger/map, with no source census rerun. Existing map/brief updates are documentary; no family score or recovery-gate change is made.

## Ranked genuinely unbuilt follow-ups

These subjective cheapness scores are planning only, with no empirical credit. None is started.

{ideas}

NEXT: {NEXT}
'''
    (ROOT/'notes/K0_SUPPORT_CRITERION_20261101.md').write_text(text)

def ledger():
    fold_pending()
    ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text()
    summary='''The Eye messages remain unreadable on November 1.
We proved which card positions must be available for the unchanged K0 rule to admit a legal sequence of eight swaps, and checked nearly one million tiny artificial cases.
Every one of the 4,096 saved frames was impossible at both requested small support sizes.
The remaining question is how often the seeded generator reaches a legal sequence before its limit, so the overall result stays partial and earns no cipher or recovery credit.
Next, calculate a source-independent acceptance reference under an explicitly stated random-draw model while keeping the seeded-generator question separate.
'''
    section='''<!-- k0-support-criterion step794 -->
## Step794 — legal small supports for unchanged K0

|Date / Tier / ID|Hypothesis and test|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /794-criterion|Fixed read-preimage obstruction plus actual eight-step proposal reachability identifies feasible shared supports.|UNCLEAR overall / CRITERION_PARTIAL: complete constructive legal-word theorem; for well-defined pools≥2 each, iff P={p∈R:S[p]∈R}⊆WF. Empty/no-escape/two-site-parity boundaries explicit. Literal seeded-cap characterization remains partial. [Report](K0_SUPPORT_CRITERION_20261101.md).|
|2026-11-01 / Tier1 /794-finite|Independent exhaustive physical length-eight reachability agrees with every criterion verdict on frozen N0–5 domain.|965599 frames /1598018 letter verdicts,0 mismatches;911788 positive tapes replayed. Fixed-preimage-only mutant has126377 false-positive frames. Pilot32479 passes before full enumeration; finite absence is not a general proof.|
|2026-11-01 / Tier1 /794-census|Replay every unchanged saved788 frame with no new keys, sources or ciphertext.|4096/4096 structurally impossible at14/13 and21/20,2048EN/2048FI; saved feasible mass[0,0], no fresh significance.91625 obstruction certificates and233472 constructive minimum-support tapes independently verified.|
|2026-11-01 / Tier1 /794-minimum|Compute minimum supports without a support-size sweep.|Exact well-defined-generator language minima: arbitrary WF13–27/median20; orbit-prefix WF27–41/median41,WN2.2360/4096 require all41F. Literal seeded minima have certified lower bounds only; no feasible cap upper bound or likely-success claim. Nominal proposal description mean−454.988726 bits is not accepted-key entropy or recovered bits.|
|2026-11-01 / Tier1 /794-controls|Whole input/replay/criterion/JSON/finalizer/renderer/parser/validator chain before enumeration; empty rebuild after.|11 real fixtures,11 rejected mutations,6 labels,4 exact retained frames; full finite CSV byte-identical in empty storage, all4096 saved inputs/hash pins preserved. Child collection and interruption forwarding proved; zero startup stalls/errors. No Eye input/readable unknown text, family points, actual key bits or recovery credit.|
|2026-11-01 / Tier1 /794-next|Exact one-card acceptance kernel under an expressly iid reference, with actual seeded correlations kept separate.|UNBUILT;20min; subjective plausibility.95; cheapness×plausibility2.85; no work started or empirical credit.|

Historical788-U1 remains preserved as its then-unbuilt proposal;794 completes the legal-word theorem and leaves the literal seeded-cap question open. Step793's folded source audit retains CONTROL_ORDER_MISSED and supplies no retrospective control, family, cipher, key-bit or recovery credit.

'''
    first=text.find('<!--')
    assert first>=0
    rest=text[first:]
    if '<!-- k0-support-criterion step794 -->' not in rest:
        rest=section+rest
    ledger.write_text(summary+'\n'+rest)
    mpath=ROOT/'data/research-map.json';m=read(mpath)
    n=next(n for n in m['nodes'] if n['id']=='k0-source-side-lateness')
    if 'Step794 legal supports:' not in n['observed']:
        n['observed']+=' Step794 legal supports: CRITERION_PARTIAL overall; constructive complete eight-swap language theorem with exact finite agreement965599frames/1598018letters. Saved4096 K0 frames all structurally obstructed at14/13 and21/20. Well-defined-pool language minima arbitraryWF13–27/median20, orbit-prefixWF27–41/median41,WN2;233472 positive tapes/91625 obstructions independently replayed.'
        n['limits']+=' Step794 distinguishes legal-word existence from correlated seeded acceptance and cap success; literal seeded minima have only certified lower bounds, no feasible upper bound. Degenerate pool/empty/parity boundaries explicit. Saved census is not fresh significance. Zero new source/ciphertext cohorts, Eye access, family points, actual key bits or recovery credit. Initial compiler TMPDIR was not explicitly scoped; transient paths unaudited, subsequent runtime paths task-local.'
        n['evidence'] += [dict(path='notes/K0_SUPPORT_CRITERION_20261101.md',label='Step794 unchanged-law support theorem and saved-frame red-team'),
                          dict(path='results/k0_support_criterion_20261101/FINAL_LABEL.json',label='Step794 first-match partial label and zero credits')]
    if 'Step793 source audit:' not in n['observed'] and (D/'PENDING_FOLD.json').exists() and any('step793_' in x['path'] for x in read(D/'PENDING_FOLD.json')):
        n['observed']+=' Step793 source audit: all26624 accepted saved sources and5436 rejects replay; CONTROL_ORDER_MISSED for late rendered/parser/finalizer rehearsal, no781 regrade or new science credit.'
        n['limits']+=' Step793 remains descriptive with its late full-chain control qualification; handoff folding is documentation only.'
        n['evidence'].append(dict(path='notes/MAP_FREE_SOURCE_AUDIT_20261101.md',label='Step793 independent saved-source audit, control-order qualification retained'))
    if 'Step796 joint source filter:' not in n['observed'] and (D/'PENDING_FOLD.json').exists() and any('step796_' in x['path'] for x in read(D/'PENDING_FOLD.json')):
        n['observed']+=' Step796 joint source filter: FAILED_CONTROL budget pilot stops before production; forecast9680.761s exceeds8814.387s available before delivery reserve. Production0/9652 proposal replay and0/4096 accepted-source attribution remain UNKNOWN;15 source fixtures,79 faulty-consumer checks and24 rendered fixture tables are controls only.'
        n['limits']+=' Step796 obeyed its prospective budget stop; no actual companion-selection effect or source-census zero rate is estimated. UNKNOWN numerator bounds and historical781/793 control qualifications remain intact. Handoff integration is documentary, with no new research run or family/key/recovery credit.'
        n['evidence'].append(dict(path='notes/JOINT_SOURCE_FILTER_20261101.md',label='Step796 prospective budget-control stop; production counts unknown'))
    n['next']=NEXT
    mpath.write_text(json.dumps(m,ensure_ascii=False,indent=2)+'\n')
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step794](notes/K0_SUPPORT_CRITERION_20261101.md) derives the legal eight-swap support criterion for unchanged K0.

**CRITERION_PARTIAL.** Independent finite agreement covers965599 artificial frames. All4096 saved K0 frames are structurally impossible at14/13 and21/20 supports. The literal seeded generator's cap probabilities remain unresolved; no family, recovered-key or recovery credit follows.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: {NEXT}
''')
    checkpoint('ledger_delivery_complete',folded=read(D/'PENDING_FOLD.json') if (D/'PENDING_FOLD.json').exists() else [])

def meta():
    # Every Git subprocess inside the required checker inherits these per-command
    # settings; none is written to the user's persistent Git configuration.
    pairs=[('pack.threads','1'),('index.threads','1'),('core.preloadIndex','false'),('maintenance.auto','false'),('gc.auto','0')]
    os.environ['GIT_CONFIG_COUNT']=str(len(pairs))
    for i,(k,v) in enumerate(pairs):
        os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
    old=sys.argv[:];sys.argv=['scripts/build_research_map.py']
    try:runpy.run_path(str(ROOT/'scripts/build_research_map.py'),run_name='__main__')
    finally:sys.argv=old
    out,err=node(ROOT/'tests/test_research_map.cjs',timeout=60)
    (D/'generated/map_tests.log').write_text(out+err)
    print(out,flush=True)
    write(D/'MAP_CHECK.json',dict(status='PASS',builder='scripts/build_research_map.py',tests='tests/test_research_map.cjs',thread_pools=1))
    checkpoint('map_tests_complete')

def budget():
    pairs=[('pack.threads','1'),('index.threads','1'),('core.preloadIndex','false'),('maintenance.auto','false'),('gc.auto','0')]
    os.environ['GIT_CONFIG_COUNT']=str(len(pairs))
    for i,(k,v) in enumerate(pairs):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
    buf=io.StringIO();old=sys.argv[:];sys.argv=['scripts/check_artifact_budget.py']
    code=0
    try:
        with contextlib.redirect_stdout(buf),contextlib.redirect_stderr(buf):
            try:runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
            except SystemExit as e:code=e.code or 0
    finally:sys.argv=old
    out=buf.getvalue();print(out,flush=True)
    write(D/'ARTIFACT_CHECK.json',dict(status='PASS' if code==0 else 'FAIL',exit=code,output=out))
    assert code==0
    checkpoint('artifact_budget_complete')

def budget_verify():
    pairs=[('pack.threads','1'),('index.threads','1'),('core.preloadIndex','false'),('maintenance.auto','false'),('gc.auto','0')]
    os.environ['GIT_CONFIG_COUNT']=str(len(pairs))
    for i,(k,v) in enumerate(pairs):os.environ[f'GIT_CONFIG_KEY_{i}']=k;os.environ[f'GIT_CONFIG_VALUE_{i}']=v
    sys.argv=['scripts/check_artifact_budget.py']
    runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='report':report_note()
    elif mode=='ledger':ledger()
    elif mode=='meta':meta()
    elif mode=='budget':budget()
    elif mode=='budget_verify':budget_verify()
    else:raise ValueError(mode)
