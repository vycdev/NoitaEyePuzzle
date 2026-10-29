"""Compact delivery, preservation audit and ledger; no target access."""
from tracker_cyclic_embedding_20261029 import *
import csv
import io

NEXT='Calibrate an aligned-tail passage selector on fresh two-voice/four-voice tracker and deck plants, measuring map purity and packet-level power before any Eye use.'
def fmt(v):
    if v is None: return 'unknown'
    if isinstance(v,int): return str(v)
    return f'{v:.6g}'
def span(v): return '–'.join(fmt(x) for x in v)
def hittext(q): return str(q['hits']) if not q['unknown'] else span(q['hit_bounds'])
def item(c,k): return next(r for r in c['items'] if r['item']==k)
def bounds(q):
    if q.get('central95') is not None: return span(q['central95'])
    return '; '.join('['+span(x)+']' for x in q['central95_endpoint_bounds'])+' (endpoint bounds)'

def validate():
    clock('before independent final validation')
    protocol=frozen();power=read('PILOT_POWER.json');conf=read('CONFIRMATION.json')
    rows=read('CONFIRMATION_VALUES.json')
    # Independent implementation: compare every start in the full label set.
    def independent(H,S):
        maps=[]
        for h in H:
            f={}
            for t in range(8,h['length']):f[S[h['i']][h['start']+t]]=S[h['j']][h['other_start']+t]
            maps.append(f)
        v=0
        for i,f in enumerate(maps):
            for g in maps[i+1:]:
                has=False;different=0
                for x in range(83):
                    if x in f and x in g:
                        has |= f[x]==g[x] and f[x]!=x
                        different += f[x]!=g[x]
                        if g[x] in f and f[x] in g:v += f[g[x]]!=g[f[x]]
                if has:v+=different
        return int(v)
    packets=[json.loads(l) for l in (GEN/'pilot_packets.jsonl').read_text().splitlines()]
    saved=read('PILOT_VALUES.json')
    for p,r in zip(packets,saved):assert independent(p['H'],p['S'])==r['V']
    assert len(rows)==1200 and all(r['roundtrip'] for r in rows)
    for law in LAWS:
        a=[r for r in rows if r['id']==law]
        assert len(a)==400 and len({r['key_hash'] for r in a})==400
        assert conf['cohorts'][law]['languages']=={'en':200,'fi':200}
        assert not sum(r['doubles'] for r in a)
        assert summarize(a)==conf['cohorts'][law]
    for t in old.balanced(35100000,400):
        assert len({r['source_sha'] for r in rows if r['trial']==t})==1
    assert not (set(old.balanced(35000000,64)) & set(old.balanced(35100000,400)))
    # Direct multinomial enumeration of the two rank-tail events for small n.
    from scipy.stats import multinomial
    power_errors=[]
    for pl,pe,pg in [(0,.25,.75),(.2,.2,.6),(.45,.1,.45),(.5,0,.5)]:
        n=7;k=1;direct=0.
        for l in range(n+1):
            for e in range(n-l+1):
                g=n-l-e
                if min(l+e,g+e)<=k:direct+=multinomial.pmf([l,e,g],n,[pl,pe,pg])
        calc=binom.cdf(k,n,pl+pe)+binom.cdf(k,n,pg+pe)
        power_errors.append(abs(float(calc)-float(direct)))
    assert max(power_errors)<1e-12
    assert [k for k in range(401) if 6*(1+k)/401<.05]==[0,1,2]
    # Existing certificate independently replayed all witnesses during generation.
    certs=read('CLOSURE_CERTIFICATES.json')['rows']
    for c in certs:
        r=next(r for r in rows if r['trial']==c['trial'] and r['id']==c['id'])
        assert r['closures'] is None and r['counter_status']!='ok'
        if c['status']=='CERTIFIED':assert r['closure_certificate_lower_bound']>=69
    put('VALIDATION.json',dict(status='PASS',independent_pilot_V_checks=len(packets),
       exact_rank_tail_cutoff=[0,1,2],direct_multinomial_power_checks=4,max_power_error=max(power_errors),
       confirmation_rows=1200,source_paired_trials=400,unique_key_hashes_per_law=400,
       language_balance_per_law={'en':200,'fi':200},recomputed_card_summaries=3,
       disjoint_pilot_confirmation_trials=True,certificate_records=len(certs),Eye_statistic_recomputations=0))
    clock('independent final validation checkpoint')

