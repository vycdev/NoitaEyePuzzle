"""Compact report/ledger/map receipts; no new scientific inputs or Eye access."""
from marathon7_20261029 import *
from collections import Counter
NEXT='Prove the eight-voice tracker\'s repeat-synchronization law and verify it on tiny exhaustive synthetic cases.'
def run():
    clock('Closeout before report/ledger');e=read('ENCODERS.json');assert e['status']=='COMPLETE';cat=read('CATALOG.json');p=read('PROBES.json');assert p['status']=='COMPLETE'
    controls=read('CONTROLS.json');assert controls['status']=='PASS';cheap=read('B_PROTOCOL.json')['cheap']
    rows=e['rows'];audit=[];book_counts=Counter();caps=Counter();doubles=0;characters=0
    for q in rows:
        for phase in ['pilot','cheap']+(['main'] if 'main' in q else []):
            a=json.loads((GEN/(q['id']+'_'+phase+'_statistics.json')).read_text());caps[phase]+=sum(r['counter_status']!='ok' for r in a);doubles+=sum(r['doubles'] for r in a);characters+=len(a)*1027;book_counts.update(str(r['book']['id']) for r in a)
            audit.append(dict(id=q['id'],phase=phase,n=len(a),roundtrips=sum(r['roundtrip'] for r in a),doubles=sum(r['doubles'] for r in a),counter_complete=sum(r['counter_status']=='ok' for r in a)))
    assert sum(a['n'] for a in audit)==1920 and not doubles
    failed=Counter(t for q in rows for t in q['failed_items'])
    summary=dict(built=12,new=6,counts=e['counts'],supplied_key_packet_roundtrips=1920,body_messages=1920*9,characters=characters,doubles=doubles,roundtrip_phases=audit,book_counts=book_counts,failed_items=failed,counter_caps=caps,all_four_probes='NO SIGNAL',eye_raw_reads=1,readable_Eye_text=False,key_fits=0,recovery_gate_credit=0,Tier2_promotions=0,card_sha256=(OUT/'FINGERPRINT_CARD.sha256').read_text().strip(),next_agent_only=NEXT)
    put('SUMMARY.json',summary)
    tsv=['id\tname\tnew\tverdict\troundtrip_packets\tcheap_flatness_median\tcheap_T_bc_median\tfailed_items']
    for q in rows:tsv.append('\t'.join(map(str,[q['id'],q['name'],q['scoped_new'],q['verdict'],q['roundtrips'],q.get('cheap',{}).get('flatness_median'),q.get('cheap',{}).get('T_bc_median'),','.join(q['failed_items'])])))
    (OUT/'ENCODER_TABLE.tsv').write_text('\n'.join(tsv)+'\n')
    (OUT/'PROBE_TABLE.tsv').write_text('id\tverdict\tobserved\traw_p\tcorrected_p\n'+'\n'.join('\t'.join(str(q[k]) for k in ['id','verdict','observed','raw_p','corrected_p']) for q in p['rows'])+'\n')
    limits=read('SCOPE.json');limits['deviations'][0]['detail']+=' The published passage-map note also exposed window/length metadata before the probe freeze;P4 is explicitly retrospective,not a heldout prediction.';put('SCOPE.json',limits)
    checks=read('SCALAR_ADAPTER_VALIDATION.json');pins=[]
    for path in ['scripts/mixing_dial_confirmation_20261029.cjs','results/mixing_dial_confirmation_20261029/SAMPLER.diff','scripts/isomorph_selection_matched_20261028.cjs','scripts/repetition_counter_20261029.cpp','scripts/redteam_detector_20261029.hpp','scripts/idea_marathon_6_null_20261029.cpp']:
        pins.append(pin(path))
    # Existing tracked sources must still be byte-identical to the launch commit.
    for q in pins:
        raw=subprocess.check_output(['git','show','4d3ee00a:'+q['path']],cwd=ROOT);assert hashlib.sha256(raw).hexdigest()==q['sha256']
    put('SOURCE_AUDIT.json',dict(status='PASS',historical_pins=pins,own_code=[pin(str(q.relative_to(ROOT))) for q in sorted((ROOT/'scripts').glob('marathon7*')) if q.is_file()],source_books=json.loads((ROOT/'results/mixing_dial_confirmation_20261029/PROTOCOL.json').read_text())['source_books'],data_root_read_only=str(DATA),historical_sources_unchanged=True,scientific_input_scope='Inherited source loaders hash9namedpublicbooks;synthetic worker blocks scratch/rawEye/map reads. Target raw read only in powered frozen C collector. Published receipt overexposure explicitly recorded in SCOPE.',independent_scalar_checks=checks['n']))
    diag=p['null_certification']['diagnostics'];maxr=max(v['Rhat'] for v in diag.values());miness=min(v['bulk_ESS'] for v in diag.values())
    T=next(q for q in rows if q['id']=='T01')['main']['card'];G=next(q for q in rows if q['id']=='G02')['main']['card']
    def item(card,k):return next(q for q in card['items'] if q['item']==k)
    table='\n'.join('| '+ ' | '.join([q['id'],q['name'],'yes' if q['scoped_new'] else 'extension',q['verdict'],str(q['roundtrips']),f"{q['cheap']['flatness_median']:.3f} / {q['cheap']['T_bc_median']:.3f}",', '.join(q['failed_items'])])+' |' for q in rows)
    probe_table='\n'.join(f"| {q['id']} | {read('PROBES_PROTOCOL.json')['probes'][i]['name']} | {q['observed']} | {q['raw_p']:.9f} | {q['corrected_p']:.9f} | {q['verdict']} |" for i,q in enumerate(p['rows']))
    note=f'''# Marathon 7: frozen fingerprint and deterministic probes — October 29, 2026

**No readable Eye plaintext appeared.** Twelve encoders, **six scoped new**, produce **3 KILL,9 PARTIAL,0 CANDIDATE,0 UNTESTABLE**. All **1,920 supplied-key nine-message packet round trips /1,971,840 characters** pass,with **zero adjacent doubles**. All four deterministic Eye probes give **NO SIGNAL**. No key/plaintext fit,owner recovery-gate credit,new cipher SIGNAL or Tier2 promotion.

## Scope,clock and freeze

Owner/orchestrator Tier1;original UTC start **2026-10-29T06:33:27Z**,hard cap10,800 awake seconds including delivery. The never-sleeping Mac charges the greater of UTC elapsed and a persistent venv-Python monotonic clock. Stage A freezes at485.436s (<1,200);Stage B runs conservatively487.697–2375.248s,**1,887.552s** (<7,200),including the interleaved Stage C interval;Stage C charges843.063–1957.815s,**1,114.752s** (<2,400). Final checks/Git remain charged. [Clock](../results/marathon7_20261029/CLOCK.jsonl).

The initial system-Python baseline and venv interpreter returned incompatible monotonic origins. One impossible931,943s reading falsely stopped before research;it is retained and explicitly invalidated in [CLOCK_ERRATA](../results/marathon7_20261029/CLOCK_ERRATA.json). Re-anchoring kept the original UTC start and charged the whole elapsed interval. Cause unknown;no power/event-log audit or setting change.

The frozen [card](../results/marathon7_20261029/FINGERPRINT_CARD.json) SHA256 is `{summary['card_sha256']}`. All13 receipt items reproduce:the six task decimals are published three-decimal displays,checked by rounding stored values;their unrounded stored independent calculations also agree within1e-9. Structure counts are exact published scalar projections. This is a receipt audit,not raw-target recomputation. [Audit](../results/marathon7_20261029/CARD_AUDIT.json).

Every scalar must contain the supplied Eye display in the128-plant inclusive central95% (inverse empirical CDF ranks4/125). Every structure item needs≥13/128 plants:passages≥18,extras≥13,max offsets≥4,scope8closures≥69,extras-dependent noncommuting failures≥119,and a timed triangle with≥25 agreeing distinct labels/zero failures. Any adjacent double kills. The119 endpoint excludes pairs both exact A–E;it is deliberately distinct from marathon6's broader128. Synthetic triangle means any three-distinct-message detected zero-offset triangle,not a fitted placement.

**Input-scope deviation:**published receipt/schema inspection exposed component memberships,window/length metadata and arrow fields beyond the task's listed scalar allowance. [SCOPE](../results/marathon7_20261029/SCOPE.json) lists the accesses,including the first GROUPOID relation print. No private fixture,historical plaintext answer or raw/cached Eye ciphertext was opened at that stage. No fitting followed;the raw Eye was read once only for the four powered frozen probes. This run does not claim literal scalar-only compliance or fresh/unexposed predictions.

## Controls and screening rules

All plants reuse unchanged step76 `totalEye(.6)`,nine pinned public books,exact opening tree and forced lags30/35;the iteration58 detector and length8 counter are preserved. Public corpora are read only from the main checkout. All cohorts are balanced English/Finnish and source-paired across encoders. No source/detector-outcome replacement occurs.

| Control | n | Flatness all central95% | T_bc central95% | Required outcome |
| --- | ---: | --- | --- | --- |
| m8 |128|115.038–217.838|6724.388–7760.592|both compatible;PASS|
| full XGAK |128|87.883–164.660|6594.816–7048.590|both compatible;PASS|
| shuffled full outputs |128|same pooled counts|descriptive|all six structure threshold frequencies0/128;PASS|

Both positive controls replay128/128 supplied keys and have0doubles. Full XGAK's other scalar card items b/T_b fail;they are reported,not substituted into the specified control gate. The shuffled negative has1,597doubles and fails all isomorph thresholds. One full-control closure count caps at3s;it remains unknown. The other109 full plants already exceed69closures,so uncertainty cannot alter its≥13 structure predicate.

An implementation mistakenly added128/128exact-counter completion to the written control gate and briefly reported STOP. Before any candidate catalog/plant,the [scope correction](../results/marathon7_20261029/CONTROL_GATE_SCOPE_CORRECTION.json) restored the written flatness/T_bc/null rule. Initial receipts remain preserved;no plants,seeds,card thresholds or protocol were changed. Initial native compilation missed `<numeric>`;a collector call raced the failed build. The384 generated packets were retained and scored after the include fix. The probe adapter's nested-main macro compile error was also corrected before any pilot/target score. No experimental encoder was repaired after seeing its results.

The32-plant power rule is separation from m8 or full on≥1 scalar (two-sided MW,Bonferroni12 per encoder),or every structure item in≥4/32. All12 pass by scalar separation. Cheap32fresh plants kill at any double,or a median outside the pooled published m4..full90% envelope expanded by its largest per-cell width:flatness **{cheap['flatness_accept_median'][0]:.3f}–{cheap['flatness_accept_median'][1]:.3f}**;T_bc **{cheap['T_bc_accept_median'][0]:.3f}–{cheap['T_bc_accept_median'][1]:.3f}**. Nine survivors get128fresh plants each. [Frozen B protocol](../results/marathon7_20261029/B_PROTOCOL.json),[catalog/overlap citations](../results/marathon7_20261029/CATALOG.json),[full numerical table](../results/marathon7_20261029/ENCODERS.json).

## Encoders

The six requested perspectives are used by one executor. Their historical novelty is qualified:Lua programming appeared in marathon3,and rotor conservation in marathon5. Thus these are six requested perspectives,**not six demonstrably new occupations**. Six actual mechanisms are new versus the cited exact IDEAS scopes;the other six are explicitly extensions. No worldwide novelty is claimed.

All12 are mechanically non-deck encoders. Their instantaneous bank is injective and excludes the previous output;L01/G01 instead use distinct nonzero increments1..82,while N01/N02 skip the previous face in disjoint pools of≥2. Consequently the finite-memory adjacent-double failure of marathon6 is avoided by construction. Exact decoders reconstruct the pre-emission state,identify the unique letter in its bank,and update using that letter. Every message resets.

| ID | Encoder | New | Verdict | Round-trip packets | Cheap medians flatness / T_bc | Full-card failures or cheap kill reasons |
| --- | --- | --- | --- | ---: | --- | --- |
{table}

Three cheap kills all fail T_bc;R02 also fails flatness. Seven partials fail most structure items. R01 fits every scalar but fails all six structural frequencies. T01 and G02 pass every structure threshold;neither is a complete candidate. Main G02 has1unknown capped closure count;the other qualifying exact plants suffice for its lower-bound frequency rule. Encoder pilot/cheap/main caps are **{dict(caps)}**;capped counts are never reported as exact. All cipher outputs are numeric synthetic arrays;no Eye decryption is attempted.

The strongest new partial,T01,eight-voice tracker,has structure hits **24/36/14/25/14/19 of128** in card order. Its all-position flatness95% is **78.023–148.497** (Eye155.447),b is **59.550–108.630** (Eye110.904). These misses remain failures;no retuning or regrading occurs. Two14/128 hits are close to the empirical13 threshold and do not prove a population10% rate. CANDIDATE count0 means there is no candidate key-bit claim. Catalog mechanical-bit bounds are parameter encoding upper bounds,not recovered entropy;no deterministic key restriction is inferred.

## Four deterministic probes

[Protocol](../results/marathon7_20261029/PROBES_PROTOCOL.json) and its hash freeze before raw Eye access. The pilot deliberately plants paired28-character copies,body-derived c0 indicators,alternating28/35clusters and one60-character cross-copy in **four fresh nine-message packets=36messages**. These are four independent packet-level sources,not32independent nine-message sets. Power uses the sum of four packet statistics against32,768 joint four-packet null draws;it does not establish a packet-level detection-rate guarantee.

All four pooled pilots pass:frozen P1p=.003021148;P2/P3/P4block p=1/32769. P4 additionally separates from512fresh m8 and512full plants,with128nonoverlapping four-packet reference sums per law (p=1/129 each). Independent Python/native feature collectors agree on all36pilot messages. No target parameter or key is learned.

Every null cohort has8chains×4096retained draws,burn262144,thin1024. All40chains (four pilot cases plus target) complete:**163,840 nine-message null packets**. Exact counts,protected openings/forks,no doubles and common relabelling of the five A–E blocks are checked on every draw. This conditional kernel does **not** preserve all18passages or sample final packets uniformly. Fresh rank/folded Rhat≤1.01 and bulkESS≥400 are required;all pilot/target endpoint and changed-position guards pass. Target maxRhat **{maxr:.6f}**,minbulkESS **{miness:.1f}**. This is empirical mixing certification,not a finite-time proof.

P1 aggregates paired-passage excess,common offsets across distinct E/W pairs and shared-label support;the last term is count-conditioned. P2 is exactly `c0 == body[OPEN+1]`,one fixed body-indicator relation. P3 tests free-position28/35adjacency and8-position clustering;rarity is fixed by the requested count-preserving null and has no inferential p. P4's primary length summary is the maximum;its full18-length histogram is descriptive. It is an upper-tail long/ragged-extension check,not a comprehensive test of every possible sharp cut-off.

| Probe | Meaning | Eye statistic | Raw composite p | Corrected p (four slots) | Verdict |
| --- | --- | ---: | ---: | ---: | --- |
{probe_table}

The Eye length maximum is34;the block null preserves a34-character core,so its upper-tail p is1. Against fresh m8/full references,the upper-tail p values are.748538012/.797270955. P4's composite-union p is the maximum of those and the block-null p. All four correction slots remain charged. Smallest attainable block raw/corrected p is1/32769 /4/32769;P4's512-reference corrected floor is4/513. [Results/diagnostics](../results/marathon7_20261029/PROBES.json),[power](../results/marathon7_20261029/PROBE_POWER_FINAL.json),[length profile](../results/marathon7_20261029/EYE_LENGTH_PROFILE.json).

All nine targets and many structure facts were historically exposed,and receipt overexposure is disclosed above. These are conditional known-target screens,no new independent structural break. NO SIGNAL does not exclude every reset,c0 role,label effect or cutoff law. Timed triangles/closures are positional identities,partial-map noncommutation need not imply noncommuting underlying actions,and the manufactured common source/copy law remains a material prior.

## Verification,preservation and delivery

The scalar adapter matches a separately implemented scalar-counter/math.fsum/scipy path on16synthetic control packets within1e-9. All1,920encoder packets replay supplied-key decoders,including192for each main survivor and64for each cheap kill. Frozen historical sampler/detector/counter/null sources match launch commit4d3ee00a byte-for-byte. No private fixture or historical plaintext answer was read/hashed/searched;no scratch traversal,unknown-key fit,game/saves/login,installation/download,contact,external research post,other-process intervention,settings,power/event logs or AGENTS growth occurred. Published-map input-scope deviations are not omitted from this statement.

At most two native compute children run concurrently with two waiting controller threads and the main controller (five workers/threads);all are awaited. V8/numerical pools are1. All temp/cache/bulk writes are repository-local under ignored generated storage. The isolated branch is `codex/marathon7-20261029`;main-checkout corpora are read only. [Source audit](../results/marathon7_20261029/SOURCE_AUDIT.json),[generated manifest](../results/marathon7_20261029/GENERATED_MANIFEST.json),[reproduction](../results/marathon7_20261029/REPRODUCE.md).

Pending idea rows are folded and removed if present;the ledger has a five-sentence plain-English daily summary and all Tier1rows. The existing fingerprint research-map node is updated. Map build/tests,staged artifact budget and delivery timing are in CHECKS/clock;Git history and final delivery give the commit. No second task is started.

NEXT: {NEXT}
'''
    (ROOT/'notes/MARATHON7_FINGERPRINT_20261029.md').write_text(note)
    ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();pending=[]
    for path in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        old+='\n\n'+path.read_text();pending.append(str(path.relative_to(ROOT)));path.unlink()
    put('HOUSEKEEPING.json',dict(pending_folded_and_deleted=pending,AGENTS_unchanged=True,notes_daily_summary_sentences=5))
    daily='\n'.join(['On October 29, 2026, we tested twelve artificial-message encoders against a fixed list of Eye patterns.','Six mechanisms were new in this repository, three failed the early checks, and nine matched only part of the list.','All 1,920 round trips worked without adjacent repeated symbols, but no encoder passed the complete list.','Four fixed checks on the Eye found no significant evidence for paired resets, the chosen first-symbol indicator, special behavior of labels 28 and 35, or unusually long passages.','No readable Eye text appeared, and the next task is to prove how the eight-voice tracker preserves repeated passages.'])
    lines=['## Marathon 7: frozen fingerprint — October 29, 2026','','Owner/orchestrator Tier1. [Report](MARATHON7_FINGERPRINT_20261029.md). Twelve encoders/six scoped new;3KILL/9PARTIAL/0CANDIDATE;1920exact supplied-key packet replays,0doubles. All four probes NO SIGNAL;no fit,recovery credit or Tier2. Receipt overexposure/control-stop correction/clock erratum explicitly preserved.','','| Date / tier / ID | Hypothesis and expected observation | Test | Result and numerical receipt | Limits |','| --- | --- | --- | --- | --- |']
    lines.append('| 2026-10-29 / Tier1 / IM7-card | A published fixed fingerprint supports new-encoder screening. |13scalar/count receipt checks;central95and>=13/128structure rule frozen before candidate plants. | NOTHING / auditPASS;hasha0fedbd6;both positive controls flatness/T_bc compatible;shuffled structure0/128. | Initial receipt inspection exceeded scalar-only allowance;383/384control counters exact,1UNKNOWN;extra unwritten stop corrected before catalog. |')
    for q in rows:
        idea=next(a for a in cat['ideas'] if a['id']==q['id']);hit=';'.join(f"{a['item']}:{a.get('hits','')}" for a in q.get('main',{}).get('card',{}).get('items',[]) if 'hits' in a)
        lines.append(f"| 2026-10-29 / Tier1 / IM7-{q['id']} | {q['name']};{'new scoped mechanism' if q['scoped_new'] else 'known-family extension'} should meet the card. |32pilot/32cheap{('/128main' if 'main' in q else '')};exact supplied decoder;frozen step76source/detector/counter. | UNCLEAR / {q['verdict']}: {q['roundtrips']}roundtrips,0doubles;cheap flat/T_bc{q['cheap']['flatness_median']:.3f}/{q['cheap']['T_bc_median']:.3f};failed{','.join(q['failed_items'])}. | Conditional9books/copy prior;no fit or family exclusion;[full card](../results/marathon7_20261029/ENCODERS.json). |")
    for q in p['rows']:
        lines.append(f"| 2026-10-29 / Tier1 / IM7-{q['id']} | {read('PROBES_PROTOCOL.json')['probes'][int(q['id'][1:])-1]['name']} departs from matched null. |36synthetic-message pooled power pilot;8x4096block null,burn262144,thin1024;four-slot correction. | NOTHING / {q['verdict']}:stat{q['observed']},rawp{q['raw_p']:.9f},correctedp{q['corrected_p']:.9f};null certified. | Known-target retrospective scope;five A-E blocks preserved,not all18;P3rarity invariant;P4upper maximum only. |")
    lines+=['',f'NEXT: {NEXT}','','## Previous daily summary and ledger','',old]
    assert '## Marathon 7: frozen fingerprint' not in old
    ledger.write_text(daily+'\n\n'+'\n'.join(lines))
    mp=ROOT/'data/research-map.json';data=json.loads(mp.read_text());node=next(n for n in data['nodes'] if n['id']=='fingerprint-catalogue')
    node['observed']+=' Marathon7:13item receipt card frozen;12nondeck encoders,6scopednew,3KILL/9PARTIAL/0CANDIDATE;1920supplied-key packet roundtrips/1971840chars,0doubles. All12pilot separation passes;9x128main. T01tracker passes6structure frequencies24/36/14/25/14/19of128,butflatnessall/b miss;G02also passesstructure butmisses3scalars. Four frozen probes powered on36synthetic messages;163840null packets,40complete chains,allguardsPASS. Eye correctedp1/1/.939790656/1:allNO SIGNAL. No readable Eye text or fit.'
    node['limits']+=' Marathon7:published receipt inspection exceeded scalar-only allowance;no fresh/unexposed target claim. Extra unwritten complete-counter control stop corrected before catalog;written required gate passes. One control/oneG02main closure UNKNOWN retained. Six requested roles include priorLua/rotor overlaps;6newmechanisms,not6newoccupations. Source-law counts empirical,not population guarantees. Pilot pools4nine-message packets,not32sets;null fixes counts/openings/fiveA-E,not all18. P3rarity unavailable,P4uppermaximumonly;no complete candidate,bit deduction,owner recovery credit orTier2.'
    node['next']=NEXT
    node['evidence'].append(dict(path='notes/MARATHON7_FINGERPRINT_20261029.md',label='Twelve no-double encoders,frozen card,four deterministic probes and scope corrections'))
    node['evidence'].append(dict(path='results/marathon7_20261029/SUMMARY.json',label='Compact encoder/probe counts and exact replays'))
    mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    manifest=[pin(str(q.relative_to(ROOT))) for q in sorted(GEN.rglob('*')) if q.is_file()]
    put('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(q['bytes'] for q in manifest),scope='Only this task-owned generated directory;no private/other-results scan. No bulk/executable committed.'))
    (OUT/'REPRODUCE.md').write_text('''# Reproduction

Python3.12,numpy,scipy;Node;clang++17. No additional packages were installed. Set numerical/V8 worker pools to1. Public nine-book paths/hashes are in SOURCE_AUDIT and the preserved step76 protocol. Set NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle;do not copy private or historical answer files.

Use a new isolated worktree at the delivered commit. Preserve the original tracked receipts;all commands below run only in the replica. Create results/marathon7_20261029/generated/{build,tmp,cache,logs}. Re-anchor the replica CLOCK_BASE to its new UTC/venv-monotonic start (never overwrite the original run's clock). Retain the committed scientific protocols/card/catalog and their hashes;do not rerun freeze methods or change seeds. Initialize replica C_STAGE_START at its own pre-probe elapsed time. Operational clock timestamps necessarily differ.

Exact commands from the replica root (Python path may be replaced by the same version):

```
PY=/Users/vycdev/eyeloop/venv/bin/python
$PY scripts/marathon7_20261029.py build
$PY scripts/marathon7_20261029.py controls
$PY scripts/marathon7_screen_20261029.py screen
$PY scripts/marathon7_probes_20261029.py prepare
$PY scripts/marathon7_probes_20261029.py power
$PY scripts/marathon7_probes_20261029.py references
```

Only a newly authorized fixed-probe replication may run `$PY scripts/marathon7_probes_20261029.py eye`;it reads raw Eye data once after the powered protocol. No Eye rerun was made in the original task. The original order interleaved C before candidate screens;disjoint namespaces preserve identical scientific inputs either way. The closeout script is not a scientific stage and should not be rerun over the original ledger.

Trials are in B_PROTOCOL/CATALOG/PROBES_PROTOCOL. Generator output opens with exclusive creation;do not erase or overwrite original artifacts. Worker commands and exact clock-bounded seed formulas are supplied by the Python controllers. Synthetic ciphertext arrays,detector windows,scalar values and non-capped exact counters reproduce deterministically. Three-second counter statuses/timings depend on hardware;caps stay UNKNOWN,not selected replacements. The block RNG uses the preserved seed202610290656+global_chain*1000003,global_chain=8*case+chain;pilotcases0..3,targetcase4. New collector source preserves the original kernel text.

Read-only audit can recompute the card from named stored scalar fields,compare16synthetic scalar adapters and verify historical source hashes against launch4d3ee00a. No private fixture or broad scratch/results scan is needed. Generated files/byte counts/hashes are in GENERATED_MANIFEST;all bulk arrays,logs and native binaries remain ignored.
''')
    clock('Closeout report/ledger/map edit checkpoint')
if __name__=='__main__':run()
