"""Compact owner handoff and generated-only manifest."""
from ck1144_common import *

def readable_prose(text):
 replacements={'andu':'and u','Python3':'Python 3','Tier2':'Tier 2','Tier1':'Tier 1','m69queue':'`m69_queue_1082`','paidbits':'paid bits','namingbits':'naming bits','mechanicalbits':'mechanical bits','keymenu':'key menu','allnullschangeinsidetheirtestedhorizons':'all nulls change inside their tested horizons','andbody':'and body','generated/ck1144and':'`generated/ck1144/` and','a3emission core':'a core of three emissions','previous-last-glyph dependencies':'carry-source glyph dependencies','Originalc0':'Original c0','originalc1':'original c1','originalc0':'original c0','settingK0':'setting K0','RXmultipliers':'RX multipliers','RXfirst-source':'RX first-source','RXpairs':'RX pairs','RXcarry-family':'RX carry-family','Fwith':'F with','all four reset packets encrypted with the same keys and sources':'all four reset packets encrypted with the same keys and sources'}
 for a,b in replacements.items():text=text.replace(a,b)
 lines=[]
 protected=r'(`[^`]*`|\[[^]]*\]\([^)]*\)|\b[0-9a-f]{64}\b|\d{4}-\d{2}-\d{2}T[\d:.+Z-]+|\b\d+(?:\.\d+)?[eE][+-]\d+\b|\b[A-Z][A-Z0-9_]*\b|\b[caktuv]\d+\b)'
 for line in text.splitlines():
  parts=re.split(protected,line)
  for i in range(0,len(parts),2):
   q=parts[i]
   q=re.sub(r'(\d)([a-zA-Z])',r'\1 \2',q)
   q=re.sub(r'\b([A-Za-z]+)(\d)',lambda m:m[0] if m[1] in ['log','ck'] or m[1].isupper() else m[1]+' '+m[2],q)
   q=re.sub(r',(?=\w)',', ',q)
   q=q.replace('andbody','and body').replace('83 ary','83-symbol').replace('c 0','c0').replace('c 1','c1')
   parts[i]=q
  lines.append(''.join(parts))
 return '\n'.join(lines)+'\n'