def run():
    clock('before report/ledger closeout')
    p=frozen();pilot=read('PILOT_POWER.json');conf=read('CONFIRMATION.json');eye=read('EYE_RESULT.json')
    assert eye['status']=='NOT_COMPUTED'  # This run's observed power stop.
    rows=read('CONFIRMATION_VALUES.json');oracles=read('ORACLES.json')
    assert conf['status']=='COMPLETE' and oracles['status']=='PASS'
    validate()
    audit=[]
    for q in p['pins']:
        if q['path'].startswith('scripts/tracker_cyclic'):continue
        b=subprocess.check_output(['git','show',p['launch_commit']+':'+q['path']],cwd=ROOT)
        assert hashlib.sha256(b).hexdigest()==q['sha256']
        audit.append(dict(**q,same_as_launch=True))
    for q in p['source_books']:
        b=DATA/q['path'];assert sha(b)==q['sha256'] and b.stat().st_size==q['bytes']
    put('SOURCE_AUDIT.json',dict(status='PASS',historical_pins=audit,source_books=p['source_books'],
        new_code=[pin('scripts/'+n) for n in ['tracker_cyclic_statistic_20261029.py','tracker_cyclic_embedding_20261029.py','tracker_cyclic_eye_20261029.cjs','tracker_cyclic_closeout_20261029.py']],
        AGENTS_unchanged=True,Eye_raw_reads=0,Eye_raw_hashes=0,Eye_V_computations=0,
        private_or_historical_plaintext_answer_access=False,source_fetches=0,installs=0,
        scope='Only exact public source/protocol/script paths; no scratch/result-wide traversal. This run generated no candidate plaintext or unknown key.'))
    summary=dict(status='COMPLETE',utc=now().isoformat(),oracle_status=oracles['status'],
        primary_V=p['primary_V'],pilot=pilot,card=conf['cohorts'],Eye=eye,
        synthetic_packets=1456,supplied_key_roundtrips=1456,synthetic_characters=1456*1027,
        exact_counter_caps=sum(r['counter_status']!='ok' for r in rows),
        remaining_closure_threshold_unknown=sum(hits(r,'closures') is None for r in rows),
        readable_Eye_text=False,unknown_key_fits=0,recovery_gate_credit=0,new_cipher_SIGNAL=False,Tier2_promotions=0,
        next_agent_only=NEXT)
    put('SUMMARY.json',summary)
    # Compact row receipt retains sources/keys/results; the verbose JSON is bulk.
    keys=['id','trial','language','source_sha','key_hash','roundtrip','V','flatness','b','bc','T_b','T_bc','EW_b',
          'doubles','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures',
          'counter_status','closure_certificate_lower_bound']
    buf=io.StringIO();writer=csv.writer(buf,delimiter='\t',lineterminator='\n');writer.writerow(keys)
    for r in rows:writer.writerow(['NA' if r.get(k) is None else r[k] for k in keys])
    (OUT/'CONFIRMATION_VALUES.tsv').write_text(buf.getvalue())
    pt=[]
    for q in pilot['tests']:
        for c in q['comparisons']:
            pt.append(f"| {q['tracker']} | {c['deck']} | {fmt(c['tracker_against_deck'])} | {fmt(c['deck_against_tracker'])} |")
    vd=['| '+law+' | '+str(d['zeros'])+' | '+fmt(d['median'])+' | '+span(d['central95'])+' | '+str(d['max'])+' |'
        for law,d in pilot['distributions'].items()]
    scal=[];struct=[]
    for c in CARD['items']:
        k=c['name']
        if c['type']=='scalar':
            for law in LAWS:
                q=item(conf['cohorts'][law],k)
                scal.append(f"| {law} | {k} | {c['eye']} | {span(q['central95'])} | {q['rank_le']} / {q['rank_ge']} | {'PASS' if q['passes'] else 'FAIL'} |")
        elif c['type']=='structure':
            cells=[]
            for law in LAWS:
                q=item(conf['cohorts'][law],k);cells.append(hittext(q)+'; '+bounds(q))
            struct.append('| '+k+' | '+str(THRESH[k])+' | '+' | '.join(cells)+' |')
    cardlines=[]
    for law,c in conf['cohorts'].items():
        j=str(c['joint_hits']) if not c['joint_unknown'] else span([c['joint_hits'],c['joint_hits']+c['joint_unknown']])
        cardlines.append(f"| {law} | {'PASS' if c['passes'] else 'FAIL'} | {', '.join(c['failed']) or 'none'} | {j}/400 | {span(c['V']['central95'])} | {fmt(c['V']['median'])} |")
    elapsed=clock('report data ready')
    report=f'''# Tracker cyclic-embedding test — October 29, 2026

No readable Eye text appeared. The frozen cyclic-embedding proxy is **too weak at eye length**: neither tracker reaches the required80% packet-level power in either direction against either deck arm. **Stage4 was not run; Eye V and its corrected p-values are unavailable.** This leaves the published noncommuting Eye maps insufficient to reject these tracker variants through this detector/statistic. It does not establish compatibility or equivalence.

## Scope, freeze and clocks

Owner/orchestrator Tier1, three-hour measured awake cap including delivery. Conservative start **2026-10-29 08:16:55 UTC**. Charge the greater of elapsed UTC and the same venv-Python monotonic elapsed plus its initial charge; the Mac is owner-declared never sleeping. Report-data checkpoint **{elapsed:.3f}seconds**; final checks/Git continue under the same cap. [Clock](../results/tracker_cyclic_embedding_20261029/CLOCK.jsonl), [clock base](../results/tracker_cyclic_embedding_20261029/CLOCK_BASE.json).

Isolated branch `codex/tracker-cyclic-embedding-20261029`, launch `{p['launch_commit'][:8]}`. Stages1–3 used synthetic data only. All nine exact public book hashes, unchanged step79 encoders/key priors, step76 `totalEye(.6)`, iteration58 detector, reset/opening tree and forced30/35lags are retained. No baseline eight-voice T01 cohort was rerun. Published all-nine card, PMG-powers and F3 facts were prior knowledge; no fresh target holdout is claimed. No source/key-law tuning, outcome-based replacement or changed passage threshold.

The pre-plant [protocol](../results/tracker_cyclic_embedding_20261029/PROTOCOL.json) SHA256 is `{sha(OUT/'PROTOCOL.json')}`. The sole primary statistic source SHA256 is `{sha(ROOT/'scripts/tracker_cyclic_statistic_20261029.py')}`. There is no secondary statistic. The frozen target choice was a rerun of the unchanged detector, since tail trimming needs ordered occurrences; that adapter was never invoked and no raw/cached Eye packet or MAPS.json was read or hashed in this run.

## Stage1: one deterministic obstruction proxy

For each canonical detected passage (orientation i<j), discard its first8aligned positions and form the partial map f from the remaining symbol pairs, collapsing repeated arrows. For every unordered pair f,g, add:

1. The number of disagreements on their common domain, **only if** they share at least one nonidentity arrow.
2. The number of labels x at which both f(g(x)) and g(f(x)) are defined and differ.

V is the unnormalized sum. Each source label is counted once per map pair in each term; witnesses can overlap. Powers of one83cycle commute, and sharing any arrow fixes their exponent modulo83, so such a power family has V=0. This is a necessary-condition proxy, **not** an exact minimum deletion count or a sufficient cyclic-embedding test. V=0 can miss other obstructions. The eight-position trim is pinned even for2/4voices; spaces, unsynchronized previous outputs and incidental detected passages can still violate the conditional tracker law.

All three hand-built [oracles](../results/tracker_cyclic_embedding_20261029/ORACLES.json) pass:

| Oracle | Hand calculation | V |
| --- | --- | ---: |
| Full restrictions of shifts0,1,2,82 | Powers commute; shared arrows agree | 0 |
| f:0→1,1→2 and g:0→1,1→3 | One shared-arrow disagreement plus one commutator failure | 2 |
| f(x)=x+1,g(x)=2x modulo83 | Shared1→2;82disagreements plus83commutator failures | 165 |

The explicit tail-trim wrapper gives2despite conflicting discarded prefixes. Another256random partial-map cases match an independent83-label loop and are invariant under conjugate relabelling. All checks completed before the first new plant. Failure would have stopped the entire task.

## Stage2: packet-level power pilot

Fresh64packets per T_v2,T_v4,m8,full XGAK,32EN/32FI, shared source hashes per trial. Full XGAK is a separate historical key prior, not a proved infinite-m endpoint. Pilot distributions:

| Law | Zero V /64 | Median V | Central95% | Maximum V |
| --- | ---: | ---: | --- | ---: |
{chr(10).join(vd)}

As in step79 Stage5, use the64observed values as the empirical plug-in distribution for one independent packet and400iid reference packets. Integrate reference-count variability exactly. Inclusive two-sided add-one rank p is multiplied by3; rejection at corrected p<.05 means the smaller inclusive reference count is at most2. Power estimates are conditional on the empirical pilot, not population guarantees. Shared source pairing is preserved in generation; power integrates an independent target/reference comparison, not a paired two-sample test.

Forward means a tracker packet outside a deck reference; reverse means a deck packet outside a tracker reference. Both reference arms are reported. The frozen gate uses the smaller deck-arm power in each direction and allows either direction of either variant to open Stage4. In fact **every individual comparison also stays below.80**, so pooling/minimum choices do not change this stop.

| Tracker | Deck arm | Forward power | Reverse power |
| --- | --- | ---: | ---: |
{chr(10).join(pt)}

**Pilot FAIL: too weak at eye length.** Large median separation does not substitute for single-packet power. Sparse/zero-V deck packets and overlapping tails prevent the requested reliability. Stage3 still runs; no redefinition or alternative Eye statistic is substituted. [Pilot values](../results/tracker_cyclic_embedding_20261029/PILOT_VALUES.json), [exact power](../results/tracker_cyclic_embedding_20261029/PILOT_POWER.json).

## Stage3: fresh400-packet full-card confirmation

Fresh400packets per law,200EN/200FI, disjoint trial IDs from the pilot and identical source hashes within each three-law trial. The full marathon7card is scored unchanged. Scalar acceptance requires the published Eye display inside the inclusive inverse-empirical-CDF central95%, order statistics10and390at n400. At least40/400packets must reach each structure threshold; triangle also requires zero timed failures. These are fixed card acceptance rules, not p-values or universal cipher-family exclusions.

| Law | Entire card | Failed items | All six structure jointly | V central95% | V median |
| --- | --- | --- | ---: | --- | ---: |
{chr(10).join(cardlines)}

| Law | Scalar | Published Eye | Central95% | <= / >= Eye | Card |
| --- | --- | ---: | --- | --- | --- |
{chr(10).join(scal)}

Each structure cell gives threshold hits /400 followed by the empirical central95% of the numeric statistic. Closure intervals remain bounded/unknown where the exact counter capped.

| Structure item | Threshold | T_v2 hits; central95% | T_v4 hits; central95% | m8 hits; central95% |
| --- | ---: | --- | --- | --- |
{chr(10).join(struct)}

All three cohorts have **zero adjacent doubles in every packet**. The unchanged exact length8lexical closure counter keeps its3s/packet cap. Original capped exact counts remain null with their status preserved. The unchanged step79 certificate may prove only≥69through69distinct legal elementary cycles; every witness is independently replayed for length, orientation, unique lexical representative, zero net offset and nonempty timed overlap. Remaining unknown predicates propagate as hit/joint ranges, never failures or invented exact counts. There are **{summary['exact_counter_caps']}exact-counter caps** and **{summary['remaining_closure_threshold_unknown']}unresolved closure-threshold predicates**. [Certificates](../results/tracker_cyclic_embedding_20261029/CLOSURE_CERTIFICATES.json), [full card receipt](../results/tracker_cyclic_embedding_20261029/CONFIRMATION.json), [compact packet rows](../results/tracker_cyclic_embedding_20261029/CONFIRMATION_VALUES.tsv).

## Stage4: withheld by the frozen power gate

**NOT_COMPUTED.** Eye V, two-sided ranks and corrected p-values for T_v2,T_v4,m8 are unavailable; no cyclic-test REJECTED/COMPATIBLE verdict is assigned. The planned Bonferroni3attainable floor was **6/401={6/401:.9f}**. The full-card verdicts above use only historical published constants and fresh synthetic distributions. They must not be substituted for an unrun cyclic-embedding test. [Target stop receipt](../results/tracker_cyclic_embedding_20261029/EYE_RESULT.json).

## Verification, limits and delivery

All **1,456supplied-key packet roundtrips /1,495,312characters** pass (256pilot plus1,200confirmation); no unknown key or candidate Eye plaintext is fitted. Native/JS detector counts match on all1,200confirmation packets. Independent code recomputes V on all256pilot packets and all three card summaries;400source-pairing checks,400distinct key hashes per confirmation law, balanced language counts and disjoint pilot/main IDs pass. The rank-tail integration agrees with direct finite multinomial enumeration within{read('VALIDATION.json')['max_power_error']:.3g}. [Validation](../results/tracker_cyclic_embedding_20261029/VALIDATION.json), [preservation audit](../results/tracker_cyclic_embedding_20261029/SOURCE_AUDIT.json).

This is conditional on nine finite books and the manufactured copy/opening/source law. The proxy loses information and measures potentially dependent violations. Neither a failed power pilot nor scalar card incompatibility proves a whole tracker family impossible. No readable Eye text, recovery-gate credit, cipher SIGNAL or Tier2promotion occurs. The98%plus proven-equivalence owner gate is unchanged.

All task/temp/cache/bulk writes stay repository-local. No private fixture/historical plaintext answer, scratch traversal, game/saves/login, download/install, contact/external research post, other-process intervention, system/power setting or power/event log is accessed. One sequential controller plus one single-threaded Node/native child; numerical/UV/V8pools1, no subagents or busy waits, helpers awaited. Historical sources/receipts and AGENTS.md are unchanged. Pending idea rows are folded/deleted, the ledger has five plain-English daily sentences, and the existing fingerprint map node is updated. Checks and Git delivery remain charged to the same cap.

NEXT: {NEXT}
'''
    # Space prose quantities while preserving code hashes and scientific notation.
    parts=re.split(r'(`[^`]*`)',report)
    for i in range(0,len(parts),2):
        parts[i]=re.sub(r'(?<=\d)(?=[A-Za-z]{2,})',' ',parts[i])
    report=''.join(parts)
    for a,b in PROSE_SPACING.items():report=report.replace(a,b)
    (ROOT/'notes/TRACKER_CYCLIC_EMBEDDING_TEST_20261029.md').write_text(report)
    ledger=ROOT/'notes/IDEAS.md';oldtext=ledger.read_text();folded=[]
    for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        oldtext+='\n\n'+f.read_text();folded.append(str(f.relative_to(ROOT)));f.unlink()
    c2=conf['cohorts']['T_v2'];c4=conf['cohorts']['T_v4'];cm=conf['cohorts']['m8']
    daily='\n'.join([
      'On October 29, 2026, we tested whether repeated passages from two music-based encoders obey one shared circular ordering.',
      'The fixed test passed its three small examples, but its pilot could not distinguish individual artificial packets reliably enough to measure the Eye messages.',
      f"In four hundred new packets per encoder, all six structural patterns appeared together {c2['joint_hits']} times with two voices, {c4['joint_hits']} times with four voices, and {cm['joint_hits']} times with the deck model.",
      f"The complete pattern checklist {'passed' if c2['passes'] else 'failed'} for two voices, {'passed' if c4['passes'] else 'failed'} for four voices, and {'passed' if cm['passes'] else 'failed'} for the deck model.",
      'No readable Eye text appeared, and the next task is to identify aligned passage tails more accurately using artificial messages before any Eye measurement.'
    ])
    ledrows=[
      '| 2026-10-29 / Tier1 / TCE-oracles | Shared cycle powers yield zero trimmed-map obstructions. | Freeze one V before plants; three hand oracles, 256 independent and relabel checks. | NOTHING / PASS: V=0,2,165; wrapper=2. | Necessary proxy, not exact deletion distance; no Eye use. |',
      '| 2026-10-29 / Tier1 / TCE-power | One packet separates tracker and deck laws with >=80% power. | 64 fresh each T_v2/T_v4/m8/full; both rank directions, corrected3, planned400 reference. | NOTHING / FAIL: forward 0.00006936–0.00007406; reverse 0.70313–0.78284. | Too weak at eye length; Stage4 NOT_COMPUTED, Eye reads=0. |'
    ]
    for law,c in conf['cohorts'].items():
        h='/'.join(hittext(item(c,k)) for k in STRUCT)
        ledrows.append(f"| 2026-10-29 / Tier1 / TCE-{law} | Frozen tracker/deck law meets the full fingerprint at n400. | 200 EN/200 FI, source-paired, unchanged card/sampler/counter. | UNCLEAR / {'PASS' if c['passes'] else 'PARTIAL'}: six hits {h}; joint {c['joint_hits']}+{c['joint_unknown']} unknown /400; failures {', '.join(c['failed']) or 'none'}; zero doubles. | Nine-book manufactured prior; capped closure uncertainty retained; no universal family exclusion or recovery credit. |")
    block='\n\n## Tracker cyclic-embedding test — October 29, 2026\n\nOwner/orchestrator Tier1. [Report](TRACKER_CYCLIC_EMBEDDING_TEST_20261029.md); [summary](../results/tracker_cyclic_embedding_20261029/SUMMARY.json). No readable Eye text or unknown-key fit.\n\n| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |\n| --- | --- | --- | --- | --- |\n'+'\n'.join(ledrows)+'\n\nNEXT: '+NEXT+'\n\n## Previous daily summary and ledger\n\n'
    ledger.write_text(daily+block+oldtext)
    put('HOUSEKEEPING.json',dict(pending_folded=folded,pending_deleted=folded,daily_summary_sentences=5,Tier1_rows=len(ledrows),AGENTS_sections_added=0))
    mp=ROOT/'data/research-map.json';m=json.loads(mp.read_text());node=next(n for n in m['nodes'] if n['id']=='fingerprint-catalogue')
    detail=' Tracker cyclic test: frozen eight-position tail proxy sums shared-arrow disagreements and defined commutator failures; oracles0/2/165 pass. Fresh64 per2/4voice/m8/full, forward power0.00006936–0.00007406,reverse0.70313–0.78284; all below80%, Eye NOT_COMPUTED. Fresh400 each2/4voice/m8; '+ '; '.join(f"{law}:joint{c['joint_hits']}+{c['joint_unknown']}unknown,failed={','.join(c['failed']) or 'none'}" for law,c in conf['cohorts'].items())+'. No readable Eye text or fit.'
    node['description']+=' Owner-requested cyclic-embedding follow-up freezes a trimmed-map obstruction proxy, tests both packet-power directions, and confirms two/four voices and m8 at400 per law.'
    node['observed']+=detail
    node['limits']+=' Cyclic proxy is necessary only; conditional synchronization and incidental maps prevent a universal invariant. Both packet-power directions fail80% for both deck arms, forbidding new Eye V. Full-card conclusions are conditional on the unchanged nine-book source prior; capped closure predicates retain bounds.'
    node['entryCondition']+=' Owner authorizes synthetic cyclic-proxy power and n400 card confirmation; only a passing power gate permits one new Eye V.'
    node['next']=NEXT
    node['evidence'].extend([dict(path='notes/TRACKER_CYCLIC_EMBEDDING_TEST_20261029.md',label='Cyclic embedding proxy, power stop and n400 tracker/deck card'),dict(path='results/tracker_cyclic_embedding_20261029/SUMMARY.json',label='Compact cyclic-embedding results')])
    m['history'].insert(0,dict(date='2026-10-29',summary=detail.strip()));mp.write_text(json.dumps(m,indent=2,ensure_ascii=True)+'\n')
    # Only newly generated bulk is relocated; historical receipts never move.
    (OUT/'CONFIRMATION_VALUES.json').rename(GEN/'confirmation_values_full.json')
    manifest=[dict(path=str(f.relative_to(ROOT)),bytes=f.stat().st_size,sha256=sha(f)) for f in sorted(GEN.rglob('*')) if f.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(q['bytes'] for q in manifest),
        verbose_rows_relocated='CONFIRMATION_VALUES.json -> generated/confirmation_values_full.json after Stage4 decision; TSV retains compact committed receipt'))
    (OUT/'REPRODUCE.md').write_text('''# Reproduce in a new isolated checkout

Use this delivered commit with Python3.12/NumPy/SciPy, Node and clang++17; no installation needed. The exact9public books are pinned in PROTOCOL.json. Read those books only from NOITA_DATA_ROOT (the original read-only main checkout). Never copy private fixtures or historical answers. No broad result/scratch traversal is needed.

Preserve historical receipts. In a fresh replica, archive only its task result receipts, create results/tracker_cyclic_embedding_20261029/generated/{tmp,cache,build,logs}, and re-anchor CLOCK_BASE.json with the absolute venv Python, current UTC/monotonic_ns/initial_seconds0/cap_seconds10800. The original start was08:16:55UTC with initial131.547916seconds conservatively charged before clock anchoring. Environment pools are1; driver exports repository-local TMPDIR/cache and uses Node single-thread flags.

Run the absolute venv Python on scripts/tracker_cyclic_embedding_20261029.py commands stage1, stage2, stage3, stage4 in order. Stage1 freezes all scientific code/source/card hashes and checks the three0/2/165oracles before any plant. Stage2 uses balanced(35000000,64), Stage3balanced(35100000,400), unchanged step79 worker. Both deck arms must reach80% in the same rank direction for one tracker; otherwise Stage4writes NOT_COMPUTED and must never call the Eye adapter. The original gate failed in every individual comparison. Do not tune/reseed the delivered cohort after seeing outcomes.

Stage3retains each exact counter cap and invokes only the historical independently replayed >=69closure witness certificate. Each packet has a3second exact-counter cap and3second certificate cap. All1200packets remain in summaries. Driver initially writes verbose CONFIRMATION_VALUES.json, then the closeout moves this new bulk to generated/confirmation_values_full.json and commits CONFIRMATION_VALUES.tsv. Full packets/jobs/verbose rows/build logs/executable have sizes and SHA256in GENERATED_MANIFEST; no binaries or bulk plaintext are committed.

After the original failed-power run, python scripts/tracker_cyclic_closeout_20261029.py run performs independent synthetic-only validation, report/ledger/map updates and generated manifest. It is a once-only closeout and intentionally requires NOT_COMPUTED; it never calls the target adapter. Run research-map build/tests and staged artifact budget, then commit/push under the same3hour cap. No new research after delivery.
''')
    clock('report/ledger/map/manifest closeout checkpoint')

