print('797_DELIVER_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common797 import *
from decimal import Decimal
import re,runpy
NEXT='Seek a checkable finite-state bound on actual seeded eight-swap acceptance, retaining all draw, attempt and letter-state correlations.'
def report():
    checkpoint('delivery_before');v=read(D/'VALIDATION.json');assert v['passed']
    finite=read(D/'FINITE.json');native=read(D/'NATIVE.json');controls=read(D/'CONTROLS.json');inputs=read(D/'INPUTS.json')
    import pipeline797 as P
    state=dict(failed_control=(D/'FAILED_CONTROL.json').exists(),late_control=False,input_missing=not inputs['complete'],incomplete=not finite['passed'],weak=False,slow=False,native_not_measured=not native['passed'])
    label=P.finalizer(state);assert label=='REFERENCE_COMPLETE'
    final=dict(label=label,state=state,reference_only=True,literal_seeded_status='PARTIAL',family_points=0,actual_key_bits=0,recovery_credit=0,
      control_order='all required initial controls passed before pilot/enumeration; no late exemptions',readable_Eye_text=False,
      native_frames=native['coverage'],finite_frames=finite['counts']['frames'],finite_letter_checks=finite['counts']['letters'])
    write(D/'FINAL_LABEL.json',final)
    table=[]
    for lang in ('en','fi'):
        x=native['summary']['language/'+lang];p=x['worst_letter_p'];ap=x['all_letter_one_proposal'];fail=v['all_letter_cap_failure_union_bounds'][lang]
        capexp=Decimal(fail['max_bounds'][1]).adjusted()+1
        table.append('|'+ '|'.join([lang,str(x['frames']),str(x['letters']),f"{Decimal(p['min_bounds'][0]):.9f}–{Decimal(p['max_bounds'][1]):.9f}",f"{Decimal(ap['min_bounds'][0]):.6E}–{Decimal(ap['max_bounds'][1]):.6E}",f"[1−10^({capexp}), 1]"] )+'|')
    note=f'''# Exact acceptance reference for unchanged eight-swap K0 — step797, lane1

No readable Eye text appeared or was sought. **{label}** applies only to the expressly independent uniform32-bit draw reference. The literal seeded acceptance and cap status stays **PARTIAL**. Zero automatic family points, actual key bits, recovery/gate credit or actual-input authorization.

The exact reference is

    q(x,y) = b_|W|(index(x)) × branch_count × b_|Y|(index(y)) / 2^96,
    M[z,w] = q(z,w)+q(w,z) for w≠z,
    M[z,z] = 1−Σ_(w≠z) M[z,w],
    p_a = Σ_(z outside R) (M^8)[S^-1(read[a]),z].

The ordered-pair sum includes all branch terms admitting the pair. Every random word is independent/uniform in0..2^32−1; the actual JavaScript floor, binary64 operations, branch comparison and list order are retained. The exact cross mass is **67316681/4294967296**, rather than an assumed exact decimal .015673386. The threshold integer is15673386; the neighboring actual draws give15673385/15673386 and true/false. Its binary64 bytes are7d7c2621af0c903f in little-endian order. Pool sizes≤83 have exact dyadic products; the1e9 branch draw is certified separately by monotonic boundary checks. [Frozen specification](../results/k0_acceptance_reference_20261101/SPEC.md) and [proof](../results/k0_acceptance_reference_20261101/THEORY.md).

The restricted788 reference uses the saved orbit-filtered WF followed by WN, with ordered y pools; unrestricted RA12 uses numeric x-site order and its original region order. Those floor-weight assignments are distinguished explicitly. Both pools must contain at least2 distinct legal sites. Empty/undefined pools are INVALID_DOMAIN and have no stochastic kernel. Actual swaps never use a self-swap to pad the tape.

Exchanging T entries gives T_j=T_(j−1)∘τ_j, hence T_j^-1=τ_j∘T_(j−1)^-1. This proves the tracked-card orientation and the acceptance formula for U=S∘T. The diagonal includes swaps that leave the tracked card untouched. Independent proposals give cap probability1−(1−p_a)^100000. Only separately stipulated mutually independent letter streams justify products over letters. Reported p values or a single-card endpoint marginal alone do not determine the accepted permutation distribution, its joint card/cycle law or key entropy. The complete q and iid assumptions do specify a full permutation law in principle; this native calculation does not propagate or measure that law or its entropy.

## Frozen controls and exact finite validation

Start **2026-11-01T05:05:50Z**; deadline08:05:50Z, delivery reserve begins no later than07:40:50Z. UTC elapsed is charged awake on this never-sleeping Mac. CLOCK.jsonl records before/after checkpoints for every stage. The physical observer was SHA-pinned at05:08:02Z before the marginal implementation existed. Constructor source had been read only to specify the real consumer; no prior proposed kernel implementation was consulted.

Before enumeration,12 named fixtures passed actual JavaScript pair extraction, inverse physical-card evolution, eight-step acceptance, JSON round trip, the actual first-match finalizer, Markdown renderer, rendered-number parser and separate validator. They cover unequal floor buckets, same/cross mass, untouched-card self-loop, an immovable target, two-site even parity, missing escape, empty/undefined pools and a legal rare escape, plus restricted/unrestricted ordering. All8 label branches were rehearsed;10 faulty consumers were rejected, including every requested orientation/pair/branch/padding/existence/seeded-cap mutant. Required late controls0; no late exemption. Controls completed05:11:45Z before the first pilot.

The frozen finite domain is N0–5, even/odd site regions, every ordered sublist of each region, every S permutation and every read subset. Full weighted physical permutations are propagated through eight actual transpositions, not a second one-card formula. All912 final weighted endpoints have even parity. The full result is **317317 frames,93696 valid domains,223621 INVALID_DOMAIN frames,233472 letter checks**, comprising201696 positive and31776 exact-zero acceptance values, with **zero differences**. The deliberately changed cross mass is detected and independently matched exactly. The two-site parity diagnostic remains a bare physical word in an invalid two-pool domain, never a stochastic reference.

The prescribed13957-frame pilot has12672 letter checks, both zero/positive acceptance, and a325.844s conservative full-plus-validation forecast. Full finite arithmetic took4.689s. No domain enlargement or outcome tuning occurred. Entire54,367,796-byte verdict CSV was rebuilt byte-identically in empty task storage; its SHA256 is67a043b1e0c19cd6d82540dcdb82348f1930e21bc15e63d6d1df01fc435fa776.

## All saved frames, without packets

All4096 S/read/region projections are independently reconstructed from794's exact named key files. All4096 saved key hashes, constructor/input pins, frame archive and historical receipt hashes match. All3973 saved cycle-type strata and2048EN/2048FI weights are retained. Both14/13 and21/20 supports are structurally impossible in4096/4096 frames;91625 fixed-preimage certificates are rechecked. Missing frames0 and both saved feasible-mass bounds[0,0]. No packet, ciphertext, source, answer or Eye file was opened.

For the quantitative native reference, the sole support is794's already defined per-frame minimum orbit-prefix WF with WN=2, in its exact saved order. This is **posthoc, frame-dependent descriptive arithmetic**, not a replacement prior, support optimization or constructed key law. No seed trial, RNG-state enumeration, cap simulation, key generation/rejection campaign, solver or new cipher cohort occurred. The first8 saved indices were fixed as the timing pilot; its full-plus-validation forecast1349.901s passed before all4096 were computed. No favorable subset substitutes for coverage.

|Language|Frames|Letters|Worst-letter p range, rounded|All-letter one-proposal product range, rounded|All-letter iid100000-cap probability, certified conservative bound|
|---|---:|---:|---:|---:|---:|
{chr(10).join(table)}

Every p has an exact numerator over2^768.100-digit directed arithmetic bounds p, cap failure, cap success and independent-letter products. The native table contains all116736 letter values;4017 descriptive groups cover pooled, language, prefix length, language×prefix and every saved cycle type. No group or value is missing; missing probability bounds are explicitly null for complete coverage and[0,1] for unmeasured pilot complements. Exact zeros and ones are distinguished from finite rounded endpoints. Decimal exponents preserve tiny positive cap failures; an upper cap endpoint1 is not asserted to be exact certainty.

Independent closeout reconstructs controls, full finite tables and frame projections in empty storage. It checks every native numerator via a separate weighted physical-transposition expectation recurrence and every cap-failure interval via directed125-digit **integer mantissa arithmetic**, without Decimal powers or the kernel implementation. It also independently checks all-letter products, normalization/positivity, inverse replay, reference-only labels, all116736 rendered numeric rows and all stratum tables. Validation mismatches0. More informative all-letter cap-failure bounds use maximum individual lower failure and the sum of upper failures; the displayed conservative power-of-ten bounds follow these certified bounds. Complete exact tables and hashes are in ignored task bulk; compact receipts are linked below.

Existence versus iid likelihood is resolved for this reference: positive-support legal words correspond to positive p in valid domains, but p is quantified separately and is never replaced by1. **Actual seeded feasibility remains open**: determine which24-word blocks occur on the actual32-bit orbit, their phase unions across100000 attempts, and the states carried between accepted letters under the specified initial-state/trial prior. None of the iid values establishes actual constructor success, seeded entropy, family odds, source-conditioned tie rates or recoverable bits.

## Runtime, preservation and delivery

One serial numerical worker and one-thread libraries were used. Absolute /Users/vycdev/eyeloop/venv/bin/python ran through unchanged754 -I -S -B, first-statement markers/faulthandler, non-login pipes and task-local caches/temp. Node used --single-threaded --v8-pool-size=1 with inherited alarms disabled. Compiler TMPDIR was explicitly task-local. Own-child interruption forwarding and collection passed before numerical work; all own handles/groups are collected at closeout. STARTUP_STALL0; startup relaunches0. No process inventory, inherited-helper intervention, global installation, system/power change or external action occurred.

Two pre-row implementation stops are recorded in REPAIRS: a missing isolated import locator, then an unsupported assumption that archive line order equals saved index. Both failed children were collected; the fixes use the explicit saved manifest index, uniqueness and complete0..4095 join. No scientific row, value, rule, input order or historical receipt changed. The import-only failed input launch was issued before polling the already-completed finite child; it performed no numerical work. All subsequent numerical stages were collected serially. These are entry/join repairs, not scientific control failures or late-control exemptions.

Lane1 folds only ready documentary pending handoffs. The795 handoff and the798 handoff brought by a clean delivery rebase are documentation only, with no dependency of this theorem or arithmetic. Step798's PILOT_TOO_SLOW and UNKNOWN production counts are preserved. Historical796 FAILED_CONTROL and793 CONTROL_ORDER_MISSED are preserved; AGENTS.md and historical receipts are unchanged. The ledger, short README and existing map node are updated, map builder/tests and staged artifact budget are run, then one-thread Git commit/push.

Receipts: [controls](../results/k0_acceptance_reference_20261101/CONTROLS.json), [finite](../results/k0_acceptance_reference_20261101/FINITE.json), [inputs](../results/k0_acceptance_reference_20261101/INPUTS.json), [native](../results/k0_acceptance_reference_20261101/NATIVE.json), [validation](../results/k0_acceptance_reference_20261101/VALIDATION.json), [label](../results/k0_acceptance_reference_20261101/FINAL_LABEL.json), [regeneration](../results/k0_acceptance_reference_20261101/REPRODUCE.md).

## Ranked unbuilt follow-ups

Subjective planning scores are60×plausibility/minutes; no follow-up is started and all receive zero empirical credit.

1. Checkable finite-state phase-set bound for actual24-word seeded acceptance, carrying attempt/letter correlations;60min, plausibility.80, score.800. UNBUILT.
2. Analytic mandatory-preimage count and orbit-prefix rank law under the unchanged frame prior, without drawing frames;60min, plausibility.75, score.750. UNBUILT.
3. Exact reachability for zero/one cross mass and disconnected/bipartite proposal graphs, counterfactual theorem only;45min, plausibility.50, score.667. UNBUILT.
4. Bounds on the reference accepted-permutation distribution from fixed marginals, with no seeded-entropy claim;60min, plausibility.60, score.600. UNBUILT.
5. Source-independent support-cut transport discriminant potentially visible in equality-only observations, without Eye fitting;90min, plausibility.60, score.400. UNBUILT.
6. Source-conditioned tied-return prediction from fixed book histories, pending queues and support overlap;90min, plausibility.50, score.333. UNBUILT.

NEXT: {NEXT}
'''
    (ROOT/'notes/K0_ACCEPTANCE_REFERENCE_20261101.md').write_text(note)
    # Actual finalizer and rendered final receipt, using saved exact letter values.
    first=json.loads((G/'native_full/probabilities.jsonl').open().readline())
    receipt=dict(name='saved_'+str(first['index']),domain='VALID',scope=first['scope'],seeded='PARTIAL',family_points=0,actual_key_bits=0,recovery_credit=0,cap_count=100000,
       letters=[dict(x,denominator=first['denominator']) for x in first['letters']])
    text=P.render([receipt],state)
    import validator797 as V
    V.validate_rows([receipt],text,state,label);(D/'FINAL_RENDERED_RECEIPT.md').write_text(text)
    checkpoint('report_complete',label=label)
def ledger():
    checkpoint('ledger_before')
    path=ROOT/'notes/IDEAS.md';old=path.read_text();_,tail=old.split('\n\n',1)
    daily='\n'.join([
      'No readable Eye text appeared, and the puzzle remains unsolved.',
      'We calculated an exact acceptance reference for eight swaps when every random number is drawn independently.',
      'The calculation agreed with a separate physical card model in 233,472 tiny letter tests and covered all 4,096 saved frames.',
      'The original small supports remain impossible, while probabilities at the saved minimum supports describe only this independent draw reference and give no cipher or recovery credit.',
      'The next task is to seek a finite state bound for the real seeded generator while preserving the correlations between attempts and letters.'])
    section='''<!-- k0-acceptance-reference step797 -->
## Step797 — exact independent-draw acceptance reference for unchanged K0

|Date / Tier / ID|Hypothesis and test|Result and scope|
|---|---|---|
|2026-11-01 / Tier1 /797-theorem|Retain actual floor buckets, branch threshold and pool ordering under expressly independent uniform32-bit draws.|REFERENCE_COMPLETE only for iid reference: exact ordered-pair q, stochastic tracked-card M, p=sum(M^8)[S^-1(read),outside R], cap1−(1−p)^100000. Independent-letter products only under separately stipulated streams; literal seeded status PARTIAL. [Report](K0_ACCEPTANCE_REFERENCE_20261101.md).|
|2026-11-01 / Tier1 /797-finite|Compare weighted full-permutation propagation with marginal arithmetic on frozen N0–5 domain.|317317 frames;93696 valid/223621 INVALID_DOMAIN;233472 letters,201696 positive/31776 zero;0 differences.912 even-parity endpoints; changed cross mass detected. Full CSV rebuilt byte-identically.|
|2026-11-01 / Tier1 /797-native|Reconstruct exact saved frames, then use only794's saved per-frame minimum orbit-prefix WF/WN2 descriptive reference.|4096/4096 frames,116736 exact p numerators and certified cap bounds;3973 cycle strata. Both original14/13 and21/20 supports remain impossible4096/4096;91625 obstructions, all hashes verified. No new keys, sources, packets, supports, RNG states or seed trials.|
|2026-11-01 / Tier1 /797-controls|Whole physical/JSON/finalizer/renderer/parser/validator chain before pilot, independent closeout after.|12 fixtures,10 rejected mutants,8 labels;0 required late controls. Empty rebuild, all native inverse-flow values, integer cap bounds and116736 rendered rows pass. Two pre-row entry/join repairs preserved;0 scientific mismatches/STARTUP_STALLs. All own children collected. Zero family points, actual key bits or recovery/gate credit; no readable Eye text.|
|2026-11-01 / Tier1 /797-next|Checkable finite-state phase bound for actual24-word acceptance, retaining carried RNG correlations.|UNBUILT;60min, subjective plausibility.80, cheapness×plausibility.800; no new seed campaign or empirical credit.|

Step794's iid-kernel proposal is now built only in its expressly substituted draw-law scope. Its literal seeded-cap question remains PARTIAL. Historical796 FAILED_CONTROL and793 CONTROL_ORDER_MISSED remain unchanged; no retrospective control or family credit.

'''
    folds=[]
    # Only completed documentary handoffs; never invoke their science.
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        assert p.name=='step795_IDEAS_ROWS.md','REVIEW_NEW_HANDOFF_BEFORE_FOLD'
        text=p.read_text()
        folds.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size))
        tail+='\n\n### Administrative fold: '+p.name+'\n\n'+text
    path.write_text(daily+'\n\n'+section+tail)
    for e in folds:(ROOT/e['path']).unlink()
    write(D/'PENDING_FOLD.json',dict(documentary_only=True,folded=folds,science_dependencies=[]))
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Step797](notes/K0_ACCEPTANCE_REFERENCE_20261101.md) proves and validates an exact acceptance reference for unchanged K0 under independent uniform32-bit draws.

