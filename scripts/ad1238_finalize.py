"""ACTDEC compact scientific closeout; no new cipher experiments."""
from ad1238_run import *

def prose_spacing(s):
 fixes={'toA27':'to A27','allplants':'all plants','PublicPG':'Public PG','actualS3':'actual S3','XYZplant':'XYZ plant','globalx/y/zpermutation':'global x/y/z permutation','latentwto q':'latent w to q','ordinaryj/eletters':'ordinary j/e letters','globalx/y/zconstruction':'global x/y/z construction','pilottrigger':'pilot trigger','300 snominal':'300 s nominal','EyeRcalls':'Eye R calls','cribmenus':'crib menus','readableEyeoutputs':'readable Eye outputs','positivecontrols':'positive controls','fullSAT':'full SAT','baselineclang++calls':'baseline clang++ calls','withclang++-O3-std=c++17':'with `clang++ -O3 -std=c++17`','andC12':'and C12','admissionPASS':'admission PASS','admissionFAIL':'admission FAIL','freshplants':'fresh plants','protectedshuffles':'protected shuffles','nativecontrols':'native controls','globalKlein':'global Klein','readablenulls':'readable nulls','exhaustiveHallchecks':'exhaustive Hall checks','legalplants':'legal plants','FIconditionalplants':'FI conditional plants','parentsroots':'parent roots','unequalproducts':'unequal products','keyfits':'key fits','Allboundedsearch':'All bounded search','R9/9':'R 9/9'}
 parts=re.split(r'(`[^`]*`|\[[^\]]*\]\([^)]*\))',s)
 for i in range(0,len(parts),2):
  parts[i]=re.sub(r'(?<=[a-z])(?=[0-9])|(?<=[0-9])(?=[A-Za-z])',' ',parts[i])
  for old,new in fixes.items():parts[i]=parts[i].replace(old,new)
 out=''.join(parts).replace('std::movewarnings','`std::move` warnings').replace('unqualified`std::move`','unqualified `std::move`')
 return out.replace('02816852 c','`02816852c`').replace('55 d 68 d 544','`55d68d544`').replace('2026-11-09 T','2026-11-09T').replace('2026-11-10 T','2026-11-10T')