def run():
 clock('stage6_closeout_before');assert read(R/'SOLVER_CONTROLS1144.json')['status']=='PASS';proof=read(R/'OPENING_PROOFS1144.json');kill=read(R/'KILL_TABLE1144.json');power=read(R/'POWER1144.json')['rows'][0];gate=read(R/'OWNER_GATE1144.json')['rows'][0];eye=read(R/'EYE_VERDICTS1144.json')['rows'][0];replay=read(R/'SEED_REPLAY1144.json');reen=read(R/'REENCRYPTION1144.json');fresh=read(R/'FRESHNESS1144.json');budget=read(R/'COUNTGATE1144.json')['reports']
 next_task='Build a COUNTGATE-cleared final-deck carry host with a source law that produces the opening tree, then establish fresh synthetic recovery power.'
 verdicts={(r['host'],r['variant']):r for r in kill['rows']};pending=['# Step 1144 CHAINKEY','', 'Chaining can preserve the shared beginnings, but most proposed rules either repeat a reset design or fail the fixed text and key tests. The one design that passed fresh recovery tests cannot produce the Eye messages, and no readable Eye text appeared.','', '| Tier 1 row | Host | Carry rule | Expected observation and test | Result and numerical scope |','|---|---|---|---|---|']
 for i,r in enumerate([x for x in proof['rows'] if x['status']!='RESET_CONTROL'],1):
  k=verdicts[r['host'],r['variant']];v=k['verdict']
  if v=='REFUTED_BY_OPENINGS':result='NOTHING: exact first-glyph impossibility, every key/source.'
  elif v=='DEGENERATE_TO_RESET':result='NOTHING: exact all-text DENSITY_QUAD reset alias.'
  elif v=='COUNTGATE_REJECT':result='UNCLEAR mechanism: narrow6806keymenu fails E49; missing66.655paidbits.'
  elif v=='1054_SOURCE_CONTRACT_REJECT':result='NOTHING for frozen source contract; mechanism UNCLEAR. Failures: '+','.join(k['kill'])+'.'
  elif v=='ADMITTED':result='NOTHING: pilot4/4, gate3/4; Eye1027UNSAT, firstdeath150, iid/tree-mask0/64each; resetarm4/4separates.'
  else:result=v
  pending.append(f'| CHAINKEY1144-{i:02d} | {r["host"]} | {r["variant"]} | Reproduce the published opening tree; exact proof,8complete reduced enumerations, then ordered COUNT/F/1054/49 admission. | {result} |')
 pending+=['', 'No new cipher SIGNAL or Tier 2 promotion. Two reset controls, four proved wrong-rule faults,256reduced packets,211968complete key/source tuples; all checks pass.','', 'NEXT: '+next_task,'']
 (ROOT/'notes/pending/step1144_IDEAS_ROWS.md').write_text(readable_prose('\n'.join(pending)))
 table=[]
 for r in proof['rows']:
  if r['status']=='RESET_CONTROL':continue
  k=verdicts[r['host'],r['variant']];table.append('| '+r['host']+' | '+r['variant']+' | '+r['status']+' | '+k['verdict']+' |')
 sources=[]
 for source in ['final state','ciphertext primer','plaintext primer','length cut','triple carry','delayed carry']:
  rs=[r for r in proof['rows'] if r['source']==source];C=collections.Counter(r['status'] for r in rs);sources.append(f'| {source} | {C["REFUTED_BY_OPENINGS"]} | {C["DEGENERATE_TO_RESET"]} | {C["COMPATIBLE"]} |')
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();N=83**49
 note=f'''# CHAINKEY — placement-order keys, step 1144

No readable Eye text appeared. **15 carry rules crossed with two hosts give 4 REFUTED_BY_OPENINGS, 3 DEGENERATE_TO_RESET and 23 COMPATIBLE pairs**, plus two reset controls. One pair passes the fixed source admission: **DENSITY_QUAD / DELAY49_CT_LAST**. Its pilot is FULL_POWERED, its fresh owner gate passes 3/4, and its earned full1027cell Eye call is **exactly UNSAT**. This closes that complete numeric model, not chaining in general.

Start **2026-11-06T20:17:32Z**. Final research/replay completed before {now.isoformat()}, at {elapsed:.3f} conservative elapsed/awake seconds, inside the10800second cap. The Mac does not sleep; no power/event-log audit was used. One numerical worker and one thread; child solver/compiler/Git calls were serial, waited and reaped. Every stage, including each input and output seal, was committed and pushed; [seal ancestry](../results/chainkey_1144_20261106/SEAL_ORDER1144.json) proves the order. The initial bare `python` command was unavailable; all work used `/Users/vycdev/eyeloop/venv/bin/python`, Python3.12.15. No implementation or data blocker remains.

## Pinned framing, sources and scope

[OPENINGTREE1144](../results/chainkey_1144_20261106/OPENINGTREE1144.json) comes from the committed959 FRAMING_RESULT receipt and records its SHA256 and Git blob. No glyph packet was opened to obtain the tree. Bodies are E1,W1,E2,W2,E3,W3,E4,W4,E5, lengths98,102,117,101,136,123,118,119,113. Originalc0 is dropped and unused. All nine share2cells; **W2/E3/W3/E4/W4/E5 share5**, **E3/E4/W4/E5 share9**, E4/W4/E5 share20, and E1/W1/E2 share24. All36pairwise common-prefix lengths and the exact E1/W1 24equal/4unequal/4equal/4unequal/13equal mask are pinned. The receipt's20cell branch list also contains the first triple because its24cell prefix is longer.

The administrative audit reads {fresh['administrative_records']} committed exact metadata paths / {fresh['unique_blobs']} distinct blobs across steps1004and1006–1144, explicitly parsing used_ids. Initial coverage is {fresh['covered_at_start']}/{fresh['required']}; this task then supplies its own1144reservation. Missing/protected1045,1050,1139and1143 provide no freshness assurance. No forbidden1139/1143 content, private fixture, scratch tree, long-job copy or m69queue was read or hashed. [Reservations](../results/chainkey_1144_20261106/RESERVATIONS1144.json), [freshness](../results/chainkey_1144_20261106/FRESHNESS1144.json).

Fresh public English prose books are PG70808,70809,70810,70811,70813,70814,70815and70816; first4pilot,last4gate. They include literary discussion and a cheese-making handbook, not eight novels. IDs are disjoint from accessible prior used/reserved IDs and raw/normalized hashes from accessible prior metadata. Unknown uncommitted/protected reservations are not claimed audited. Two existing public training books, PG11and84, are fixed development controls. The paid-dial artifacts were regenerated locally from pinned encrypters; no lane2bulk was required or modified. [Sources](../results/chainkey_1144_20261106/SOURCES1144.json).

## Exact opening proofs

Hosts are the already gated49dial DENSITY_QUAD and the plaintext-deterministic Marathon93 READER_EXCHANGE with fixed mechanical settingK0 and all6806common affine namings. No free per-body state or fitted glyph bijection is added. [CHAINS1144](../results/chainkey_1144_20261106/CHAINS1144.json) fixes emit-then-update, local clocks, body charts, primers, order and carry semantics.

| Carry source | Refuted | Reset alias | Compatible |
|---|---:|---:|---:|
{chr(10).join(sources)}

The decisive arguments are:

- **Final state:** paid dials are read-only, so carrying them is identically the tested reset host. For RX, explicit positive identity words close every complete body at the identity deck, giving a valid tree witness. This proves existence, not that the tree forces equal endings.
- **Ciphertext primers:** modular last/tail/whole-body/first-cell output-key cuts admit explicit closed-primer witnesses. A one-action RX ciphertext replay is impossible: every action sends its initial read bank into the disjoint reserve, so body0andbody1cannot share their first glyph. CT_FIRST means first retained originalc1, not originalc0. Modular primer reductions and actual replay are distinct declared rules.
- **Plaintext primers:** last/tail/whole-body output cuts have zero-residue closing witnesses. Full RX plaintext replay has the same exact identity-ending construction; constant paid dials witness the phase-shift version. These are arbitrary A27 existence witnesses, not natural-prose recovery credit.
- **Length cuts:** previous-length additive output cuts have empty nine-way first-reader intersections for both hosts, including all82RXmultipliers. Accumulated deck rotation also has an empty intersection for RX. Constant paid dials witness compatibility of its dial rotation; they do not make the whole variant reset-equivalent.
- **Triple carry:** resetting within each consecutive triple and carrying across triples is a paid-dial reset alias; RX identity endings give an exact compatible witness.
- **Delayed carry:** cell49is after every opening fork and the complete mask. RX final-state carry and both delayed ciphertext cuts can therefore extend reset opening witnesses. Installing the unchanged paid vector at49is a reset alias.

[OPENING_PROOFS1144](../results/chainkey_1144_20261106/OPENING_PROOFS1144.json) links full1027cell witnesses or exact first-reader emptiness certificates for every pair. Each pair, including controls, has8reduced packets checked by independent Z3 operational equations against complete literal key/source enumeration: **256packets /211968tuples /0disagreements**. Four faults cover reset packets mislabelled chained and the reverse for both hosts; the wrong complete key/source set is proved empty. [Enumeration](../results/chainkey_1144_20261106/EXHAUSTIVE1144.json), [faults](../results/chainkey_1144_20261106/FAULTS1144.json). Full-size existence/refutation certificates decide the83site claim; tiny tests are checker controls, not extrapolated proofs.

## Admission and kill table

COUNTGATE1141's function and rule are unchanged: E49>=1and Eclasses1027<=1e-6. Every fixed key has exactly27distinct next emissions after a uniquely decoded past; bijective charts/cuts preserve that reach. All-text alias classes are singleton. All49dials are observed in first49E1cells; the RXfirst-source ranks0and1distinguish v andu. Carry quantities are deterministic and add **zero paid bits**.

DENSITY_QUAD pays **49log2(83)=312.376932bits** (N=83^49), zero namingbits. Its log10E49is70.136824 and log10Eclasses1027is−406.847789. RX pays **log2(6806)=12.732591bits**, zero mechanicalbits; at reach27it is **66.654853bits short** of the1140first49count budget. Thus all11compatible dial pairs pass COUNT and all12compatible RXpairs fail it. This is a narrow-key-menu admission result, not an RXcarry-family exclusion.

All23pairs have64seeded iid and matching fixed-cell-conditioned first-death horizons in actual nine-body framing. Fixed numeric cells are empty, so these paired sequences intentionally coincide. Mean dial horizons span116.234375–152.828125; RX mean7.578125. Plaintext-cut horizons use exact separable residue DP, with24additional complete tiny key/source controls. No averaged reach or key-independence CDF is used. [COUNTGATE1144](../results/chainkey_1144_20261106/COUNTGATE1144.json), [adapter proof](../results/chainkey_1144_20261106/COUNT_ADAPTER_CONTROLS1144.json).

The source contract is unchanged m96verbatim-window assembly: one key/book draw, published opening/copy union and mask, inequalities and reset-host no-double conditioning only; then encrypt the same source under each carry rule. No carry-specific source/key redraw or recovery/flatness selection occurs. Consequently **10compatible dial pairs fail this fixed1054source contract**, mostly their fork/mask checks; that does not prove their abstract carry rules impossible. DELAY49_CT_LAST alone passes both fixed development packets, existential1100Fwith a full physical witness, the unchanged1054thresholds, its exact universal first49decision and complete49MASKSAT. Any83ary first49E1string is constructively legal by its49independent dials, before any Eye access. [Source freeze](../results/chainkey_1144_20261106/SOURCE_CONTRACT1144.json), [ordered kill table](../results/chainkey_1144_20261106/KILL_TABLE1144.json).

| Host | Carry rule | Opening result | Admission result |
|---|---|---|---|
{chr(10).join(table)}

## Sealed power, owner gate and reset comparison

At most6admitted pairs were allowed; exactly1qualified, with no outcome refill. Pilot plants use1144100000–3, strict nulls1144150000–3. Every plant has **8active nonzero boundary carries**, all36forks and the full49mask. Verbatim windows have artificial joins; the published copy geometry and reset-host no-double conditioning are strong explicit source priors. Fresh chained packets may have different no-double behavior at the49switch; no fresh packet was redrawn or excluded for recovery or score. The exact solver receives only ciphertext/model, uses every83^49key implicitly and selects the lexicographically smallest complete key without language scoring.

Pilot correct characters are **1008,1007,1027,1027 of1027: 4/4pass**. Both planted and selected legal keys independently re-encrypt every character; every residual therefore belongs to the exact model ciphertext-equivalence class. Four strict nulls are complete EMPTY; their shortest flattened deaths are195,194,240and159. H*=240is the frozen exclusion fallback and allnullschangeinsidetheirtestedhorizons. [Power](../results/chainkey_1144_20261106/POWER1144.json).

The ciphertext-only reset arm separates **4/4paired cases**: all4chain packets are SAT under chain and UNSAT under reset; all four reset packets encrypted with the same keys and sources are SAT under reset and UNSAT under chain. This is a result for these four packets, not universal model identifiability.

Separate owner plants1144400000–3 recover **1027,1004,1027,1027characters**: **3/4pass**, with the1004case correctly failed. Strict nulls1144450000–3are4/4EMPTY. Unique plaintexts require exact recovery; all successful residuals pass literal equivalence. The unchanged98%-plus-proven-equivalence gate therefore authorizes one full Eye run. [Owner gate](../results/chainkey_1144_20261106/OWNER_GATE1144.json). All inputs and outputs were separately sealed and pushed before answer grading; this is procedural single-executor separation, not OS secrecy or independent-human blinding.

## Frozen Eye result

[FREEZE1144](../results/chainkey_1144_20261106/FREEZE1144.json) was pushed before the single original Eye read. The933/959framed packet matches SHA256 **{PACKET_SHA}**. Four strict Eye-parent nulls use1144300000–3and preserve opening/mask, fixed detected spans/borders, histograms, no doubles and changed global equality; at least30cells change. Originalc0is never used. The original source was not reopened for replay.

The earned full1027cell route is **UNSAT**, with the first incompatible flattened prefix at **150cells**. An independent literal-wheel check exhausts all83values of the conflicting dial and proves a3emission core. Its two observed previous-last-glyph dependencies are explicit premises. Minimality is conditional among those emissions; no stronger physical-cell minimality claim is made. All four Eye-parent nulls are UNSAT, with deaths150,150,150and134and core sizes3,3,4and3. [Eye verdict](../results/chainkey_1144_20261106/EYE_VERDICTS1144.json), [sealed checked cores](../results/chainkey_1144_20261106/EYE_OUTPUT_SEAL1144.json).

Before import, the same full horizon gives **0/64SAT on iid random strings and0/64on exact opening-tree/mask-conditioned strings**. The latter is a declared sequential constructor, not uniform conditional sampling. Correlated strict parent-null deaths and historical reset failures supply no independent statistical anomaly. There is no legal Eye output to score with A27v3. The unchanged scorer/table was rebuilt and checked; all complete synthetic returned outputs were scored with two agreeing implementations. No readable Eye text, cipher SIGNAL, Tier2promotion, capped call or REQUEST_DRAFT_1144_READY occurred.

## Replay, preservation and delivery

Seed replay reproduces28opening witnesses,2development parents,8fresh plants,4paired reset packets,8strict synthetic nulls and4cached Eye-parent nulls. It replays **{replay['count_horizons_replayed']}COUNT horizons** (plus their identical conditioned counterparts) and128synthetic Eye-horizon calibration calls. Independent literal re-encryption checks **{reen['fullsize_packets']}full-size packets /{reen['characters']}characters**, including every one of the{reen['returned_solver_keys']}returned complete solver keys. Every tiny symbolic witness was checked when returned. A supplementary 256 exact inverse controls / 430080 key/source tuples also pass, including active triple boundaries, five-cell bodies distinguishing tail and whole-body primers, and all 24 plaintext-primer CP calls. The initial replay compared Python tuple intervals to JSON lists; canonical serialized-byte comparison corrected that bookkeeping check without changing any data or verdict. All historical pins, owner rule and frozen power/Eye runtimes match. [Replay](../results/chainkey_1144_20261106/SEED_REPLAY1144.json), [re-encryption](../results/chainkey_1144_20261106/REENCRYPTION1144.json), [preservation](../results/chainkey_1144_20261106/PRESERVATION1144.json).

All task writes, temp/cache, corpora, binaries and bulk outputs stay in this repository under owned paths; bulk is ignored in generated/ck1144and hashed in [GENERATED_MANIFEST1144](../results/chainkey_1144_20261106/GENERATED_MANIFEST1144.json). No private fixture, forbidden running task, long-job copy, historical puzzle answer, game/Steam/login/save, other-process intervention, global install, external research post/contact, system/power setting or event-log access occurred. Only public Gutenberg downloads and authorized Git delivery used the network. Shared IDEAS/README/AGENTS/research maps were not edited by this executor; the30Tier1rows and two-sentence handoff are in [step1144pending](pending/step1144_IDEAS_ROWS.md). Artifact-budget and whitespace checks run at every checkpoint. No further task is started here.

NEXT: {next_task}
'''
 (ROOT/'notes/CHAINKEY_20261106.md').write_text(readable_prose(note))
 rows=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
 write(R/'GENERATED_MANIFEST1144.json',dict(status='COMPLETE',root=str(G.relative_to(ROOT)),files=rows,count=len(rows),bytes=sum(r['bytes'] for r in rows),dependencies=dict(python=sys.version,numpy='installed venv; A27v3 table hash pinned',z3='installed venv; single solver thread',ortools='installed venv; one worker for any CP fallback',compiler='clang++ -O3 -std=c++17 -dynamiclib',numerical_workers=1,threads=1),source_seeds=read(R/'RESERVATIONS1144.json')['seeds'],commands=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_stage1.py freeze','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_stage1.py prove','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_controls.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_sources.py fetch','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_sources.py development','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_count.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_admission.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py protocol','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py generate pilot','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py run pilot','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py grade pilot','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py generate gate','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py run gate','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_campaign.py grade gate','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_eye.py freeze','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_eye.py import_once','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_eye.py run','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_eye.py grade','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_replay.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/ck1144_solver_controls.py'],reproduction='Commands are the exact ordered original run in a fresh task checkout. Do not rerun import_once in the already-imported task. Replay uses retained cached parent, never original Eye source. Reservation inventory is pinned to its recorded clone commit snapshots; use those administrative Git blobs to reconstruct it, not current reservations. Public book URLs/hashes are fixed in SOURCES1144; training files are pinned in SOURCE_CONTRACT1144. No requirement to copy another lane ignored scientific bulk.'))
 clock('stage6_complete',generated_files=len(rows),generated_bytes=sum(r['bytes'] for r in rows))
 if '--render-only' not in sys.argv:checkpoint('stage6 replay manifest final report and pending Tier1 handoff')
if __name__=='__main__':run()
