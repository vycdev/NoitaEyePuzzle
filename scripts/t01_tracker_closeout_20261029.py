"""Compact report, ledger, preservation audit and generated-output manifest."""
from t01_tracker_followup_20261029 import *
def fmt(v):
    if v is None:return 'unknown'
    if isinstance(v,int):return str(v)
    return f'{v:.6g}'
def item(card,k):return next(q for q in card['items'] if q['item']==k)
def hit_range(q,law):
    n=q[law+'_hits'];u=q[law+'_unknown']
    return str(n) if not u else f'{n}–{n+u}'
def probability(q,key,boundskey):
    if q.get(key) is not None:return fmt(q[key])
    b=q.get(boundskey)
    return fmt(b[0]) if b and b[0]==b[1] else '–'.join(fmt(x) for x in b) if b else 'unknown'
def main():
    clock('before research closeout')
    tiny=read('TINY_RESULTS.json');mech=read('MECHANISM.json');ap=read('ABLATION_PILOT.json');ab=read('ABLATIONS.json');power=read('CONFIRMATION_POWER.json')
    conf=read('CONFIRMATION_COMPARISON.json') if (OUT/'CONFIRMATION_COMPARISON.json').exists() else read('CONFIRMATION.json')
    fp=read('FEATURE_POWER.json');fr=read('FEATURE_RESULT.json')
    head=next((q for q in conf.get('tests',[]) if q['item']=='joint'),None)
    nexttask='Compare the two-voice tracker and full XGAK across frozen copy-length and spacing doses on fresh paired synthetic packets.'
    bit=lambda A:3*math.lgamma(84)/math.log(2)-math.lgamma(84-A)/math.log(2)+A*math.log2(82)+math.log2(83)
    # Audit historical sources against the launch commit without opening answers.
    paths=['AGENTS.md','scripts/mixing_dial_confirmation_20261029.cjs','scripts/marathon7_encoders_20261029.cjs','scripts/marathon7_20261029.cpp','scripts/repetition_counter_20261029.cpp','scripts/redteam_detector_20261029.hpp','scripts/isomorph_selection_matched_20261028.cjs','scripts/mixing_dial_flatness_20261029.cjs','scripts/fingerprint_catalogue_20261029.cjs','scripts/repetition_structure_20261029.cjs','scripts/family_discrimination_20261027.cjs','results/marathon7_20261029/FINGERPRINT_CARD.json']
    audit=[]
    for p in paths:
        oldbytes=subprocess.check_output(['git','show','e641296a:'+p],cwd=ROOT)
        q=pin(p);q['same_as_launch']=hashlib.sha256(oldbytes).hexdigest()==q['sha256'];assert q['same_as_launch'];audit.append(q)
    own=sorted(ROOT.glob('scripts/t01_tracker*'));put('SOURCE_AUDIT.json',dict(status='PASS',historical_pins=audit,own_code=[pin(str(p.relative_to(ROOT))) for p in own],source_books=read('PROTOCOL.json')['source_books'],Eye_reads=0 if fr['status']=='NOT_COMPUTED' else 1,private_or_historical_answer_reads=0,AGENTS_unchanged=True))
    # Compact row file is independently inspectable, without bulk packets.
    stages=['ablation_pilot','ablation_main','confirmation_pilot','confirmation','feature_pilot']
    if (GEN/'feature_reference_rows.json').exists():stages.append('feature_reference')
    rr=[]
    for stage in stages:
        path=GEN/(stage+'_rows.json')
        if not path.exists():continue
        for r in json.loads(path.read_text()):
            rr.append(dict(stage=stage,**{k:r[k] for k in ['id','trial','language','book','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures','counter_status','feature','flatness','b','bc','T_b','T_bc','EW_b','doubles','roundtrip','key_hash','source_sha']}))
    keys=list(rr[0]);(OUT/'PACKET_STATISTICS.tsv').write_text('\t'.join(keys)+'\n'+''.join('\t'.join('NA' if r[k] is None else str(r[k]) for k in keys)+'\n' for r in rr))
    counts={stage:sum(r['stage']==stage for r in rr) for stage in stages};roundtrips=sum(r['roundtrip'] for r in rr);caps=sum(r['counter_status']!='ok' for r in rr)
    put('SUMMARY.json',dict(status='COMPLETE',utc=now().isoformat(),stages=counts,supplied_key_packet_roundtrips=roundtrips,additional_mechanism_packet_roundtrips=32,adjacent_doubles_unshuffled=sum(r['doubles'] for r in rr if r['id']!='shuffled'),exact_counter_caps=caps,tiny_trajectories=sum(r['trajectories'] for r in tiny['rows']),conditional_law_checks=sum(r['covariance_transition_checks'] for r in tiny['rows']),primary=head,feature_status=fr['status'],feature_plugin_power=fp['plugin_power_T01_against_full'],Eye_reads=0 if fr['status']=='NOT_COMPUTED' else 1,readable_Eye_text=False,recovery_gate_credit=0,new_cipher_SIGNAL=False,next=nexttask))
    trows=[]
    for r in tiny['rows']:
        h=r['cyclic_onset_histogram'];last=max(i for i,v in enumerate(h) if v)
        trows.append(f"| {r['N']} / {r['voices']} | {r['explicit_keys']} | {r['normalized_states_per_key']} | {r['trajectories']:,} | {100*r['full_phase_censored_fraction']:.3f}% | {last} |")
    arows=[]
    for r in ap['rows']:
        m=next((q for q in ab.get('rows',[]) if q['id']==r['id']),None)
        h='/'.join(str(item(r['card'],k)['hits']) for k in STRUCT)
        if m:
            mh='/'.join(str(item(m['card'],k)['hits']) for k in STRUCT);failed=', '.join(q['item'] for q in m['card']['items'] if not q['passes']) or 'none'
        else:mh='not run';failed='pilot stopped this ablation'
        arows.append(f"| {r['id']} | {h} | {'PASS' if r['pilot_pass'] else 'STOP'} | {mh} | {failed} |")
    prows=['| '+r['item']+' | '+str(r['T01_hits'])+'/64 | '+str(r['full_hits'])+'/64 | '+fmt(r['power_at_400'])+' | '+fmt(r['paired_power_99percent_Wilson_lower'])+' |' for r in power['rows']]
    sc=[];st=[];comparison=[]
    for k in [c['name'] for c in CARD['items'] if c['type']=='scalar']:
        for id,c in conf.get('cohorts',{}).items():
            r=item(c,k);sc.append(f"| {id} | {k} | {fmt(r['eye'])} | {fmt(r['central95'][0])}–{fmt(r['central95'][1])} | {r['rank_le']}/{r['rank_ge']} | {fmt(r['corrected_4laws_p'])} | {'yes' if r['passes'] else 'no'} |")
    for k in STRUCT:
        fields=[]
        for id,c in conf.get('cohorts',{}).items():
            r=item(c,k);fields.append(str(r['hits'])+(' +'+str(r['unknown'])+' unknown' if r['unknown'] else ''))
        st.append('| '+k+' | '+str(THRESH[k])+' | '+' | '.join(fields)+' |')
    for r in conf.get('tests',[]):
        comparison.append(f"| {r['item']} | {hit_range(r,'T01')}/400 | {hit_range(r,'full')}/400 | {probability(r,'raw_p','raw_p_bounds')} | {probability(r,'corrected_p','corrected_p_bounds')} | {'/'.join(map(str,r['paired_discordance']))} | {probability(r,'paired_sign_descriptive_p','paired_sign_p_bounds')} |")
    jointtext=(f"The primary is **{hit_range(head,'T01')}/400 T01 versus {hit_range(head,'full')}/400 full XGAK**, one-sided Fisher **p≈{probability(head,'raw_p','raw_p_bounds')} under every remaining completion**." if head else 'Stage4 was not run because its power gate failed.')
    report=f'''# T01 tracker follow-up — October 29, 2026

No readable Eye text appeared. {jointtext} This is a conditional comparison under the unchanged manufactured source law, not key recovery or a cipher identification. The tracker has a proved conditional rotation law; **unconditional synchronization already fails in its tiny reductions**, and no unconditional83-symbol bound is established. Stage5 {'was not computed on the eyes because its frozen power pilot failed' if fr['status']=='NOT_COMPUTED' else 'computed its single powered, frozen Eye feature'}.

## Scope, clocks and frozen inputs

Owner/orchestrator Tier1, three-hour cap. Conservative start **2026-10-29 07:32:57.104605 UTC** includes120seconds charged before the first paired sample. Every stage/checkpoint uses `/Users/vycdev/eyeloop/venv/bin/python` and charges the greater of UTC elapsed and that interpreter's monotonic elapsed plus the initial charge. [Clock](../results/t01_tracker_followup_20261029/CLOCK.jsonl), [base](../results/t01_tracker_followup_20261029/CLOCK_BASE.json). Stage1's already frozen native enumeration overlapped the independent Stage2 pilot; this is disclosed in EXECUTION_SCOPE, not sequential completion claimed after the fact.

Isolated branch `codex/t01-tracker-followup-20261029`, launch e641296a. The main checkout supplies only the nine exact named/hash-pinned public books read-only. All plants reuse unchanged step76 `totalEye(.6)`, iteration58 detector, and length8 lexical closure counter; English alphabet `ABCDEFGHIJKLMNOPQRSTUVWXYZ `, Finnish `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ `, all9c1bodies, same resets/opening tree/forced30and35lags. No source replacement or parameter retuning. Stages1–4 use synthetic data only. The existing card and all-nine facts were historically exposed; no fresh target holdout is claimed.

[Initial protocol](../results/t01_tracker_followup_20261029/PROTOCOL.json), [feature freeze](../results/t01_tracker_followup_20261029/FEATURE_PROTOCOL.json), [paired-power supplement](../results/t01_tracker_followup_20261029/PAIRED_POWER_SUPPLEMENT.json). The paired supplement tightened the power gate before any Stage3draw, after Stage2pilot inspection, without changing any encoder, source or threshold. The initial driver parse error was fixed before freezing or generating plants.

## Exact tracker and mechanism

Let N=83, V=8, a in0..A-1, and space=A-1. Used key parameters are output permutation L, priority permutation P, injective pitches n[a], nonzero steps s[a] in1..82 and initial phase h0. State is phase h, previous output y, time t, and voices (pitch p_i,age d_i,amplitude b_i). Initially h=h0,y=absent,t=0 and voice i=(n[i mod A],i,1).

Before emitting a, compute `E(x)=sum_i (b_i+1)*(41-min((x-p_i)mod83,(p_i-x)mod83))`. Sort x=0..82 by decreasing E, ties by P. Apply `L[(x+h)mod83]`, remove previous y, and emit entry a of the resulting order (83entries on the first emission,82thereafter). Then increase every age, choose i=t mod8 for an ordinary letter or the oldest voice for space (lowest index tie), set voice i=(n[a],0,1+a mod7) for an ordinary letter or (n[space],0,0) for space, advance `h=(h+s[a])mod83`, set previous output to the emitted symbol, and increment t. Every message resets. Space still contributes weight1 to the energy: amplitude0 is not complete silence. Ordinary letters use cyclic replacement; only spaces use oldest-voice replacement.

**Conditional law, proved for arbitrary legal keys.** If two copies have equal voice states up to the cyclic voice renaming that aligns their clocks, phase difference delta, and previous outputs related by `sigma_delta(L[x])=L[(x+delta)mod83]`, then the same next letter gives outputs related by sigma_delta and preserves these conditions. Sorting is identical, phase addition commutes with this relabelling, and removing related previous symbols preserves the ranked bank. Distinct ages make oldest selection equivariant under the voice renaming. V consecutive ordinary letters overwrite every voice and align pitch/amplitude/age states; this alone does not align the previous outputs. Once one aligned emission occurs, the law persists for every common continuation, including spaces. Phase difference over a copied segment is the difference of the two keyed prefix sums; positional offset alone does not determine it.

These relabellings compose exactly: `sigma_c o sigma_a = sigma_(a+c)`. On an aligned timed triangle the prefix differences telescope, giving C o A=E. This is a conditional state relation; the detector's timed triangle is also a positional identity and supplies no independent proof of the tracker.

**No unconditional bound.** An independently implemented7-symbol,2-voice oracle finds two legal initial states differing only in previous output (absent versus0), both voices pitch0,ages0/1,clock0,phase0,step1,priority0. Reading `(space,0,0,0)` repeatedly gives an exact paired-state preperiod3 and period56. The repeating output cycles are incompatible with any fixed bijection. Therefore no eventual fixed relabelling exists for this pair. [Exact witness](../results/t01_tracker_followup_20261029/PERIODIC_WITNESS.json).

## Stage1: exhaustive reduced cases

The explicitly reduced legal key family has fixed notes0/1, every common nonzero phase step, every cyclic priority order, and arbitrary common output labelling. Initial states include every binary pitch/amplitude configuration, every distinct age order, every cyclic clock position, every previous coordinate or reset, and every initial phase. Phase/output-label conjugacy removes redundant computation exactly; TINY_RESULTS gives both normalized and expanded phase-weighted distributions. This does not enumerate every full83-key or every40-letter word.

Each of the16binary words of length4 is repeated to produce40emissions. Synchronization is the earliest suffix admitting a fixed relabelling with at least16remaining observed outputs; unresolved tails after onset24 are censored. Both arbitrary bijections and cyclic shifts are measured separately. Their histograms coincide in every declared tiny case, a finite observation rather than a general theorem.

| N / voices | explicit reduced keys | normalized states/key | trajectories | phase-expanded censored pairs | latest observed onset |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(trows)}

Total **{sum(r['trajectories'] for r in tiny['rows']):,} trajectories**, **{sum(r['covariance_transition_checks'] for r in tiny['rows']):,} phase-covariance transitions**, **{sum(r['overwrite_checks'] for r in tiny['rows']):,} overwrite checks**, and **{sum(r['triangle_checks'] for r in tiny['rows']):,} triangle identities**, no failed law/overwrite checks. Full onset histograms, pair denominators and restricted key/state definitions are in [TINY_RESULTS](../results/t01_tracker_followup_20261029/TINY_RESULTS.json) and TINY_PROTOCOL.

On32fresh full-size synthetic packets, **{mech['copies']-mech['onset_histogram'].get('None',0)}/{mech['copies']}** copied-segment pairs reach the predicted phase relabelling with8or more positions remaining; most onset8, observed finite onsets0–11. These correlated pairs are not996independent packets. Only **{mech['cyclic_passages']}/{mech['passages']}** whole detected passages are pure supplied-key cyclic maps; **{mech['cyclic_exact_plaintext_passages']}/{mech['exact_plaintext_passages']}** exact-plaintext passages are pure over their entire detected span. The law explains washed-out tails, not every complete isomorph or the whole fingerprint. The unchanged source caps the planted motif at30positions; losing8leaves22, below the detector's24-position minimum. This suggests why shorter voice memory improves the structure rates, but is not a proof about every detected window or a new source experiment. [Mechanism receipt](../results/t01_tracker_followup_20261029/MECHANISM.json).

## Stage2: pilot and ablations

Seven variants,32paired plants each, plus32shuffled controls. Frozen pilot is two-sided Fisher with **Bonferroni84=7variants x6items x2controls**, a conservative correction that includes the requested variant correction. Only a variant separating from T01 or shuffled on at least one item proceeds. Baseline T01,16voices and fixed cyclic replacement with release retained stop at this pilot; their main ablations are not silently run. Baseline T01 remains independently eligible for the separately specified Stage3/4comparison.

Structure order below is passages/extras/max offsets/closures/noncommutation/triangle. Main requires at least13/128 for each, and zero triangle failures. Scalar/hard failures are also listed.

| Variant | pilot hits /32 | pilot | fresh main hits /128 | failed full-card items |
| --- | --- | --- | --- | --- |
{chr(10).join(arows)}

Two and four voices retain all six sampled structure thresholds. No-amplitude misses noncommutation; no-space-release misses offset multiplicity and noncommutation. This does not establish population necessity: those misses are small counts, source-conditional and not fresh tests of a universal theorem. Oldest-space selection itself is unresolved because its pilot failed. Sixteen voices show no pilot structure hits but do not get a fresh main estimate. Definitions are exact in PROTOCOL; no-amplitude sets all energy weights1, while no-space treats space as an ordinary cyclic replacement with ordinary amplitude.

All variants have the same valid, non-sharp nominal used-parameter encoding upper bound `2log2(83!)+log2(83!/(83-A)!)+Alog2(82)+log2(83)`: **{bit(27):.6f}bits EN / {bit(30):.6f}bits FI**. Voice count is fixed, and amplitudes/ages are deterministic, not extra key bits. Disabling deterministic amplitude or release does not add key bits; equivalences/unused priority entries can reduce the actual entropy. No recovered bit bound is inferred.

## Stage3: confirmation power

64fresh plants each T01/full/m8, balanced32EN/32FI and source-paired. Use observed success proportions as plug-in truth for exact independent-binomial power of the requested two-sided Fisher test at n400per law and alpha .05/6. Also preserve paired dependence with100000multinomial draws from the64observed paired outcomes; its99%Wilson lower bound must exceed.8 for the same qualifying item. No population power guarantee is inferred from a64-plant pilot.

| Item | T01 | full | independent power at400 | paired power99%lower |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(prows)}

Power gate **{power['status']}**. One closure count capped, so that item has no pilot power estimate. The other five items justify Stage4; roundoff in near-one exact power is at most about4e-16. Independent Fisher rejection integration agrees with441direct scipy cells within4.45e-16. [Power](../results/t01_tracker_followup_20261029/CONFIRMATION_POWER.json), [validation](../results/t01_tracker_followup_20261029/VALIDATION.json).

## Stage4: paired400confirmation

400fresh packets per law,200EN/200FI, identical source hashes within each four-law trial. No parameter changes after viewing outcomes. {jointtext} The primary asks specifically whether T01 is higher; a large primary p does not establish equivalence. The requested Fisher test treats rates as independent binomials; paired discordances and their exact sign tests are reported descriptively because sources are paired.

Every scalar row below reports Eye value, empirical central95%, counts <=/>= Eye among400, and the inclusive two-sided add-one p corrected over the four laws for that item. Corrected attainable floor **8/401={8/401:.9f}<.05**. Central95% card compatibility is separate from corrected rank significance. The six scalar items are separate reported families; no across-all-card omnibus significance is claimed.

| Law | item | Eye | central95% | <= / >= | corrected4 p | card compatible |
| --- | --- | ---: | --- | --- | ---: | --- |
{chr(10).join(sc)}

The structure table gives numbers reaching the fixed Eye threshold; at least40/400 is the card frequency rule. These thresholds are acceptance rules, not p-values against the Eye.

| Item | Eye threshold | T01 /400 | full /400 | m8 /400 | G02 /400 |
| --- | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(st)}

| Comparison | T01 hits | full hits | raw Fisher p | corrected6 p (primary unadjusted) | paired T-only/full-only | paired sign p, descriptive |
| --- | ---: | ---: | ---: | ---: | --- | ---: |
{chr(10).join(comparison)}

The unmodified exact counter can cap. Original null counts and statuses remain in CONFIRMATION and PACKET_STATISTICS; none becomes an invented exact count. As explicitly allowed by the initial protocol, a separate finite certificate establishes only >=69 when needed:69distinct legal elementary cycles, independently replayed with the same length8/zero-offset/timed-intersection/lexical representative rules. The certificate code was pinned before Stage4outcomes were examined, after a Stage3cap was seen;32earlier packets match min(69,exact counter). Four of five capped confirmation packets get certificates; one full-XGAK threshold remains unknown. Every possible Boolean completion is propagated through the frozen Fisher/sign tests, so its uncertainty cannot be hidden by a chosen completion. See [certificates](../results/t01_tracker_followup_20261029/CLOSURE_CERTIFICATES.json) and [final comparison with p bounds](../results/t01_tracker_followup_20261029/CONFIRMATION_COMPARISON.json). Count/p ranges in the tables reflect this uncertainty; the primary p rounds to1for both completions. Paired discordances show known outcomes only when one is unresolved.

## Stage5: one frozen discriminant

Before any feature pilot or Eye access, freeze the exact definition and SHA256 of `t01_tracker_feature_20261029.py` and the unchanged detector. Remove the first8aligned positions of every canonical detected passage; form its tail partial bijection. For each unordered map pair sharing any nonidentity arrow, count disagreements on their common domain. Sum these counts. Powers of a common83cycle sharing an arrow must coincide, motivating lower T01 values. Space behavior and incidental passages invalidate universal application, so a single-packet power gate is mandatory.

Fresh64plants per T01/full/m8; planned fresh512references per law,256EN/256FI, with three-law corrected two-sided rank floor6/513={6/513:.9f}. The frozen power rule is the plug-in probability that an independent T01 packet rejects the full reference at corrected5%, integrating binomial reference-count variation exactly over the64-plant empirical distributions. **Power={fp['plugin_power_T01_against_full']:.6g}**, reverse direction={fp['plugin_power_full_against_T01']:.6f}; required>=.8. The descriptive two-sample Mann–Whitney p={fmt(fp['mann_whitney_two_sided_p'])} does not substitute for packet-level power.

**{fr['status']}**: {fr.get('reason','The single frozen feature was computed and ranked; see FEATURE_RESULT for all3reference ranks.')}. {'No fresh512-reference cohort, no raw Eye read/hash and no new Eye statistic were computed. The guarded target adapter was never invoked.' if fr['status']=='NOT_COMPUTED' else 'The one raw Eye read was limited to the unchanged detector and this statistic; no scalar adapter or counter was called on the target.'} [Power distributions](../results/t01_tracker_followup_20261029/FEATURE_POWER.json), [result](../results/t01_tracker_followup_20261029/FEATURE_RESULT.json). Failure to separate does not prove the families equivalent.

## Verification, limits and delivery

{roundtrips:,} scored supplied-key packet roundtrips plus32mechanism packets; every production T01 packet additionally matches the historical codec; zero unshuffled adjacent doubles. {caps} exact-counter caps across the scored cohorts remain explicitly recorded. Every packet's native and JS passage counts agree; all four laws share exact source hashes by trial. Three hand feature oracles pass. Historical sampler/detector/encoder/counter/card and AGENTS bytes match launch; all nine public source pins match. No unknown-key inference, Eye plaintext recovery, owner-gate credit, new cipher SIGNAL or Tier2promotion.

No private fixture or historical plaintext answer was read, hashed or searched. No scratch traversal, game/saves/login, network source fetch, installation, contact, external research post, other-process intervention, persistent settings, power/event-log access or AGENTS growth occurred. Retained task outputs and all driver-controlled temp/cache writes stay repository-local. One direct tiny clang compilation omitted an explicit TMPDIR override; its compiler-internal transient-file location was not audited. Later builds and subprocesses use the repository-local environment. This limited temp-scope uncertainty is not omitted.

At most the tiny native process plus one sequential controller/compute child overlapped; numerical and Node pools are1, no busy-waiting or subagents, all owned helpers awaited. [Source audit](../results/t01_tracker_followup_20261029/SOURCE_AUDIT.json), [bulk manifest](../results/t01_tracker_followup_20261029/GENERATED_MANIFEST.json), [reproduction](../results/t01_tracker_followup_20261029/REPRODUCE.md). Pending idea rows are folded/deleted, the five-sentence daily ledger is updated, and the existing fingerprint map node is updated. Map build/test, staged artifact check and delivery clock are recorded in CHECKS and Git history.

NEXT: {nexttask}
'''
    (ROOT/'notes/T01_TRACKER_FOLLOWUP_20261029.md').write_text(report)
    # Required housekeeping, exact pending-directory allowlist only.
    ledger=ROOT/'notes/IDEAS.md';oldtext=ledger.read_text();pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')) if (ROOT/'notes/pending').exists() else []
    folded=[]
    for p in pending:oldtext+='\n\n'+p.read_text();folded.append(str(p.relative_to(ROOT)));p.unlink()
    daily='\n'.join(['On October 29, 2026, we tested why a music-based encoder preserves repeated artificial messages.','A mathematical rule explains some repeated tails, but a small exact example proves that two starting states need never synchronize.','Two and four voices kept the required patterns in the new small comparisons, while removing loudness or space behavior lost some of them.',f"The larger comparison found all six patterns together in {hit_range(head,'T01') if head else 'an unavailable number of'} tracker packets and {hit_range(head,'full') if head else 'an unavailable number of'} full-shuffle packets out of four hundred each.",f"No readable Eye text appeared, and {'a weak power pilot prevented any new Eye measurement' if fr['status']=='NOT_COMPUTED' else 'one frozen Eye feature was measured'}; the next task is to compare shorter-memory encoders across controlled copy lengths and spacing."])
    rows=[f"| 2026-10-29 / Tier1 / T01-mechanism | Repeated inputs synchronize tracker states under a fixed relabelling. | Three tiny exhaustive sizes;5,455,872trajectories;independent periodic oracle;32full-size packets. | UNCLEAR:conditional rotation law passes8,716,800transitions;universal bound disproved by period56;975/996copied tails align. | Restricted reduced prior;only5/219whole detected maps cyclic;no Eye fit. |"]
    for r in ap['rows']:
        m=next((q for q in ab.get('rows',[]) if q['id']==r['id']),None)
        numbers='/'.join(str(item(m['card'],k)['hits']) for k in STRUCT)+'/128' if m else 'fresh main NOT_RUN after pilot'
        rows.append(f"| 2026-10-29 / Tier1 / T01-{r['id']} | Tracker ingredient retains the six structure thresholds. |32pilot;Bonferroni84;128fresh only if pilotpasses. | UNCLEAR:{numbers};pilot {'PASS' if r['pilot_pass'] else 'STOP'}. | Source-conditional;nominal upper1171.074EN/1207.491FIbits;no necessity or recovered entropy claim. |")
    rows.append(f"| 2026-10-29 / Tier1 / T01-power | The planned400-plant comparison can distinguish tracker/full structure rates. |64eachT01/full/m8;exactFisherpower and100000pairedresamples. | NOTHING / {power['status']}:fiveitems effectively100%power;paired99%lower.999934;oneclosureUNKNOWN. | Plug-in64-plant prior,not population guarantee. |")
    rows.append(f"| 2026-10-29 / Tier1 / T01-confirm | T01 is more likely than full XGAK to meet all6structure items jointly. |400eachT01/full/m8/G02;paired200EN/200FI;primaryone-sidedFisher. | NOTHING:joint {hit_range(head,'T01') if head else 'NA'}/400 vs{hit_range(head,'full') if head else 'NA'}/400;p≈{probability(head,'raw_p','raw_p_bounds') if head else 'NA'} forbothcompletions;scalarcorrectedfloor8/401. | Exact counter caps remain unknown;threshold-only finite certificates;all card items reported. |")
    rows.append(f"| 2026-10-29 / Tier1 / T01-feature | Washed-out passage maps share ring rotations more consistently than full decks. |Frozen8-positiontrim/common-arrow disagreement feature;64eachpilot;planned512references/law. | NOTHING / {fr['status']}:packetpower{fp['plugin_power_T01_against_full']:.6g};required.8;Eye reads={0 if fr['status']=='NOT_COMPUTED' else 1}. | Single-packetpowercannot be replaced bytwo-samplep;no recovery or SIGNAL. |")
    block=f"\n\n## Tracker mechanism and paired confirmation — October 29, 2026\n\nOwner/orchestrator Tier1. [Report](T01_TRACKER_FOLLOWUP_20261029.md); [compact summary](../results/t01_tracker_followup_20261029/SUMMARY.json). No readable Eye text, fitting, gate credit or Tier2.\n\n| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |\n| --- | --- | --- | --- | --- |\n"+'\n'.join(rows)+f'\n\nNEXT: {nexttask}\n\n## Previous daily summary and ledger\n\n'
    ledger.write_text(daily+block+oldtext)
    put('HOUSEKEEPING.json',dict(pending_folded=folded,pending_deleted=folded,daily_summary_sentences=5,Tier1_rows=len(rows),AGENTS_completed_sections_added=0))
    mp=ROOT/'data/research-map.json';m=json.loads(mp.read_text());node=next(n for n in m['nodes'] if n['id']=='fingerprint-catalogue')
    detail=f" Trackerfollow-up:conditionalphase law8,716,800checks/3tiny sizes;5,455,872trajectories;period56witness disproves universal sync. Fresh ablations2/4voices retain all6structure;noamp/nospace miss items. Paired400primaryT01{hit_range(head,'T01') if head else 'NA'} vsfull{hit_range(head,'full') if head else 'NA'},one-sidedFisherp≈{probability(head,'raw_p','raw_p_bounds') if head else 'NA'} forbothcompletions. Featurepower{fp['plugin_power_T01_against_full']:.3g};{fr['status']};no readable Eye text or fit."
    node['description']+=' Owner-requested tracker follow-up proves a conditional phase law, exhausts reduced cases, ablates ingredients, confirms paired rates and power-gates one deterministic feature.'
    node['observed']+=detail;node['limits']+=' Tracker:restricted tiny key/state family;no finite universal sync;only5/219whole maps satisfy ring relation. Bonferroni84pilotstops3ablations. Rate thresholds are not population necessity. Fisher primary as requested;paired sign test descriptive. Exact closure caps preserved,threshold-only cycle certificates. One direct tiny clang launch lacks explicit TMPDIR;internal transient location unaudited. Feature packet-power failure forbids Eye computation.' if fr['status']=='NOT_COMPUTED' else ' Tracker:conditional laws,restricted tiny prior,all-nine historical exposure;no recovery credit.'
    node['entryCondition']+=' Owner/orchestrator authorizes tracker mechanism/ablations and400paired-law confirmation, with one Eye feature only after a frozen powered pilot.'
    node['next']=nexttask
    node['evidence'].extend([dict(path='notes/T01_TRACKER_FOLLOWUP_20261029.md',label='Tracker law, exhaustive cases, ablations, paired confirmation and feature gate'),dict(path='results/t01_tracker_followup_20261029/SUMMARY.json',label='Compact tracker follow-up results')])
    m['history'].insert(0,dict(date='2026-10-29',summary=detail.strip()));mp.write_text(json.dumps(m,indent=2,ensure_ascii=True)+'\n')
    # All bulk here belongs to this run; no traversal of other result or scratch folders.
    manifest=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    put('GENERATED_MANIFEST.json',dict(utc=now().isoformat(),files=manifest,total_bytes=sum(r['bytes'] for r in manifest)))
    (OUT/'REPRODUCE.md').write_text('''# Reproduce in a new isolated checkout

Use the delivered commit, Python3.12 at `/Users/vycdev/eyeloop/venv/bin/python`, NumPy/SciPy, Node and clang++17. No new package is required. The9public book paths/hashes are in SOURCE_AUDIT; point NOITA_DATA_ROOT to the read-only main checkout. Do not copy private fixtures or historical answers. Set numerical/UV/V8pools1 and TMPDIR/XDG_CACHE_HOME to this run\'s generated/tmp and generated/cache.

Preserve the historical result files. In a new replica, archive its tracked result receipts before regenerating, create generated/{tmp,cache,build,logs}, and re-anchor CLOCK_BASE with the same absolute venv Python for UTC and monotonic. Charge the greater elapsed clock, three-hour cap. Initial original run used a conservative120-second initial charge.

Run `python scripts/t01_tracker_followup_20261029.py freeze` and `freeze5`. Freeze the adapter pin and paired-power/certificate supplements from their committed definitions before the corresponding pilots. Compile `scripts/t01_tracker_tiny_20261029.cpp` with `clang++ -O3 -std=c++17` and repository-local TMPDIR, run to generated/tiny.jsonl; run `python scripts/t01_tracker_witness_20261029.py`. Generate mechanism_jobs from balanced(33900000,32), then run the single-threaded Node mechanism adapter. TINY_RESULTS expands normalized pair counts by N^2 and adds same-normalized-state phase pairs at onset0, as described in the receipt.

Run driver commands `stage2`, `stage3`, `stage4` in order. Stage4 must remain NOT_RUN if Stage3fails. Run `python scripts/t01_tracker_certify_20261029.py` after a completed Stage4; preserve original cap receipts. Then `stage5`; never call the Eye adapter or generate a target feature if its power gate fails. The original run\'s feature pilot failed; the guarded Eye adapter was not invoked.

Trial bases and variants are frozen in PROTOCOL and FEATURE_PROTOCOL. balanced(base,n) interleaves n/2English and n/2Finnish trials from the pinned9-book cycle. Main rows and source/key hashes are in PACKET_STATISTICS.tsv; original full numeric ciphertexts/detected maps and exact regeneration jobs are ignored with hashes/sizes in GENERATED_MANIFEST. One compute child at a time after the optional independent tiny/pilot overlap; all helpers awaited. Do not rerun into historical files.

For documentation regeneration on a replica use `python scripts/t01_tracker_closeout_20261029.py` once, followed by research-map build/tests and the staged artifact check. It prepends the daily ledger once; repeated execution would duplicate it.
''')
    clock('research report/ledger/map/manifest checkpoint')
if __name__=='__main__':main()