def main():
 clock('closeout_start');disk('closeout_start');base=read(R/'LADDER1238.json');imp=read(R/'IMPROVEMENT1238.json');ad=read(R/'TAIL_ADMISSION1238.json');tr=read(R/'TAIL_ROOTS1238.json');sources=read(R/'SOURCES1238.json');controls=read(R/'ENGINE_CONTROLS1238.json');rows=[]
 for item in base['summary']:
  gg=[r for r in base['rows']if r['rung']==item['rung']and r['kind']=='plant'];raw=sum(bool(r.get('valid'))and r['correct']>=1007 for r in gg);rows.append(dict(rung=item['rung'],at98_legal_replay=raw,strict_global_Klein=item['plants_at98'],exact=item['exact'],correct=item['correct'],readable_nulls=item['readable_nulls']))
 qualifier=dict(utc=utc(),owner_rule='>=98% plus every remaining difference witnessed by exact full re-encryption under a legal model key. The frozen ACTDEC success rule additionally demanded one global permutation ofx/y/z.',scope='Do not silently equate those two rules. Keep originalstrictgrades unchanged; supplemental legal-replay counts are descriptive. The below20powerfailure,0pilottrigger andC12failure are identical under either interpretation, so no actual-fit permission is created.',rows=rows,code=pin(Path(__file__)))
 dump('EQUIVALENCE_QUALIFICATION1238',qualifier)
 ir=imp['rows'];ip=sum(bool(r.get('valid'))and r['correct']>=1007 for r in ir if r['kind']=='plant');strict=sum(r['success']for r in ir if r['kind']=='plant');c0=next(r for r in rows if r['rung']=='0');c12=next(r for r in rows if r['rung']=='C12');assert max(c0['at98_legal_replay'],ip)<2 and c12['at98_legal_replay']<3,'CONDITIONAL_STAGES_REQUIRED_BEFORE_CLOSEOUT'
 dump('ROUTES1238',dict(utc=utc(),pilot=0,gate=0,Eye_R=0,crib_menus=0,readable_Eye=0,reason='No ciphertext-onlyrungreaches2/4;C12doesnotreach3/4. Stages2/3/4noteligible,notexternalblockers. Tailrootchecksonly; no keyfit.',improved0_at98=ip,improved0_strict=strict,held_back_plants_generated=0,held_back_sources_used_for_training=False))
 (R/'REQUEST_DRAFT_1238.md').write_text('Unsubmitted ACTDEC request draft. No job was submitted. Ciphertext-only power and C12 power both failed; no Eye R or BANK1236_SP menu is authorized. No bank entries were opened or called. A future direction needs its own frozen synthetic power demonstration.\n')
 dump('TEMP_PATH_DEVIATION1238',dict(utc=utc(),calls='Two initial direct baseline clang++ compilations',inherited_TMPDIR='/var/folders/hm/mnf_m3g51_d_r70bwck_8pl40000gn/T/',scope='Task-local temporary-file confinement was not explicitly enforced for those calls. Compiler-managed temporary paths were not inventoried; no outside-directory inspection or cleanup.',later_compiles='Python utility sets TMPDIR/TEMP/TMP to generated/ad1238/tmp.',persistent_outputs='All explicit source, binary, cache, data and receipt outputs are inside owned repository paths.'))
 children=[json.loads(s)for s in(R/'CHILDREN1238.jsonl').read_text().splitlines()];active={};peak=0;launched=0
 for e in children:
  if e['action']=='launch':active[e['pid']]=e;peak=max(peak,len(active));launched+=1
  else:assert e['pid']in active;active.pop(e['pid'])
 assert not active and peak<=2
 parsed=[]
 for p in sorted((ROOT/'scripts').glob('ad1238*.py')):ast.parse(p.read_text());parsed.append(str(p.relative_to(ROOT)))
 # Audit the exact reservation union again after concurrent-lane rebases.
 import ad1238_stage0 as st
 audit_source=__import__('inspect').getsource(st.audit).replace("G/'reservation_audit.json'","G/'reservation_audit_post.json'").replace("dump('RESERVATION_AUDIT1238'","dump('RESERVATION_POSTCHECK1238'")
 ns=st.__dict__.copy();exec(compile(audit_source,'reservation_postcheck','exec'),ns);ids,titles=ns['audit']()
 for b in sources['books']:
  assert b['book']not in ids and norm(b['title'])not in titles,('LATE_RESERVATION_COLLISION',b['book'])
 dump('FINAL_CHECKS1238',dict(utc=utc(),python_parse=parsed,children_launched=launched,children_reaped=launched,peak_workers=peak,active_children=0,hall_exhaustive_checks=200,known_key_packets=28,faults=4,source_IDs_disjoint_after_rebase=True,heldback_sources=4,heldback_plant_count=0,free_disk=disk('closeout_verify'),elapsed=clock('closeout_verify')))
 lines=[]
 for r in rows:lines.append(f"| {r['rung']} | {r['at98_legal_replay']}/4 | {r['strict_global_Klein']}/4 | {r['exact']}/4 | {', '.join(map(str,r['correct']))} | {r['readable_nulls']}/2 |")
 source_lines='\n'.join(f"* {b['role']} / {b['language']}: [{b['title']}]({b['url']}) (`{b['book']}`)."for b in sources['books'])
 early=read(R/'RESERVATION_AUDIT1238.json');reg=read(R/'REGIN_CHECKS1238.json');differ=[]
 for c in read(R/'LADDER_SEAL1238.json')['outputs']:
  if c['kind']!='plant'or c['rung']!='49':continue
  a=read(ROOT/c['answer']['path']);rr=read(ROOT/c['output']['path']);ds=[dict(body=b,clock=t,planted=u,recovered=v)for b,(p,q)in enumerate(zip(a['latent'],rr['latent']))for t,(u,v)in enumerate(zip(p,q))if u!=v];differ.append(dict(case=c['label'],latent_differences=ds,exact_legal_reencryption=True))
 dump('NONKLEIN_EXAMPLES1238',dict(utc=utc(),scope='Post-answer engineering observations, not a gate, language reading or complete classification of equivalence.',rows=differ))
 status='PASS'if ad['status']=='PASS'else'FAIL';tailtext=f"Tail admission **{status}**: {ad['joint']}/200 joint plants, {ad['strict']}/200 strict, {ad['physical']}/200 physical; target misses: {', '.join(ad['target_misses'])or'none'}. Its {ad['iid_trials']} separately declared iid witness draws supply a witness: {bool(ad['witness'])}."
 maxdepth=[r.get('max_depth')for r in ir];overruns=[max(0,(r.get('native_seconds')or 0)-300)for r in ir];dump('BUDGET_ACCOUNTING1238',dict(utc=utc(),nominal_case_seconds=300,native_seconds=[r.get('native_seconds')for r in ir],overshoot_seconds=overruns,max_overshoot=max(overruns),cause='Native clock polled only every128beam states; dense Hall filtering made those intervals too long. Preserved implementation defect, not a larger authorized budget.',interpretation='All six improved outputs fail; zero complete candidates or leaves, so no over-cap result receives success or gate credit. The whole run stays inside its4hawake limit. Future implementation must poll at every expansion and expensive-propagation boundary.'));nullread=sum(r['readable']for r in ir if r['kind']=='null');elapsed=clock('report_write')
 text=f'''# ACTDEC — step1238, lane2

No readable Eye text appeared. The new shared-law decoder passes its engineering controls but no rung below20powers, and the ciphertext-only improvement remains unpowered. No pilot, owner gate, fitted Eye R or opening menu is eligible. The tail is a source-prior design check only.

## Timing, scope and pins

Start **{START.isoformat()}**, UTC start date2026-11-09; four-hour charged-awake deadline **{END.isoformat()}**. Elapsed at report generation: {elapsed:.3f}s. The Mac is declared never to sleep; elapsed UTC is charged, without power/event-log inspection. CLOCK1238 and DISK1238 record stage/batch checks. Stage1stays under100minutes; tail has its own1800second limit. Source selection, compilation, replay, all ladder cases and the single improvement round are included.

Initial disk free:26,640,000KiB; launch floor6GiB, own ignored bulk cap3GiB. At most two single-thread numerical children run concurrently; the controller waits/serializes inputs. All {launched} numerical children are reaped, peak{peak}. All explicit persistent outputs are task-local; the initial compiler temporary-directory deviation is disclosed below. No private fixture, scratch search, forbidden host/inventory, long-job clone, game, login, account, job submission, contact, external research post, settings change or other-process intervention. Git pushes are the expressly requested repository checkpoints. Shared ledgers/maps/AGENTS/README were not edited, and no map build was run.

PINS1238 records S3 at `02816852c`, root/parent metadata at `55d68d544`, LATE_FREEZE1233 and the unchanged A27v3 rule `cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69`. The exact1230cohort is read only for necessary tail roots, through the1233corrected ciphertext-only caches and their committed hashes. No actual-input key fitting occurred.

## Sources and reservations

The initial exact-token union covers {early['files']} committed RESERVATIONS files through1237, with{early['IDs']} ID tokens and{early['titles']} normalized whole titles. RESERVATIONS1238 and seeds **1238000000000–1238009999999** were pushed before any fresh plant. A post-rebase union audit again finds all eight selected IDs/titles disjoint. No substring ID filtering or scratch traversal is used. Finnish sources are narrative/critical essays from public Wikisource, not administrative material; the two development essays share Juhani Aho as author, so they are not independent authors. The source bodies are normalized toA27; allplants are the disclosed engineered copy/neutral-word law, not unedited prose.

{source_lines}

Only the four development sources train EN/FI interpolated conditional1–4gram tables. The four held-back sources generate **zero plants** and enter **no language table**, since the gate is ineligible. PublicPG11/84 reconstruct the unchanged report-only A27v3 scorer, not the beam's development language model.

## Engine and agreement

The decoder jointly searches all nine chronological decks and one shared83-site naming. It maintains inverse-naming domains, singleton/identical-domain Hall propagation, and exact bipartite matching. The18actualS3inner-copy classes are shared variables. Their observed glyph bijections are active as soon as both relevant structural prefix states are captured: for site-domain x, the target is `P_target(P_source^-1(x))`. This propagates before the full copied word is decoded. Captured known words propagate both forward and backward. The full-prefix-product54/58bridge transfers its deck state before the other body reaches its anchor; exact arrival comparison still applies. This enforces the broad legal1233source law, without supplying the canonical palindrome/XYZplant prior.

The first engine uses a language-ranked beam of64/192/512states with three prospective restarts and rotated body priorities. Beam pruning is a search limitation, never an UNSAT proof. Every returned leaf is independently checked against all1,027ciphertext cells using a separate full-permutation re-encryption, legal source classes and the exact prefix-product bridge. Solver working directories contain serialized ciphertext, model, allowed prefix and optional supplied-key controls; answer packets remain in the evaluator directory. This is audited serialization, not OS isolation.

**28/28 known-key packets agree exactly with the1233native decoder**, across all14late designs: **28,756characters**, same latent text, surface text and supplied naming. **4/4 faults are UNSAT in both engines**. The improved engine repeats28/28agreement and4/4fault rejection. Its all-different filter also matches complete enumeration on **200six-card domain instances ×720permutations**. These are engineering controls, zero gate credit.

## Frozen paired ladder and equivalence scope

LADDER_FREEZE1238 was pushed before four fresh development plants (2EN+2FI) and two protected-shuffle nulls. The six packets are paired across49/20/9/5/0known characters per body and C12(12letters in body0only). Each case has a300second cap, at most two workers. All36outputs are sealed and pushed before grades. The nulls preserve headers, S3patterns/entry relations, each body histogram and no doubles.

| Rung | >=98% + exact legal replay | Frozen global Klein rule | Exact text | Correct /1027 per plant | Readable nulls |
|---|---:|---:|---:|---|---:|
{chr(10).join(lines)}

There is **no powered rung below20**. Under the owner's broad98%+legal-equivalence rule, the lowest successful known-prefix rung is **L*=20**. Under the stricter frozen ACTDEC rule requiring a single globalx/y/zpermutation, no rung reaches3/4. The latter is an additional restriction of this run, not a change to AGENTS. EQUIVALENCE_QUALIFICATION1238 keeps both counts explicit; no original grade is overwritten or retroactively used for actual-input permission.

In particular, at49characters one candidate changes a lone latentwto q; another changes ordinaryj/eletters as well as rare letters. All are exact full legal alternative encryptions, but those ordinary-letter changes cannot be certified by the1233globalx/y/zconstruction. NONKLEIN_EXAMPLES1238 lists exact synthetic differences. This is an observation about model equivalence, not an Eye plaintext claim or a complete ambiguity classification. The below20failure,0pilottrigger and C12failure are identical under either counting rule.

## Single improvement and conditional stages

The lowest failing rung0is rerun once under IMPROVEMENT_FREEZE1238: eager forced frontier saturation, variable-assignment beam layers, full generalized all-different arc consistency via matching/alternating-cycle SCCs, and widths512/2048/8192. The model, sources, language tables, legal checks and300second caps remain fixed; this is a paired comparison after baseline answers, not new blind evidence.

Result: **{ip}/4 >=98% legal-replay plants**, **{strict}/4 under the frozen strict rule**, **{nullread}/2 readable nulls**. Statuses:{dict(collections.Counter(r['status']for r in ir))}; maximum depths:{maxdepth}. Dense early naming-domain matching is expensive; wider beams do not overcome the missing prefix. The native clock was checked only every128states; dense Hall filtering caused an actual per-case overrun of up to{max(overruns):.3f}s beyond the300snominal cap. This is an implementation deviation, explicitly preserved in BUDGET_ACCOUNTING1238. All six outputs have zero complete candidates/leaves, so none can benefit from time beyond the cap. The one authorized improvement is retained without another tuning/rerun round.

**0pilots; 0gates; 0EyeRcalls; 0cribmenus; 0readableEyeoutputs.** Stage2requires ciphertext-only2/4; C12menu requires3/4 and0decoy qualifiers. Neither holds. BANK1236_SP was not opened. REQUEST_DRAFT_1238 is unsubmitted and records ineligibility; no external blocker is invoked for these conditional skips. All caps/pruned searches remain UNKNOWN for family exclusion, with no new cipher SIGNAL or Tier2promotion.

## Tail: one matching card

TAIL_FREEZE1238 is pushed before200fresh conditional source plants,100EN+100FI. It removes full-prefix-product equality, keeps the shared anchor letter and actualS3classes, and recomputes both prefix products for every candidate anchor. A selected letter must land on one matching original card while the full83component products are unequal. At most32fresh source draws per case; no Eye data condition the choice. The other prefix/mask edits remain the disclosed prior. This is one new source composition, not a new independent action cipher or a decoder.

**200/200 literal card meetings, 200/200 unequal full prefix products, 200/200 exact independent full replays**. Both roots accept all200positivecontrols;200prefix faults die in R and200copy-pattern faults die in own, with individual death certificates preserved in the bulk receipt. {tailtext}

On the frozen Eye and eight exact1230parents, R survives **{tr['R_survive']}/9**, own survives **{tr['own_survive']}/9**; verdict **{tr['verdict']}**. There are {len(tr['death_certificates'])}actual-input death certificates. These are necessary relaxations, not fullSAT, a reading, a key fit or a new independent Eye contrast. The broad own root is deliberately the previous S3/entry relaxation with the full-product condition removed. No tail pilot or fitted Eye run is performed.

## Receipts and reproduction

Compact receipts are under `results/actdec_1238_20261109/`; ignored inputs, evaluator answers, native outputs, sources, tables and binaries are under `generated/ad1238/`. BULK_MANIFEST1238 records SHA256/size entries. The final checks parse every task Python source, verify all children are reaped and check the staged artifact budget/whitespace. Historical pins and receipt bytes are preserved. Initial reservation parsing and Python syntax mistakes were corrected before any affected fresh experiment; their task logs remain in the manifest. Compilation has only nonfatal unqualifiedstd::movewarnings. The two initial direct baselineclang++calls inherited macOS TMPDIR (`/var/folders/hm/mnf_m3g51_d_r70bwck_8pl40000gn/T/`) instead of explicitly setting the repository temp directory. Thus task-local temporary-file confinement was not enforced for those two calls; no system-temp scan or cleanup was performed. All Python-driven compiles and numerical helpers explicitly set TMPDIR/TEMP/TMP to `generated/ad1238/tmp`. This procedural deviation does not change the frozen synthetic inputs or results.

Reproduction from the pushed source pins: run `ad1238_stage0.py` in a clean task directory only to reconstruct its exact reservation snapshot/source inputs; compile `ad1238_solver.cpp` withclang++-O3-std=c++17; run `ad1238_run.py controls`, `freeze`, `ladder`; run `ad1238_make_r1.py`, then `ad1238_r1.py controls_r1`, `freeze_r1`, `improve`; run `ad1238_tail.py freeze_tail`, `main`; finish with `ad1238_finalize.py`, then `ad1238_verify.py` after the closeout output log has closed. The published freezes identify the actual pre-plant commits; replay must not overwrite the preserved receipts. All seeds, source byte hashes and table hashes are pinned. Native cap timing and beam totals are machine dependent.
'''
 (ROOT/'notes/ACTDEC_20261109.md').write_text(prose_spacing(text))
 nexttask='Benchmark an unknown-key single-card-bridge decoder on fresh EN/FI plants with the same paired known-prefix ladder.'if admitted(ad)else'Test a source prior that preserves one-card entry meetings while repairing the tail admission target misses, on fresh synthetic plants.'
 pending=f'''# Step1238 ACTDEC pending Tier1rows

The joint action-word decoder agrees with28known-key packets and4faults, but no rung below20powers; ciphertext-only recovery andC12both fail, so no pilot, gate or fitted Eye/menu is eligible. The single-card bridge tail gives200literal entries with unequal full prefix products; admission{ad['status']}, and the Eye plus eight parents have{tr['R_survive']}/9R and{tr['own_survive']}/9own-root survivors.

| ID | Hypothesis | Expected observation | Test | Result | Numerical line |
|---|---|---|---|---|---|
| ACTDEC1238-ENGINE | Early shared naming/Hall, S3transports and bridge propagation make the1233law decodable with shorter cribs | >=3/4freshplants below20letters/body, physical replay | Pushed paired300s ladder,2EN+2FI+2protectedshuffles;28nativecontrols+4faults | UNCLEAR | Legal-replay98%:49=4/4,20=4/4,9=2/4,5/0/C12=0/4; globalKlein2/2/1/0/0/0;0readablenulls; no actual fit |
| ACTDEC1238-R1 | Eager forced events and full all-different filtering repair ciphertext-only search | >=3/4or>=2/4pilottrigger at0 | One frozen300s paired rerun, widths512/2048/8192;200exhaustiveHallchecks | UNCLEAR | {ip}/4legal98%,{strict}/4strict;{nullread}/2readablenulls; no gate |
| ACTDEC1238-CARD | One matching card can produce the literal54/58entry without equal full state products | 200legalplants, admission and necessary roots | Frozen100EN+100FIconditionalplants;400faults;Eye+8parentsroots only | {'UNCLEAR'if ad['status']=='PASS'else'NOTHING'} | 200/200entry/replay,200/200unequalproducts;{ad['joint']}/200joint,admission{ad['status']};R{tr['R_survive']}/9,own{tr['own_survive']}/9;0keyfits |

Report: [ACTDEC_20261109](../ACTDEC_20261109.md). No new cipher SIGNAL, Tier2promotion or owner-gate credit. Allboundedsearch failures UNKNOWN for exclusion.

NEXT: {nexttask}
'''
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1238_IDEAS_ROWS.md').write_text(prose_spacing(pending))
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='.gitignore'];dump('BULK_MANIFEST1238',dict(utc=utc(),root='generated/ad1238',files=len(manifest),bytes=sum(p['bytes']for p in manifest),entries=manifest))
 dump('SUMMARY1238',dict(utc=utc(),ladder=rows,improvement_at98=ip,improvement_strict=strict,pilots=0,gates=0,Eye_fits=0,menus=0,readable_Eye=0,tail_admission=ad['status'],tail_joint=ad['joint'],tail_R_survive=tr['R_survive'],tail_own_survive=tr['own_survive'],next=nexttask,elapsed=clock('closeout_complete')))
 subprocess.run(['git','diff','--check'],check=True);checkpoint('final report pending Tier1rows artifact manifest and verification')
 print('FINAL',read(R/'SUMMARY1238.json'),flush=True)

def admitted(ad):return ad['status']=='PASS'
if __name__=='__main__':main()
