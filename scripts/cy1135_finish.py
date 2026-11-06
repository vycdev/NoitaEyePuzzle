"""Closeout: seed replay, independent literal keys/cores, compact manifests."""
from cy1135_regenerate import *
from cy1135_coordinator import records

def reencryption():
 contexts=[];full=read(R/'GRAMMAR_CONSUMER_CONTROLS1135.json')['full']
 for i,r in enumerate(full):
  a=read(G/f'answers/control_full_{i}.json');contexts.append((a['family'],a['mask'],a['ciphertext'],r['call']['output'],83,27))
 for r in read(R/'POWER_OUTPUT_SEAL1135.json')['outputs']:
  ct=read(G/f'inputs/power_{r["kind"]}_{r["case"]}.json')['ciphertext'];m=r['member'];contexts.append((m['family'],m['mask'],ct,r['call']['output'],83,27))
 for r in read(R/'PRICE1135.json')['records']:
  family,maskstr=r['id'].split('_');contexts.append((family,int(maskstr,16),read(ROOT/r['input']['path'])['ciphertext'],r['call']['output'],83,27))
 for i in range(12):
  family=['FINITE','DECK'][i%2];mask=i%4;rng=random.Random(1135200000+i);key=[rng.randrange(1,7),rng.randrange(7)];pt=[[rng.randrange(2) for _ in range(3)]];ct=literal(family,mask,key,pt,7,2)
  if i%3==0:ct[0][i%3]=rng.randrange(7)
  contexts.append((family,mask,ct,pin(G/f'outputs/batch_reduced_{i}.json'),7,2))
 complete_keys=chars=0;seen=set()
 for family,mask,ct,output,n,A in contexts:
  p=ROOT/output['path'];assert pin(p)==output
  for s in read(p)['solutions']:
   token=(str(p),tuple(s['key']))
   if token in seen:continue
   seen.add(token);assert literal(family,mask,s['key'],s['plaintext'],n,A)==ct;complete_keys+=1;chars+=sum(map(len,s['plaintext']))
 prefix_keys_count=0;prefixchars=0;core=read(R/'ORDERED_INVENTORY1135.json')['ordered_cores'][0];prefix=[f['glyph'] for f in core]
 for r in records([(G/'initial3_screen.jsonl','FINITE'),(G/'part_deck_screen.jsonl',None)]):
  for key in r.get('core_keys',[]):
   pt=inverse(r['family'],r['mask'],key,[prefix]);assert pt is not None and literal(r['family'],r['mask'],key,pt)==[prefix];prefix_keys_count+=1;prefixchars+=9
 eye=read(R/'EYE_CENSUS1135.json');witnesses=proofs=0;nullsols=0;atlas={}
 packet=read(G/'inputs/EYE_INPUT1135.json')['ciphertext'];nulls=[read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'] for i in range(4)]
 for part in range(2):
  with (G/f'eye_part_{part}_results.jsonl').open() as fh:
   for line in fh:
    r=json.loads(line);m=r['member']
    for call,ct in [(r['Eye'],packet)]+[(n['call'],nulls[n['case']]) for n in r['nulls']]:
     assert pin(ROOT/call['output']['path'])==call['output']
     for s in read(ROOT/call['output']['path'])['solutions']:
      assert literal(m['family'],m['mask'],s['key'],s['plaintext'])==ct;complete_keys+=1;chars+=sum(map(len,s['plaintext']))
    if r['verdict']=='DEAD':
     p=ROOT/r['core']['path'];assert pin(p)==r['core'];c=read(p);assert c['status']=='UNSAT' and c['deletion_minimal'] and c['complete_independent_search']['tested']==6806;proofs+=1
     atoms=tuple((f['body'],f['clock'],f['glyph']) for f in c['core']);entry=atlas.setdefault(atoms,dict(cells=[list(a) for a in atoms],models=0,example_design=m['id'],example_core_sha256=r['core']['sha256']));entry['models']+=1
     for w in c['deletion_witnesses']:
      cy=literal(m['family'],m['mask'],w['key'],[w['source_word']])[0];assert all(f['body']==0 and (f['clock']==w['deleted_clock'] or cy[f['clock']]==f['glyph']) for f in c['core']);witnesses+=1
 for p in read(R/'PRICE1135.json')['certificates']:
  c=read(ROOT/p['certificate']['path'])
  for w in c['deletion_witnesses']:
   cy=literal(c['family'],c['mask'],w['key'],[w['source_word']])[0];assert all(f['clock']==w['deleted_clock'] or cy[f['clock']]==f['glyph'] for f in c['core']);witnesses+=1
 ap=R/'ORDERED_CORE_ATLAS1135.json';ap.write_text(json.dumps(dict(format='cellsare[body,clock,glyph];exampleproofisgenerated/cy1135/cores/{example_design}.json',unique_physical_conjunctions=len(atlas),certified_model_deaths=proofs,cores=list(atlas.values()),scope='Physicalobservationsareportable;oldmodelUNSATverdictsarenottransferred.Eachfuturemechanical/namingtuplemustreceiveitsownexactreachabilitycheck.'),separators=(',',':'))+'\n')
 result=dict(status='PASS',complete_returned_key_records=complete_keys,complete_named_characters=chars,admission_prefix_key_records=prefix_keys_count,prefix_characters=prefixchars,Eye_deletion_minimal_cores=proofs,all_deletion_key_word_witnesses_literal=witnesses,original_Eye_reads=0,cached_Eye_reads=True)
 write(R/'REENCRYPTION1135.json',result);return result

def preservation():
 old=read(R/'PINS1135.json');checked=[]
 for p in old['files']+old['certificates']:
  assert pin(ROOT/p['path'])==p;checked.append(p)
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert owner==old['owner_rule']
 freeze=read(R/'FREEZE1135.json');current=[]
 for p in freeze['codes']:
  assert pin(ROOT/p['path'])==p,('FROZEN_CODE_CHANGED',p['path']);current.append(p)
 write(R/'PRESERVATION1135.json',dict(status='PASS',historical_pins=len(checked),Eye_frozen_current_codes=len(current),owner_rule_sha256=hashlib.sha256(owner.encode()).hexdigest(),shared_files_edited_by_this_task=[],original_Eye_reads_after_single_import=0))

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append([str(p.relative_to(G)),p.stat().st_size,sha(p)])
 parts=[]
 for j,start in enumerate(range(0,len(files),4000)):
  p=R/f'GENERATED_MANIFEST_{j:03d}_1135.jsonl';p.write_text(''.join(json.dumps(row,separators=(',',':'))+'\n' for row in files[start:start+4000]));parts.append(pin(p))
 result=dict(base='generated/cy1135',files=len(files),bytes=sum(f[1] for f in files),format='Eachcommittedmanifestrowis[relativepath,bytes,SHA256].Allbulk,sourceplaintexts,ciphertextpackets,keyoutputs,cores,executablesandcachesremainignored.',parts=parts,regenerate_synthetic='/Users/vycdev/eyeloop/venv/bin/python scripts/cy1135_regenerate.py',regenerate_screen='UsefrozenGRAMMAR1135membersandADMISSION_FREEZE/NATIVE_METRICS_FREEZE;loadqualifiedlibrarieswithcy1135_parallel.attach,thenrunthesaveddisjointFIN/DECKpartitions.',regenerate_Eye='Neverreruntheoriginalimport.ReplayonlythefrozencachedEYE_INPUT1135packetandstrictnullsunderFREEZE1135.',dependencies=dict(python=sys.version,numpy=np.__version__,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],numerical_threads=1,maximum_numerical_workers=2))
 write(R/'GENERATED_MANIFEST1135.json',result);return result

