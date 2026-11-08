"""Final report presentation only; no solver, input or verdict changes."""
from mg1189_common import *

def main():
 clock('final_report_review')
 power=read(R/'POWERED1189.json');menu=read(R/'MENU1189.json');death=read(R/'FIRST_DEATH1189.json')
 res=read(R/'RESOURCES1189.json');rep=read(R/'REPLAY1189.json');cert=read(R/'FORM_BIGRAM_CERTIFICATE1189.json')
 now=dt.datetime.now(dt.timezone.utc)
 lines=['# M1GATE — step 1189, lane 3','','No readable Eye text appeared. The fresh M1-3 ciphertext-only power pilot failed, so its owner gate and Eye recovery decode were not run. The separately authorized prefix-legality test and M1-6 C12 menu remained unresolved.','',
 f'Start: **{START.isoformat()}**. Final review: **{now.isoformat()}**, **{(now-START).total_seconds()/60:.3f} charged awake minutes** of 210. The loop restart resumed the same window. All elapsed time is charged on the nonsleeping Mac. One numerical worker, one library thread, and a 6 GiB cap per monitored child were retained. Each stage was committed and pushed.','',
 '## Model and controls','',
 'M1-3 is a second profile-compatible member chosen for decodability on exposed synthetic plants, independently of any new Eye outcome. It is a subset of M1-6; conclusions here do not exclude the larger family. Its paid key is **489.332770221454 bits = 446.538782701982 AF + 42.793987519471 tau**. There are **3^27 = 7,625,597,484,987** numeric tau choices. The inherited rank/shared-shift alias quotient is retained; no 3! quotient applies. The cached native engine is unchanged.','',
 'Controls passed: 12 reduced exhaustive solution-set comparisons at r=3; two reset-fault boundary checks; the injectivity fault; 1,027/1,027 supplied-key recovery and independent physical replay; and a proved wrong-tau fault. The new sound M1-6 prefilter kept all four true gate cribs, rejected two proved reset faults, and kept 24 fresh supplied-key support controls.','',
 'Fresh plants use PG98, A Tale of Two Cities, and PG13580, Helsinkiin, disjoint from committed 1183/1186 source metadata. They follow the 1183 segmented word-boundary suffix law with its fixed opening/mask/copied-source relationships. They are not nine continuous unedited texts. One book per language limits transfer. An inherited historical-use sentence in SOURCES1189 refers to the earlier 1186 books; its actual selected book records are 98/13580.','',
 '## Fresh R ladder and gate','',
 'R supplies no plaintext, naming or tau. All four outputs were sealed before grading. Answers, solver inputs and outputs occupy separate procedural files under one executor; this is not independent or OS-enforced blinding. Matched nulls retain each body’s first 49 glyphs and full histogram, independently shuffling its tail under the reserved seed.','',
 '|Case|Status|Correct / 1,027|Seconds|','|---|---|---:|---:|']
 for name,g in zip(['English plant','Finnish plant','English matched null','Finnish matched null'],power['grades']):
  correct=g.get('correct');lines.append(f'|{name}|{g["status"]}|{correct if correct is not None else "not returned" if "correct"in g else "—"}|{g["seconds"]:.3f}|')
 lines +=['',
 'The English alternative re-encrypts all nine messages exactly under a legal key, certifying all six differences as ciphertext-equivalent. **POWERED1189 FAIL:** only one of two plants meets ≥1,007 correct plus equivalence; both nulls are UNSAT. Full null-legality proofs remain complete even though their boundary localization caps.','',
 '**WALL1189** follows the frozen rule. The four-case R owner gate was not generated or run, and **EYE_NOT_RUN1189** records that no M1-3 recovery decode was authorized. Gate and power failures are not model exclusions.','',
 '## Prefix legality and first death','',
 'FREEZE1189 and FREEZE1189M were pushed before any Eye byte. The cached packet matched SHA-256 92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f; the first import followed commit 56b4de3f2. All nine public tree/mask/copied-span facts and the prior profile were already exposed; no held-out-message claim is made.','',
 'The initial iid0 probe capped at 240.017 seconds with a length-1 witness. This triggered the frozen fallback: Eye plus iid0/opening0 at equal 600-second caps, followed by the six additional frozen controls at the same cap. The probe is excluded from the rank. A death cell is one-based and body-major; 1,028 denotes full survival when not excluded.','',
 '|Input|Status|Certified prefix|Death interval|Seconds|','|---|---|---:|---|---:|']
 for x in death['rows']:lines.append(f'|{x["label"]}|{x["status"]}|{x["solved_horizon"]}|{x["interval"]}|{x["seconds"]:.3f}|')
 lines +=['',
 '**UNKNOWN.** The Eye rank is **1–9 among the nine measured packets**. Four frozen controls—iid1, iid2, opening1 and opening2—were not run under the fallback; the all-twelve-control rank remains 1–13. No censored interval is promoted to an exact rank or exclusion. The 1186 record supplied exact body-major ranking but no numerical SURVIVAL_EXCESS threshold; the descriptive all-controls rule was explicitly frozen in 1189 before Eye access. Its result remains UNKNOWN under censoring.','',
 '## M1-6 C12 fallback menu','',
 'This uses the existing 1186 M1-6 C12 owner-gate PASS, 4/4 at 120 seconds per case. Cribs supply the first 12 letters of every body, matching that gate’s 108-cell framing. The shorter 1179 consumer-specific OPEN projections are not used. All menu full calls retain 30-second caps.','',
 'The prefilter uses a necessary condition: equal effective phase implies the same letter if and only if the glyph is the same. It forbids incompatible tau pairs and applies arc consistency, retaining the union over all four periods. It relaxes the AF parameters, so a survivor is not a key.','',
 '|Bank part|Entries|Old cell-3 contradictions revived|Whole-prefilter survivors|','|---|---:|---:|---:|',
 '|Real forms|1,024|1,024|0|','|Real LEGACY|1,240|1,018|131|','|Form decoys|1,024|85|742|','|LEGACY decoys|1,240|89|897|','',
 f'A separate explanatory replay finds **{cert["literal_bigram_rejections"]}/1,024 direct contradictions at zero-based model cell 4**. Every form puts SPACE after SPACE there in E1 and W2, forcing one shared glyph under every key, whereas the observed glyphs are 13 and 54. Thus all forms are exactly rejected despite their cell-3 revival. The full witness list is hashed in FORM_BIGRAM_CERTIFICATE1189.','',
 'Eight real and eight decoy full-engine timing calls were interleaved at 30 seconds, including diagnostic probes of known prefilter rejects. The measured pair estimate was 61.773 seconds, selecting a ranked prefix of 99 pairs. Proven rejects remain UNSAT even when their separate timing probe caps; raw engine statuses are retained. Further ranked pairs used the remaining scaling budget. The frozen ordering left all 131 LEGACY survivors uncalled.','',
 '|Bank|SAT|UNSAT|CAPPED|UNRUN|','|---|---:|---:|---:|---:|']
 for b in ('real','decoy'):
  c=menu['counts'][b];lines.append(f'|{b}|{c["SAT"]}|{c["UNSAT"]}|{c["CAPPED"]}|{c["UNRUN"]}|')
 lines +=['',
 '**MENU_EXCESS UNRESOLVED.** The 1179 rule requires at least four more real SATs and both complete equal-count banks without capped/unrun survivors. There were no SATs. No text was projected from incomplete keys. Every returned Eye SAT would require exact re-encryption, unchanged A27 v3 grading and a per-body equal-unigram shuffle decoy; no such full SAT occurred.','',
 '## Optional scaling and verification','',
 'The exposed r=4 R pilots capped at 600.745 and 600.451 seconds. The r=5 pair is UNRUN_TIME_LIMIT because both fixed 600-second calls could not fit before the closeout reserve. These pilots reuse the exposed 1186 development texts, not the fresh 1189 books, and earn no gate credit.','',
 f'Independent literal physical replay passes **{rep["returned_keys"]} returned full/prefix keys and {rep["returned_cells"]:,} characters**. A separate alphabet audit verifies A27 for every returned token. Five synthetic answers and 109 native request files regenerate exactly; no new searches were run during regeneration. All **{res["monitored_children"]} monitored children are reaped**; peak RSS is **{res["peak_rss_bytes"]/1024**2:.2f} MiB**. No task helper remains running. The generated manifest records hashes, sizes, dependencies and regeneration commands.','',
 'Only task-owned scripts, receipts, ignored bulk, this report and the step1189 pending handoff were modified. Shared IDEAS/README/AGENTS/map files were not edited. The initial filename-only lookup included results with 1179/1186 globs and was broader than the exact-path rule; subsequent content reads used task allowlists. No private fixture, historical Eye answer, other-lane output content, game/account/login data, external posting/contact, global installation, unrelated-process intervention, system/power settings or event logs were accessed. The long job was read only through its status command. A missing pending directory after parallel ledger cleanup was recreated for this task’s file.','',
 'Receipts: [pins](../results/m1gate_1189_20261108/PINS1189.json), [power](../results/m1gate_1189_20261108/POWERED1189.json), [freeze](../results/m1gate_1189_20261108/FREEZE1189.json), [first death](../results/m1gate_1189_20261108/FIRST_DEATH1189.json), [menu](../results/m1gate_1189_20261108/MENU1189.json), [form proof](../results/m1gate_1189_20261108/FORM_BIGRAM_CERTIFICATE1189.json), [replay](../results/m1gate_1189_20261108/REPLAY1189.json), [resources](../results/m1gate_1189_20261108/RESOURCES1189.json), [manifest](../results/m1gate_1189_20261108/GENERATED_MANIFEST1189.json).','',
 'NEXT: Run the 131 surviving LEGACY cribs with paired decoys through the frozen M1-6 C12 solver.']
 path=ROOT/'notes/M1GATE_20261108.md';path.write_text('\n'.join(lines)+'\n')
 pp=ROOT/'notes/pending/step1189_IDEAS_ROWS.md';s=pp.read_text()
 for a,b in [('in185.079s','in 185.079 s'),('capped600.043s','capped at 600.043 s'),('FAIL1/2','FAIL 1/2'),('Equal600s','Equal 600 s'),('separate240s','separate 240 s'),('revives1179forms','revives 1179 forms'),('on4true cribs/2faults/24fresh supports','on 4 true cribs / 2 faults / 24 fresh supports'),('cell3 but0/1024','cell 3 but 0/1024'),(';131/1240LEGACY','; 131/1240 LEGACY'),('Inherited4/4C12gate; paired30s','Inherited 4/4 C12 gate; paired 30 s')]:s=s.replace(a,b)
 pp.write_text(s)
 f=read(R/'FINISH1189.json');f.update(final_utc=now.isoformat(),final_awake_seconds=(now-START).total_seconds(),report=pin(path),handoff=pin(pp));write(R/'FINISH1189.json',f)
 checkpoint('stage4 readable final report and verified handoff')

if __name__=='__main__':main()
