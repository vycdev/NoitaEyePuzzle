"""Independent seals, grades, source windows, certificates and compact delivery."""
from m67_974_common import *
import m67_974_models as M
from m67_974_campaign import certify,grade_case,pins
from m67_974_source import provenance

def verify():
 clock('final_recount_before');pins();seals=[];certs=[];grades=[];physical=0
 freeze_commit=subprocess.check_output(['git','log','--reverse','--format=%H','--',str((R/'EYE_FREEZE974.json').relative_to(ROOT))],text=True).splitlines()[0]
 committed=int(subprocess.check_output(['git','show','-s','--format=%ct',freeze_commit],text=True));access=datetime.datetime.fromisoformat(read(R/'EYE_ACCESS974.json')['utc']).timestamp();assert committed<=access
 critical=['common.py','models.py','search.py','engine.cpp','source.py','nulls.py','verify.py','null_kernel.cpp','null_detect.cpp','depth.py','depth.cpp','independent.py','campaign.py','eye.py'];tree_checks={}
 for name in critical:
  path='scripts/m67_974_'+name;original=subprocess.check_output(['git','show',freeze_commit+':'+path]);assert original==(ROOT/path).read_bytes(),('PRE_EYE_TREE_CHANGED',path);tree_checks[path]=hashlib.sha256(original).hexdigest()
 write(R/'PRE_EYE_TREE_RECOUNT.json',dict(freeze_commit=freeze_commit,commit_utc_epoch=committed,access_utc_epoch=access,committed_before_access=True,critical_sources=tree_checks,all_unchanged=True))
 for p in sorted(R.glob('*OUTPUT_SEAL.json')):
  for row in read(p)['rows']:assert sha(G/'outputs'/f'{row["name"]}.json')==row['sha256'];seals.append(row['name'])
 for phase in ['PILOT']:
  inputs=read(R/f'{phase}_INPUT_COMMITMENT.json')['rows']
  for row in inputs:certs.append(check_certificate(row))
 for p in sorted(R.glob('GATE_*_INPUT_COMMITMENT.json')):
  for row in read(p)['rows']:certs.append(check_certificate(row))
 for p in sorted(R.glob('EYE_*_NULL_CERTIFICATES.json')):
  parent=read(G/'inputs'/'EYE_PARENT.json')['ciphertext']
  for row in read(p)['rows']:
   child=read(G/'inputs'/f'{row["name"]}.json')['ciphertext'];z=certify(parent,child,row['certificate']);assert z==row['independent_certificate'];certs.append(dict(name=row['name'],label=z['label']))
 for phase,path,num in [('PILOT',R/'PILOT.json',2),('GATE',R/'GATES.json',4)]:
  if not path.exists():continue
  for row in read(path)['rows']:
   cases=[grade_case(f'{phase}_{row["machine"]}_{i}')for i in range(num)];assert cases==row['cases'];grades.append(dict(phase=phase,machine=row['machine'],correct=[c['correct']for c in cases],grades_agree=True))
 for p in sorted((G/'outputs').glob('*.json')):
  o=read(p);c=read(G/'inputs'/p.name)['ciphertext']
  if p.stem.startswith('EYE_')and '_CONTROL'not in p.stem:assert c==read(G/'inputs'/'EYE_PARENT.json')['ciphertext'],('EYE_PARENT_COPY_CHANGED',p.stem)
  assert sorted(c['key']for c in o['candidates'])==o['keys']
  for candidate in o['candidates']:
   assert digest(candidate['plaintext'])==candidate['text_sha256']
   assert M.physical_encrypt(o['machine'],candidate['key'],candidate['plaintext'])==c;physical+=sum(map(len,c))
  assert o['status']=='EXHAUSTIVE'and o['covered_keys']==o['domain']
 rec=read(R/'CENSUS_RECOUNT.json');assert len(rec['rows'])==len(list((G/'outputs').glob('*.json')));assert rec['all_agree']
 dr=read(R/'DEPTH_RECOUNT.json');assert dr['all_agree']and len(dr['rows'])==9*(len(read(R/'PILOT_DEPTH.json')['rows'])+len(read(R/'DEPTH.json')['rows']))
 write(R/'RECOUNT.json',dict(label='PASS',sealed_outputs=len(set(seals)),seal_entries=len(seals),certificates=len(certs),certificates_all_independently_recounted=True,grades=grades,physical_reencrypted_characters=physical,full_domain_censuses=len(rec['rows']),depth_batches=len(dr['rows']),all_saved_censuses_independently_recounted=True,eye_parent_copies_verified=True,same_executor_procedural_separation=True,not_OS_or_human_blinded=True));clock('final_recount_checkpoint',censuses=len(rec['rows']),certificates=len(certs),depth_batches=len(dr['rows']))