**REFERENCE_COMPLETE; literal seeded status PARTIAL.** Weighted physical propagation agrees on233472 tiny letter checks. All4096 saved frames have exact reference probabilities at the previously defined prefix minima; both original small supports remain structurally impossible. These are descriptive reference values, with zero family, key-bit or recovery credit.

See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: '''+NEXT+'\n')
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='k0-source-side-lateness')
    node['observed']+=' Step797 exact acceptance: REFERENCE_COMPLETE for independent uniform32-bit draws only;317317 tiny frames/233472 letters,0 differences;4096 saved minimum-prefix frames/116736 letters exact, all hashes and both zero-support conclusions preserved. Literal seeded status PARTIAL; no readable Eye text.'
    node['limits']+=' Step797 is a posthoc saved-frame-dependent iid reference with actual floor buckets/list order/branch mass, not seeded feasibility or entropy; no seed/state enumeration, support optimization, new cohort, solver or Eye fit.12 full-chain fixtures/10 mutants/8 labels precede enumeration; independent integer cap and inverse-flow verification complete. Zero family/key/gate credit;796 FAILED_CONTROL and793 CONTROL_ORDER_MISSED preserved.'
    node['next']=NEXT;node['evidence'].append(dict(path='notes/K0_ACCEPTANCE_REFERENCE_20261101.md',label='Step797 exact iid reference; actual seeded uncertainty retained'))
    write(mp,data);checkpoint('ledger_complete',folded=len(folds))
def checks():
    if sys.argv[-1]!='budget':checkpoint('delivery_checks_before')
    args=['node','--single-threaded','--v8-pool-size=1','tests/test_research_map.cjs']
    if sys.argv[-1]=='map':
        sys.argv=[str(ROOT/'scripts/build_research_map.py')]
        runpy.run_path(str(ROOT/'scripts/build_research_map.py'),run_name='__main__')
    elif sys.argv[-1]=='tests':
        out,err=child(args,timeout=120);(D/'MAP_TESTS.txt').write_text(out+err);print(out,flush=True)
    elif sys.argv[-1]=='budget':
        sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
        runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
def close():
    checkpoint('close_before');collect_all()
    watches=[]
    for p in sorted(G.glob('*.watch.json')):
        r=read(p);assert r['collected'] and not r['stalled'];watches.append(dict(path=str(p.relative_to(D)),**r))
    write(D/'WORKER_CLOSEOUT.json',dict(all_collected=True,watches=watches,startup_stalls=0,relaunches=0,no_process_inventory=True))
    codefiles=[p for p in D.iterdir() if p.is_file() and p.suffix in ('.py','.cjs','.cpp')]
    codefiles += [D/'SPEC.md',D/'THEORY.md',D/'REPRODUCE.md']
    write(D/'FINAL_CODE_PINS.json',dict(files={p.name:dict(bytes=p.stat().st_size,sha256=sha(p)) for p in sorted(codefiles)},bootstrap=read(D/'RUNTIME.json')['bootstrap_sha256']))
    files=[]
    for p in sorted(G.rglob('*')):
        if not p.is_file() or any(x in p.relative_to(G).parts for x in ('tmp','cache')) or p.suffix in ('.log','.cpu') or p.name.endswith('.watch.json'):continue
        files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(D/'GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(x['bytes'] for x in files),scope='own task generated scientific/validation bulk only; no historical bulk mutation',regeneration='REPRODUCE.md'))
    checkpoint('close_complete',own_children_collected=True,generated_files=len(files))
def format_map():
    # Retain the existing JSON key order and UTF-8 formatting; change one node.
    current=read(ROOT/'data/research-map.json')
    raw,_=child(['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0','show','HEAD:data/research-map.json'])
    base=json.loads(raw);new=next(x for x in current['nodes'] if x['id']=='k0-source-side-lateness')
    old=next(x for x in base['nodes'] if x['id']==new['id'])
    existing={x['path']:x for x in old['evidence']}
    evidence=[]
    for item in new['evidence']:
        value=existing.get(item['path'],{});value.update(item);evidence.append(value)
    new['evidence']=evidence
    for k,value in new.items():old[k]=value
    (ROOT/'data/research-map.json').write_text(json.dumps(base,indent=2,ensure_ascii=False)+'\n')
    checkpoint('map_format_preserved')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='report':report()
    elif mode=='ledger':ledger()
    elif mode=='close':close()
    elif mode=='format_map':format_map()
    else:checks()