PROSE_SPACING={
    'required80':'required 80','Stage1':'Stage 1','Stage2':'Stage 2','Stage3':'Stage 3','Stage4':'Stage 4',
    'Tier1':'Tier 1','step79':'step 79','step76':'step 76','iteration58':'iteration 58',
    'forced30/35':'forced 30/35','first8':'first eight','one83 cycle':'one 83-cycle',
    'modulo83':'modulo 83','for2/4 voices':'for two and four voices',
    'shifts0,1,2,82':'shifts 0, 1, 2, 82','Shared1→2;82':'Shared 1→2; 82',
    'plus83':'plus 83','gives2':'gives 2','Another256':'Another 256',
    'independent83-label loop':'independent loop over 83 labels','Fresh64':'Fresh 64','Fresh400':'Fresh 400',
    'XGAK,32 EN':'XGAK, 32 EN','the64':'the 64','and400':'and 400','by3;':'by 3;',
    'most2.':'most 2.','below.80':'below 0.80','n400':'n=400','central95%':'central 95%',
    'statistics10 and390':'statistics 10 and 390','least40/400':'least 40/400',
    'length8':'length 8','its3s/packet':'its 3 s/packet','only≥69 through69':'only ≥69 through 69',
    'Bonferroni3':'Bonferroni-3','plus1,200':'plus 1,200','all1,200':'all 1,200','all256':'all 256',
    ';400':'; 400',',400':', 400','within2.22e-16':'within 2.22e-16','The98%plus':'The 98% plus','pools1':'pools 1'
}
if __name__=='__main__': globals()[sys.argv[1]]()