def check_certificate(row):
 name=row['name'];parent=read(G/'inputs'/f'{name}.json')['ciphertext'];child=read(G/'inputs'/f'{name}_NULL.json')['ciphertext'];ans=read(G/'answers'/f'{name}.json');assert sha(G/'inputs'/f'{name}.json')==row['input_sha256']and sha(G/'inputs'/f'{name}_NULL.json')==row['null_sha256']and sha(G/'answers'/f'{name}.json')==row['answer_sha256'];assert provenance(ans['source'])==1027;z=certify(parent,child,row['certificate'],ans['source']['pairs']);assert z==row['independent_certificate'];return dict(name=name,label=z['label'])
def manifest():
 rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():rows.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(R/'GENERATED_MANIFEST.json',dict(files=rows,files_count=len(rows),total_bytes=sum(r['bytes']for r in rows),scope='Only this taskownedignoredgeneratedtree',regeneration='SeeREPRODUCE.md; publicbookrawhashespinned,inputsseedreplayed,outputsneverrerunagainstEye.'))

def report():
 clock('close_report_before')
 p=read(R/'PROPOSALS.json');pilot=read(R/'PILOT.json')['rows'];gates={r['machine']:r for r in read(R/'GATES.json')['rows']};eyes={r['machine']:r for r in read(R/'EYE_RESULTS.json')['rows']};depths={r['machine']:r for r in read(R/'DEPTH.json')['rows']};aliases={r['machine']:r for r in read(R/'PRE_GATE_AUDIT.json')['naming_aliases']};rec=read(R/'RECOUNT.json')
 now=datetime.datetime.now(datetime.timezone.utc);minutes=(now-START).total_seconds()/60;machine=used()/60
 assert len(eyes)==8 and all(r['label']=='EYE_EMPTY'for r in eyes.values()),'Report must reflect any candidate or incomplete run explicitly'
 lines=[
 '# Marathon 67: globally keyword-mixed naming with CL actions','',
 'No readable Eye text appeared. All eight machines recovered both pilot plants and all four fresh owner-gate plants exactly. Each authorized one-shot Eye search exhausted its paid key domain with zero legal keys.','',
 f'Step 974, lane 3. Start UTC **{START.isoformat()}**; report UTC **{now.isoformat()}**. Awake **{minutes:.3f}/210 minutes**, conservatively summed machine **{machine:.3f}/180 minutes** at report generation. FINAL.json includes closeout. One numerical worker and one library thread were used. The Mac no-sleep contract makes elapsed UTC a conservative awake clock; no system, power or event logs were consulted.','',
 'The proposal freeze contains eight machines from four new reasoning personas of one executor: crossword setter, ship signal officer, library cataloguer and Finnish weaving-pattern designer. Their names were checked against M59–M66. Five exact CL/naming combinations are scoped NEW; KF, CT and RF are disclosed extensions. Keyword, columnar, Josephus, Fisher-Yates and riffle primitives are inherited. The anchor **new1326 = KF** uses the unchanged 968 CL actions.','',
 f'The frozen public English/Finnish word list contains **{p["word_count"]:,} words**. One naming word plus four independent A27 action symbols costs **{p["key_count"]:,} keys = {p["key_bits"]:.6f} bits** per machine. Pooling the eight machines costs three additional menu bits. No rotation, route, seed or initial state is fitted for free. These are restricted global naming priors, with no claim that their support exceeds the earlier block-naming domain.','',
 'NAMING_RECIPES.md gives the exact site-to-label recipes, constants, action formula and naming alias counts. Its definitions match the pre-plant executable freeze.','',
 'Each body resets the deck, emits D[3a], and applies the exact CL permutation from 968. Every action moves the previously emitted face outside the next reader bank, proving that adjacent doubles are impossible for every paid key. For each of the 27 values of action symbol zero, the reader orbit using only letters a = 0 mod 4 covers all 83 sites; consequently all labels are reachable under every key. Identical plaintext substrings act by the same sequence of permutations, so different starting decks induce one fixed output-label bijection across the copied substring.','',
 'PROPOSALS.json was committed before compilation, controls or plant generation. Engine source was drafted during public metadata fetching; no solver data informed the freeze. The production engine uses literal word-prefix trie nodes. When a requested label has different initial sites among the remaining words, it branches a keyword prefix, sometimes reaching the complete word. It assigns no free glyph names. Action coordinates bind only at first dependency, and every rejected subtree charges all unbound keyword/action completions.','',
 'Reduced-deck controls compare complete key and plaintext sets and body maxima on **64 packets / 62,208 complete-key trials**. All **24 injected faults** were caught: wrong naming inverse, action direction and reset. Separate depth and recount controls include 21-packet batches. The CL rank tables agree with the pinned 968 formula in **60,507 integer cells**. The independent recount binds the complete naming word first, uses reversed body order and full forward decks, and has no production trie or cached return-site recurrence.','',
 '|Machine and naming method|Novelty|Distinct namings / 3030|Pilot correct /1027; null keys|Forecast seconds|Gate correct /1027|Eye|',
 '|---|---|---:|---|---:|---|---|']
 for row in pilot:
  m=row['machine'];prop=next(r for r in p['proposals']if r['machine']==m)
  lines.append(f'|{m}: {prop["description"]}|{prop["novelty"]}|{aliases[m]["distinct_namings"]}|{[c["correct"]for c in row["cases"]]}; {[c["null_legal"]for c in row["cases"]]}|{row["forecast_seconds"]:.3f}|{[c["correct"]for c in gates[m]["cases"]]}|{eyes[m]["label"]}|')
 lines += ['',
 'All eight pilot labels are PILOT_RECOVERS; all eight gate labels are GATE_PASSES. The 16 pilot plants and 32 gate plants have exact selected plaintexts. All 48 matched synthetic nulls exhaust with zero legal keys, so none can produce readable text. Multiple keyword keys occur in CT and RS, but every admitted key gives the same planted plaintext. No language score or projection selects outputs.','',
 'All 32 pilot outputs were sealed before grading. Each gate sealed its eight outputs before grading. Pilot books are PG25001 and PG25002; gate books are PG25003, PG25004, PG25005 and PG25006. Each machine uses fresh seeds with those books; this does not create independent new books per machine. Word-list-only sources are PG25007 (English, Fifty soups) and PG79219 (Finnish, Suomenselän vieriltä). Neither is used as a plant. Plant windows are verbatim normalized prose with artificial seams and 969’s conditioned 18 copied pairs, not continuous documents. Source-window replay verifies all 1,027 characters per packet.','',
 'Freshness checks cover the available published 958–972 source receipts and the read-only lane 1 step 973 freeze, which explicitly reuses the step 972 plants. Book IDs and four normalized hash variants were checked. The word-list source IDs have no earlier ledger/map mentions. SOURCES.json and PRE_GATE_AUDIT.json retain book titles, URLs, hashes and exclusions. Non-Finnish metadata candidates were rejected before plants. The English word source supplies 982 eligible words; the frozen union has up to 2,048 words per language.','',
 'CT and DG depend on keyword order patterns and admit naming aliases. RS’s secondary sort key is total, so earlier sorting passes are overwritten: its naming depends on the final symbol and word length. Its nominal word price is fully paid and censused, but it supplies fewer than 3,030 distinct namings. This limitation does not inflate distinct plaintext counts or change any frozen setting.','',
 'EYE_RUN974.md and EYE_FREEZE974.json were committed and pushed before Eye bytes were read or hashed. The framed packet SHA is 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. Four certified Eye-parent nulls ran first for each pass and had zero keys. Then exactly one joint parent census ran per machine. Twenty additional nulls per machine supply report-only depth comparisons; they are not recovery or acceptance criteria. Seeds are 974900000+4j+i for the four controls and 974910000+100j+i for the 20 reports, where j follows the frozen cheapest-first order.','',
 '|Machine|Eye body depths|20 report-null maxima|Body indices above all 20 (0-based)|',
 '|---|---|---|---|']
 for m,d in depths.items():lines.append(f'|{m}|{d["eye_depths"]}|{d["null_max"]}|{d["above_all20"]}|')
 lines += ['',
 'Across all machines, Eye maxima range from 15 to 25 symbols; the 20-null maxima range from 17 to 27. Only KF’s ninth body exceeds all 20 controls, at 25 versus 22. This selected comparison is report-only.','',
 'These are separate per-body maxima over keys. Different bodies can attain their maxima under different keys; no joint-prefix claim follows. Comparisons are descriptive and dependent. There is no selected significance threshold, new cipher SIGNAL, family exclusion or Tier 2 promotion.','',
 '|Machine|Plant depths, both plants|First null depths|Second null depths|',
 '|---|---|---|---|']
 for d in read(R/'PILOT_DEPTH.json')['rows']:lines.append(f'|{d["machine"]}|{L}|{d["null_depths"][0]}|{d["null_depths"][1]}|')
 lines += ['',
 f'Independent closeout verifies **{rec["full_domain_censuses"]} full-domain censuses**, **{rec["depth_batches"]} depth batches**, **{rec["certificates"]} null certificates**, all seals and grades, and **{rec["physical_reencrypted_characters"]:,} characters** of physical re-encryption. The copied 959 independent block detector agrees with the native detector on every distinct parent. Answer separation is procedural within one executor, not OS-enforced or human blinding.','',
 'No machine was SEARCH_TOO_SLOW and no parent-plus-four-null forecast exceeded 25 machine minutes. **No long-job draft was needed or submitted.** The conservative forecasts include cold setup and are measured extrapolations, not bounds. The occupied 44-hour joint job was not read, modified, stopped or resubmitted. Earlier Eye runners were not rerun.','',
 'The initial filename inventory under results was broader than the exact-path rule. No private or historical-answer content was opened; subsequent content reads used named allowlists.','',
 'Scientific and temporary writes stay in owned repository paths. Bulk books, inputs, evaluator answers, outputs, binaries and caches are ignored, with sizes and hashes in GENERATED_MANIFEST.json. No private fixture, scratch content, historical Eye answer, game/Steam/save/login, package installation, contact, external research post, other-process intervention, system/power setting or event log was accessed. Shared ledger, map, README and AGENTS files remain lane 1 owned. The 98% plus proven-equivalence owner gate is unchanged.','',
 'NEXT: Test a two-word globally mixed glyph-naming prior with the same CL actions on fresh synthetic plants, measuring recovery power before any new owner gate.']
 (ROOT/'notes/MARATHON67_20261103.md').write_text('\n'.join(lines)+'\n')
 pending=[
 'Marathon 67 tested eight keyword-mixed glyph-naming machines, including five scoped new combinations; all 16 pilot plants and 32 gate plants recovered exact text, with 48 empty matched synthetic nulls. Every authorized Eye pass was empty, with depth compared against 20 certified report-only nulls per machine; no readable Eye text or new SIGNAL appeared.','',
 '|Tier 1 / ID|Hypothesis and expected observation|Test and numerical result|Verdict|',
 '|---|---|---|---|']
 for row in pilot:
  m=row['machine'];prop=next(r for r in p['proposals']if r['machine']==m);d=depths[m]
  pending.append(f'|Tier 1 / {prop["id"]} / {m}|{prop["description"]} names 83 glyphs for CL; a legal key would decode all nine bodies and re-encrypt exactly.|30.584652 bits; pilot 2/2 exact, gate 4/4 exact; six matched synthetic nulls empty; Eye 0 keys; four parent nulls empty; Eye depth {min(d["eye_depths"])}–{max(d["eye_depths"])} versus 20-null maxima {min(d["null_max"])}–{max(d["null_max"])}. [Report](https://github.com/vycdev/NoitaEyePuzzle/blob/main/notes/MARATHON67_20261103.md).|NOTHING / EYE_EMPTY; {prop["novelty"]}, finite prior only|')
 (ROOT/'notes/pending/step974_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n');clock('close_report_checkpoint')
if __name__=='__main__':stage('close_'+sys.argv[1],globals()[sys.argv[1]])
