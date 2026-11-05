"""Independent forward recount and owned-path closeout for step1070."""
from ec1070_run import *

def recount():
 clock('closeout_recount_start');calls=[json.loads(s)for s in (G/'CALLS1070.jsonl').read_text().splitlines()];rows=[];pairs=chars=mutant_pairs=0;source_outside=0
 for call in calls:
  assert sha(ROOT/call['output']['path'])==call['output']['sha256']
  obj=read(ROOT/call['output']['path'])
  if '_eye_'not in call['label']or obj['witnesses']:assert sha(ROOT/call['input']['path'])==call['input']['sha256']
  else:assert (ROOT/call['input']['path']).stat().st_size==call['input']['bytes']
  assert obj['nominal_keys_covered']==call['hi']-call['lo'];witness=obj['witnesses'];assert len(witness)==obj['legal_keys']
  assert len({w['key']for w in witness})==len(witness)
  if witness:
   data=(ROOT/call['input']['path']).read_text().split();it=iter(map(int,data));B=next(it);cipher=[]
   for _ in range(B):cipher.append([next(it)for _ in range(next(it))])
   if call['fault']==3:cipher=[row[:-1]for row in cipher]
   for w in witness:
    assert call['lo']<=w['key']<call['hi'];ct=physical(call['machine'],w['key'],w['text'],fault=call['fault']if call['fault']in [1,2]else 0);assert ct==cipher,(call['label'],w['key'],'re-encryption')
    if call['enforce_admissibility']and call['machine']in NA:assert namespaces()[0]['no_double_key'](call['machine'],tuple_key(w['key']))
    pairs+=1;chars+=sum(map(len,w['text']));mutant_pairs+=call['fault']!=0
  rows.append(dict(machine=call['machine'],label=call['label'],nominal_keys_covered=obj['nominal_keys_covered'],witnesses=len(witness),seconds=call['seconds'],output=call['output'],reencryption_pairs=len(witness)))
 caps=[]
 for seal in sorted(R.glob('*_OUTPUT_SEAL1070.json')):
  for row in read(seal).get('calls',[]):
   if row['call'].get('status')=='UNKNOWN_TIME_CAP':caps.append(dict(seal=pin(seal),i=row['i'],kind=row['kind'],call=row['call'],nominal_key_coverage_credit=0))
 result=dict(capped_calls=caps,calls=len(calls),nominal_keys_covered=sum(r['nominal_keys_covered']for r in rows),emitted_pairs=pairs,characters=chars,mutant_pairs=mutant_pairs,ordinary_pairs=pairs-mutant_pairs,independent_forward_reencrypts_all=True,verification='Literal Python whole-deck implementation from pinned recipes, separate from C++ enumerator. Every emitted pair, including semantic-fault diagnostics under their disclosed fault law, re-encrypted. Zero-witness Eye inputs are never reopened during recount.',rows=rows)
 write(R/'RECOUNT1070.json',result);clock('closeout_recount_complete',pairs=pairs,characters=chars,calls=len(calls));return result