def report(replay,reen):
 base=read(R/'SCREEN_INITIAL_COMPLETE_1135.json');eye=read(R/'EYE_CENSUS1135.json');power=read(R/'POWER1135.json');res=read(R/'RESERVATIONS1135.json');price=read(R/'PRICE1135.json');axisfail=collections.defaultdict(collections.Counter)
 for r in records([(G/'initial3_screen.jsonl','FINITE'),(G/'part_deck_screen.jsonl',None)]):
  k=r.get('kill')
  if isinstance(k,list):axisfail[r['family']].update(k)
  elif k:axisfail[r['family']][k]+=1
 write(R/'AXIS_INVERSION1135.json',dict(axes={f:dict(c) for f,c in axisfail.items()},pair_fact_kills=dict(fact0=83,fact4=83,remaining_namings=6640),ordered_killing_cells=read(R/'ORDERED_INVENTORY1135.json')['ordered_cores'][0],next_brief='Varyreaderbankgeometryandactionclasspartitionsbeforemoreconjugatingswapmasks;retainbothorderedprefixesandthefullphysicalchart-contextfacts.'))
 assert not eye['open_members'],'Freshowner-gatebranchmustfinishbeforefinaldelivery'
 table='\n'.join('| '+f+' | '+' | '.join(str(c.get(k,0)) for k in ['grammar','F','1054','CORESCREEN2','MASKSAT'])+' |' for f,c in base['axes'].items())
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
 text=f'''# CORESYNTH — ordered cells and a generated deck grammar, step 1135

No readable Eye plaintext appeared. The frozen grammar contains **{base['grammar']:,}** distinct complete designs, of which **{base['new_complete_rules']:,} ({100*base['new_fraction']:.3f}%)** are new normalized local rules. **{len(base['survivors']):,}** pass admission. The scheduled Eye result is **{dict(eye['counts'])}** over **{eye['designs']:,}** designs; the four strict parent nulls give **{dict(eye['null_counts'])}**. Owner gates and selected Eye decodes are zero because no design is Eye-OPEN. No ALERT, cipher SIGNAL or Tier 2 promotion is claimed.

Conservative start **2026-11-06T16:33:03Z**; hard cap **12,600 measured awake seconds** on the nonsleeping Mac. Report preparation is at {elapsed:.3f} seconds; the final closeout time is in [CLOCK1135](../results/coresynth_1135_20261106/CLOCK1135.jsonl). Clock checks precede every stage. One or two numerical workers, one thread each; all owned helpers are waited and reaped. Every stage has a commit/push checkpoint. Shared ledgers, README, AGENTS and maps are untouched by this task.

Stage 0 pins the 1133 tools, 241 physical facts from 26 certificates, the 933 packet metadata `92163ee3`, UNARY_SCREEN1100, SELECTOR1076, A27 v3, strict 1084 null law and the unchanged owner 98%-plus-certified-equivalence rule. The exact-path audit covers {len(res['covered_steps'])} of {len(res['required_steps'])} requested step namespaces, reading {res['records']} administrative records ({res['unique_blobs']} unique blobs). Missing/protected reservations give no freshness assurance. Running 1130/1134 outputs, long-job copies and the private fixture are excluded. Used books are {res['used_ids']}; both pass the frozen metadata ID and content-hash audit. [Pins](../results/coresynth_1135_20261106/PINS1135.json), [reservations](../results/coresynth_1135_20261106/RESERVATIONS1135.json), [hash supplement](../results/coresynth_1135_20261106/FRESH_HASH_SUPPLEMENT1135.json).

CORESCREEN2 treats an ordered core as one common reset trajectory per body and key, branching over all source choices at omitted cells. Twelve reduced complete-key-set comparisons and two independently proved impossible faults pass. The ordered-disabled mutant reproduces all 18 prior counts exactly, including seven EDGE_ROTORS tuples; production excludes those seven before any Eye import. The committed 1131 and 1133 nine-cell physical prefixes coincide and deduplicate to E1 clocks 0–8. The 26 older certificates contain forward edges with occurrence tags, rather than extra certified common ordered paths. [Controls](../results/coresynth_1135_20261106/ORDERED_CONTROLS1135.json), [mutant](../results/coresynth_1135_20261106/ORDERED_DISABLED_MUTANT1135.json), [inventory](../results/coresynth_1135_20261106/ORDERED_INVENTORY1135.json).

GRAMMAR1135 was pushed before screening. Each model uses R, a public 83-cycle, and T R T, where T selects 14 independent complementary-site swaps; even/odd source ranks choose the two actions. FINITE keeps one 83-position state with a translated reader bank. DECK keeps a persistent 83-card deck and reads the same 27 sites. There is one mechanical setting per design, with every 6,806 affine naming enumerated; the grammar index itself has 14 bits. One public-clock cross-state-shape alias is removed. The marked read bank and reset, plus the centralizer of R, rule out other physical conjugacy/source-reader aliases. Nonzero deck systems have more than 83 distinguishable deck states and cannot be aliases of the finite state shape. This is complete-rule novelty in the reviewed local ledger, not a new abstract cipher family. All 211 zero/one/two-swap prior or extension members are marked accordingly. [Grammar and equivalence](../results/coresynth_1135_20261106/GRAMMAR1135.md), [novelty](../results/coresynth_1135_20261106/NOVELTY1135.json).

| State shape | Grammar | F | 1054 | CORESCREEN2 | MASKSAT |
|---|---:|---:|---:|---:|---:|
{table}

The two development parents are reused TRAIN11/TRAIN84 prose, with fixed seeds and design-independent natural four-gram parity bridges. Every join is disclosed. The unchanged 1054 labelling-invariant thresholds, no-double check and flatness limits run before physical core admission. Failure on these fixed source packets rejects that source/design contract; it is not a universal model impossibility. The physical envelope applies all 241 facts to all 6,806 namings, removing 83 names at fact 0 and 83 at fact 4, leaving 6,640. It is a sound dynamic superset, not a joint feasibility claim. The ordered nine-cell checker then makes an exact common-path decision. All mask survivors have a literal complete 49-cell projected witness: parity-matched alternative source ranks preserve the action sequence while differing outputs at the two gaps. Twelve exhaustive reduced mask-language comparisons and two one-symbol faults pass. [Admission census](../results/coresynth_1135_20261106/SCREEN_INITIAL_COMPLETE_1135.json), [axis/fact inversion](../results/coresynth_1135_20261106/AXIS_INVERSION1135.json), [mask and adapter controls](../results/coresynth_1135_20261106/ADMISSION_ADAPTER_CONTROLS1135.json).

Bank separation forbids raw repeats and final repeats under an unchanged chart. The public 48/49 chart boundary is checked separately by 1054; the pair envelope already uses both chart tags. This qualifies an overly broad no-repeat sentence in the original grammar prose without changing the calculation. [Soundness clarification](../results/coresynth_1135_20261106/SOUNDNESS_SUPPLEMENT1135.md).

Both fresh natural-prose software plants recover **1,027/1,027** characters and retain their true keys. All **4/4** strict null sets are complete and empty. All six outputs and SELECTOR1076 choices were sealed/pushed before grading. This is software power, not the four-plant owner gate. The two uniform random grammar draws happen to lie on FINITE; DECK additionally has supplied-key controls and the two natural-prose batch price controls. [Power](../results/coresynth_1135_20261106/POWER1135.json), [seal](../results/coresynth_1135_20261106/POWER_OUTPUT_SEAL1135.json), [sources](../results/coresynth_1135_20261106/POWER_SOURCES1135.json).

The batch consumer removes Python call overhead while retaining every affine key. Twelve complete reduced key/text sets, twelve independent partial-card searches and two proved faults pass before pricing. The synthetic price is {price['conservative_seconds_per_design']:.6f} seconds per design including all five censuses and an independently checked minimal core, with a factor-two allowance. FREEZE1135 reaches origin before the single original Eye import. Actual charged compute is **{eye['charged_compute_seconds']:.3f} seconds**, below the 3,600-second ceiling; scheduled remainder is {eye['remainder']}. Each DEAD design has a deletion-minimal core checked by an independent original-card-location push search over all 6,806 names, with literal source/key witnesses after every cell deletion. The detailed per-design verdicts, keys and cores are ignored bulk, covered by the committed manifests. Null calls inheriting the same certified core number {eye['same_core_null_calls']}; these deaths provide no independent false-positive calibration. No language scoring or plaintext selection is performed on Eye candidates. Widening is not triggered because the initial grammar has survivors. [Batch controls](../results/coresynth_1135_20261106/BATCH_CERTIFICATE_CONTROLS1135.json), [price](../results/coresynth_1135_20261106/PRICE1135.json), [freeze](../results/coresynth_1135_20261106/FREEZE1135.json), [Eye census](../results/coresynth_1135_20261106/EYE_CENSUS1135.json), [portable ordered-core atlas](../results/coresynth_1135_20261106/ORDERED_CORE_ATLAS1135.json).

Closeout replays **{replay['seed_records']} synthetic seed records** and all four Eye-parent null seeds from the cached packet, with zero further original imports. Literal re-encryption checks **{reen['complete_returned_key_records']} complete returned key records / {reen['complete_named_characters']:,} characters**, **{reen['admission_prefix_key_records']:,} admission-prefix keys**, and **{reen['all_deletion_key_word_witnesses_literal']:,} deletion witnesses**. Historical pins and the owner rule are preserved. [Replay](../results/coresynth_1135_20261106/SEED_REPLAY1135.json), [re-encryption](../results/coresynth_1135_20261106/REENCRYPTION1135.json), [manifest](../results/coresynth_1135_20261106/GENERATED_MANIFEST1135.json), [preservation](../results/coresynth_1135_20261106/PRESERVATION1135.json).

Two performance prefixes are preserved rather than credited as whole grammar runs. Exact geometry memoization was first qualified, then an exact native metric port was checked against 36 Python records before the final restart. The primary stops after its complete FINITE partition; any duplicate DECK prefix is retained without extra coverage. A nine-cell native smoke call before its dedicated consumer qualification earns no admission credit and is repeated only after fresh controls. A source-provenance duplicate-keyword construction error was fixed before any source screen. A narrow query for the owned controller returned no process list and signalled nothing; only owned tool sessions received Ctrl-C. A push race met a changing owned progress file; Git autostash handles that progress while rebasing, with no shared-file edit. These are implementation/delivery disclosures, not regraded scientific failures.

No private fixture, protected running output, historical puzzle answer, game/Steam/save/login, unrelated-process intervention, global installation, system/power setting, power/event log, contact or external research post is used. Network activity is public Gutenberg retrieval and authorized Git delivery. All retained task bulk/cache/temp files stay under generated/cy1135. No broader deck, near-class, homophony or unrelated cipher family is excluded by these finite results.

NEXT: Generate nonconjugate reader-bank and source-action partitions, applying the accumulated ordered physical cores before any prose pilot or Eye access.
'''
 (ROOT/'notes/CORESYNTH_20261106.md').write_text(text)
 summary=f'This run screened {base["grammar"]:,} small puzzle designs, admitted {len(base["survivors"]):,}, and completed {eye["designs"]:,} scheduled Eye naming censuses without readable Eye text. The next useful change is the reader bank and the division of source letters among actions, while retaining the ordered core screen.'
 pending=f'''# Step 1135 lane 2 handoff

{summary}

| Date / Tier / ID | Hypothesis and test | Result |
|---|---|---|
|2026-11-06 / Tier 1 / 1135-ORDERED|A common ordered physical prefix should reject EDGE before raw Eye access; exact reduced controls and disabled mutant.|PASS: 12 reduced sets, 2 proved faults; disabled EDGE 7, production 0.|
|2026-11-06 / Tier 1 / 1135-GRAMMAR|Generate both leading state shapes from small public permutation generators, quotient physical conjugacy and prior aliases, then apply the frozen admission chain.|{base['grammar']:,} designs; {100*base['new_fraction']:.3f}% new complete rules; stages {base['counts']}. Exact source-contract and physical-core scopes remain separate.|
|2026-11-06 / Tier 1 / 1135-POWER|Two fresh random grammar prose plants retain their true names and four strict nulls exhaust empty.|POWERED: 2/2 exact 1027 characters; 4/4 empty nulls; no owner-gate credit.|
|2026-11-06 / Tier 1 / 1135-EYE|Complete all scheduled affine names for each survivor after pushed freeze, with independent minimal physical cores and four strict parent nulls.|{eye['designs']:,} designs; Eye {eye['counts']}; nulls {eye['null_counts']}; {eye['charged_compute_seconds']:.3f} charged compute seconds; no gate or selected Eye decode. Same-core null deaths are not independent calibration.|
|2026-11-06 / Tier 1 / 1135-REPLAY|Seed replay and independent literal re-encryption preserve inputs and every returned key/witness.|PASS: {replay['seed_records']} synthetic seeds plus 4 cached Eye nulls; {reen['complete_returned_key_records']} complete keys, {reen['complete_named_characters']:,} characters; all historical pins preserved.|

Detailed report: [CORESYNTH](../CORESYNTH_20261106.md). No ALERT or new cipher SIGNAL.

NEXT: Generate nonconjugate reader-bank and source-action partitions and screen them against the accumulated ordered cores.
'''
 (ROOT/'notes/pending/step1135_IDEAS_ROWS.md').write_text(pending)

def main():
 clock('stage4_before');assert not read(R/'EYE_CENSUS1135.json')['open_members'];replay=run_replay();nullreplay=[];packet=read(G/'inputs/EYE_INPUT1135.json')['ciphertext']
 for i in range(4):
  ct,cert=strict_null(packet,1135300000+i);assert ct==read(G/f'inputs/EYE_NULL_{i}.json')['ciphertext'] and json.loads(json.dumps(cert))==read(R/f'EYE_NULL_{i}_CERT1135.json');nullreplay.append(dict(seed=1135300000+i,exact=True,cached_parent_only=True))
 write(R/'SEED_REPLAY1135.json',dict(status='PASS',synthetic=replay,Eye_parent_nulls=nullreplay,original_Eye_reads=0));reen=reencryption();preservation();report(replay,reen);manifest();clock('stage4_complete',synthetic_seed_records=replay['seed_records'],Eye_null_replays=4,complete_keys=reen['complete_returned_key_records']);checkpoint('stage4 seed replay literal keys and deletion witnesses manifests report and lane1handoff')
if __name__=='__main__':main()