def finish():
 clock('closeout_start');r=recount();status=read(R/'STATUS1070.json')['machines'];controls=read(R/'CONTROLS1070.json')['machines'];price=read(R/'PRICE1070.json');deferred=[x for x in status if x['verdict']=='DEFERRED']
 if deferred:
  ready=[]
  for s in deferred:
   m=s['machine'];c=next(x for x in controls if x['machine']==m);pins=[]
   for kind in ['PILOT_INPUT_SEAL','PILOT_OUTPUT_SEAL','PILOT','GATE_INPUT_SEAL','GATE_OUTPUT_SEAL','GATE']:
    p=R/f'{m}_{kind}1070.json'
    if p.exists():pins.append(pin(p))
   ready.append(dict(machine=m,nominal_domain=DOMAINS[m],measured_price_seconds=c['price']['seconds'],status=s,gate_receipts=pins,engine=pin(G/'ec1070_engine'),freeze=pin(R/'FREEZE1070.json')))
  write(R/'REQUEST_DRAFT_1070_READY.json',dict(status='UNSUBMITTED',machines=ready,scope='Draft for lane3 job queue only; no submission and no repeat of consumed Eye authorizations.',workers=1))
 used_books=[]
 for p in sorted(list(R.glob('*_SOURCE_FREEZE1070.json'))+list(R.glob('*_SOURCE_FREEZE_SUPPLEMENT*1070.json'))):
  used_books.extend(dict(machine=next(m for m in sorted(MACHINES,key=len,reverse=True)if p.name.startswith(m+'_')),cohort='gate'if'_GATE_'in p.name else'pilot',**b)for b in read(p)['books'])
 write(R/'SOURCE_USAGE1070.json',dict(used_ids=sorted({b['book']for b in used_books}),books=used_books,training_only_ids=[11,84],reserved_manifest=pin(R/'RESERVATIONS1070.json')))
 eye_pins={}
 for line in (G/'CALLS1070.jsonl').read_text().splitlines():
  call=json.loads(line)
  if '_eye_'in call['label']:
   for k in ['input','output']:eye_pins[call[k]['path']]=call[k]
 generated=[eye_pins.get(str(p.relative_to(ROOT)))or pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1070.json',dict(files=generated,file_count=len(generated),eye_input_pins_reused_from_sealed_calls_without_reopening=True,bytes=sum(p['bytes']for p in generated),reproduction='Use new owned output directory and a new clock. ec1070_stage0.py;ec1070_freshness.py;ec1070_admissibility.py;ec1070_run.py;ec1070_preplant.py;ec1070_campaign.py;ec1070_close.py. Never rerun consumed Eye stages. Regenerate public source URLs from reservations/source freezes; fixed1070seeds and laws are committed.',dependencies='Python3.12,numpy,clang++ C++17; standard library; no package installs.',workers=1))
 head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();history=subprocess.check_output(['git','log','--format=%h %s','--all','--grep=Step1070:'],text=True).splitlines();history=[h for h in history if any(x in h for x in ['push source reservations','reservation delta','checkpoint complete','freeze tested','passing gate and one-call','four sealed Eye-parent','single full-domain Eye','fresh source-only','final independent recount'])];lines=[]
 for m in MACHINES:
  s=next(x for x in status if x['machine']==m);c=next(x for x in controls if x['machine']==m);gate=str(s.get('gate_score'))+'/4'if s.get('gate_score')is not None else'not run';wall=f"{s['eye_wall_seconds']:.6f}s"if'eye_wall_seconds'in s else'no Eye call';keys=f"{s['keys_counted']:,} nominal / {s['admissible_keys']:,} admissible / {s['legal_keys']} legal"if'keys_counted'in s else f"{DOMAINS[m]:,} nominal / {c['lawful_domain']:,} admissible"
  lines.append(f"- **{m}: {s['verdict']}**; {keys}; pilot {s.get('pilot_score','not run')}; gate {gate}; {wall}.")
 write_report='\n'.join(lines)
 text=f'''# Exact finite-machine Eye censuses, step1070 — November5,2026

Start **2026-11-05 12:53:19UTC**; one computational worker, numerical libraries one thread; at most two task workers during the independent admissibility check. Hard cap3.5hours, no new machine after180minutes. Owned paths are `scripts/ec1070*`, `results/exact_census_1070_20261105/`, this report and the1070pending files. No shared ledger, README, AGENTS or map edits.

The detector's copied-plaintext premises are unproven after1065. This run uses direct exact legality of each paid finite recipe, independent of those premises. SD_TRIPLE, RAIL3, SD_SWAP, QROW and TRIROW are not repeated; FOLD4 remains excluded. No new group-wide exclusion or unrestricted naming claim is made.

## Outcomes

{write_report}

No readable Eye plaintext appeared. Readable synthetic public-domain prose is supplied only by the planted controls; it is not Eye evidence. Every permitted actual call is unique per machine, at the frozen settings and full nominal domain. `STATUS1070.json` and the per-machine Eye/gate seals hold exact counts and wall times. REQUEST_DRAFT_1070_READY exists: **{bool(deferred)}**, always unsubmitted.

## Pins, reservations and framing

RESERVATIONS1070 and FREEZE1070 were pushed before any plant (initial freeze commit b373979f5). PINS1070 authenticates1058/1061recipe code,1065explicit enumerator and exact solver, gate/null protocol and canonical933packet hash `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`. Body lengths are98/102/117/101/136/123/118/119/113, totaling1027characters. The packet is opened only inside a particular passing machine's gated Eye/null stage; no pre-gate Eye read or hash occurs.

Freshness audits cover accessible committed reservation/source metadata from1004and1006–1070 across the clones, with explicit `used_ids` and `books` discovery. FRESHNESS_DELTA1070 corrects an initial overbroad `tolerant` namespace filter to the protected1015alias only, adding permitted1006/1011/1016metadata before plants. Protected1045/1050/1015aliases remain excluded, with missing-step metadata disclosed. Own1070 reservations are removed from the foreign collision union; all240candidate IDs are disjoint. Only exact safe metadata blobs are parsed, never protected scientific containers. Source preflights, raw/normalized/collapsed hashes and URLs are committed per cohort. When an original8-candidate pool lacks4eligible books, SOURCE_REPAIR_FREEZE1070 appends unused freshness-checked reservations from zero-lawful-domain machines before any affected cohort plants. The initial partial source freeze is preserved, no sealed cohort is retried, and all recipe/solver/seed/selection/gate/null rules stay unchanged. Pilot/gate books are distinct, unique per machine; training PG11/84is report-only and not a fresh plant source.

## Exact models and qualification

The unchanged1058admissibility predicate quantifies all27current ranks,27previous ranks and27possible next ranks; a key is legal only if no next emitted card can double. Q is irrelevant to this predicate. Native forward-image enumeration of551,368core tuples times83q values agrees with an independent NumPy inverse-site census: AQ82/AT82/ABIT82/AQ41have166/166/249/664lawful keys. DTRI/S3C7C41/W13C5havezero, so a lawful full-size control or plant is impossible without changing the frozen model. These three remain CONTROL_FAIL, no pilot/gate/Eye call. The zero-lawful-domain result is source-free, but is not reported as a consumed Eye census.

Every qualified machine has at least4complete reduced key-and-text comparisons against the literal Python forward-deck oracle, one full-size supplied lawful key roundtrip and three caught semantic faults: action-before-emission, omitted body reset and ignored last observed label. Native witness lists retain every legal key/text pair; no scorer filters or selects. Reduced domains are contiguous paid rank intervals; the full83-card physical action is retained.1058lawful intervals span every83q of an enumerated lawful core.

Development receipts are preserved. Initial1058qualification mistakenly sampled nominal rather than lawful keys; those raw mechanical diagnostics had admissibility disabled and they were outside the lawful subset and provisional setup flags were not valid-key solver failures. Final lawful controls were completed before any plant; no failed valid-key control was regraded. An initial WALL9price hit120seconds; resetting fixed factoradic prefixes efficiently and restricting parity computation to the moved suffix preceded a complete new qualification/price pass. The frozen production engine is unchanged after ENGINE_FREEZE1070/CAMPAIGN_FREEZE1070. Models whose lawful domain is empty remain blocked by the recipe rule.

## Sealed pilots, gates and Eye calls

The frozen source generator joins verbatim normalized prose windows to impose36opening forks and18shifted34-character synthetic copies. It is not nine continuous documents, and does not impose the actual Eye49-cell equality mask or claim all detected passages are true copies. Source eligibility (English header,25000normalized characters,at least45%long nonempty lines) and deterministic candidate order are fixed before plants.1058keys are sampled uniformly from legal cores times q; others from the full nominal integer domain. No key/source redraw follows a plant outcome.

Each machine requires4/4exact pilot texts, then4/4fresh exact gate texts from untouched books; every character and all9body re-encryptions pass. Each cohort's four common-label-permutation nulls must emit zero legal texts. All8outputs are sealed and pushed before evaluator answers reopen. This is same-executor procedural separation, not OS-enforced or independent-human blindness. The task's exact4/4rule is stronger than the standing98%+proven-equivalence gate, which remains unchanged.

Passing gate receipts and the Eye freeze are pushed, then four actual-parent common-bijection null outputs are sealed and pushed, then the sole parent call runs. These nulls preserve all equality/isomorph structure under common conjugacy; no exchangeability or significance claim is made. Every emitted legal key and full plaintext would be retained, independently re-encrypted and checked using frozen report-only A27v3. No post-Eye fitting, parameter variation, packet re-framing or repeated actual census is permitted.

## Recount and delivery

RECOUNT1070 independently re-encrypts **{r['emitted_pairs']:,}emitted key/text pairs /{r['characters']:,}characters**, including **{r['ordinary_pairs']:,}ordinary** and **{r['mutant_pairs']:,}deliberate-fault** pairs under their disclosed rules. It accounts for **{r['calls']}complete calls /{r['nominal_keys_covered']:,}nominal paid keys covered** across development, qualification, prices, pilots, gates and Eye/null calls; exact q-independent legality rejection counts all paid qvalues without looping illegal qentries. Repeated diagnostics earn no extra recovery credit. **{len(r['capped_calls'])} capped production calls remain UNKNOWN with zero coverage/recovery credit**; their sealed receipts are listed separately in RECOUNT1070. Zero-witness Eye inputs are not reopened at closeout. The generated manifest hashes every task-local input, evaluator answer, output, public book, table and binary; all bulk stays ignored.

Artifact budget, Python ASTs, C++syntax and whitespace are checked before the final commit. No research-map build is run in this side lane. All task/temp/cache writes stay in this repository; other clones are read-only source/metadata locations. No private fixture/scratch search, historical Eye answer, protected long-job scientific content, game/Steam/login, global install, external research post/contact, other-process intervention, power/system setting or event-log access occurs. The requested Git pushes are the only external writes.

Checkpoint history before final closeout:

'''+ '\n'.join('- '+v for v in history)+'\n\nNEXT: Run a fresh98percent-plus-certified-equivalence gate for RAILRING using the frozen exact decoder; keep every1070strict4of4verdict unchanged.\n'
 (ROOT/'notes/EXACT_CENSUS_20261105.md').write_text(text)
 pending=['The exact finite-recipe censuses bypass the detector\'s unproven copy premises; per-machine verdicts and gate receipts are in the linked report. No readable Eye plaintext appeared, and three1058recipes have empty lawful key domains under their frozen universal no-double rule.','','|Date/Tier/ID|Hypothesis|Expected/test|Result|','|---|---|---|---|']
 for m in MACHINES:
  s=next(x for x in status if x['machine']==m);c=next(x for x in controls if x['machine']==m);ver=s['verdict'];num=f"{s.get('legal_keys',0)}/{s.get('keys_counted',DOMAINS[m]):,}legal; gate{s.get('gate_score','notrun')}; Eye{s.get('eye_wall_seconds','notrun')}s"if ver=='EYE_EMPTY'else f"lawful{c['lawful_domain']}; reason{s.get('reason','cohort rule')}"
  pending.append(f"|2026-11-05/Tier1/1070-{m}|The unchanged paid finite recipe decodes all9Eye bodies without copy assumptions.|Independent complete controls, sealed4/4pilot+freshgate,0/4null emission, one full-domain Eye census.|{'NOTHING'if ver=='EYE_EMPTY'else'UNCLEAR'} / {ver}: {num}. [Report](../EXACT_CENSUS_20261105.md); per-machine receipts results/exact_census_1070_20261105/.|")
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1070_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 for p in (ROOT/'scripts').glob('ec1070*.py'):ast.parse(p.read_text())
 subprocess.run(['clang++','-std=c++17','-fsyntax-only',str(ROOT/'scripts/ec1070_engine.cpp')],check=True)
 clock('closeout_ready',request_draft=bool(deferred),eye_calls=sum(s['verdict']in ['EYE_EMPTY','LEGAL_TEXT']for s in status))
 checkpoint('final independent recount, generated manifest, per-machine report and pending Tier1 rows')
 print(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
if __name__=='__main__':finish()
