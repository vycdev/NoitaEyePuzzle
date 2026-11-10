"""Compact ACTJOB closeout, child accounting, frozen-file audit and bulk manifest."""
from aj1241_common import *
import ast

def main():
 elapsed=clock('closeout_start');disk('closeout_start');p=read(R/'PILOT1241.json');tails=[read(f)for f in sorted(R.glob('TAIL_ROUND_*_1241.json'),key=lambda f:int(f.stem.split('_')[2]))];children=[json.loads(s)for s in(R/'CHILDREN1241.jsonl').read_text().splitlines()];active={};peak=0;count=0
 for c in children:
  if c['action']=='launch':active[c['pid']]=c;peak=max(peak,len(active));count+=1
  else:assert c['pid']in active;active.pop(c['pid'])
 assert not active and peak<=2
 variant_rows=[r for t in tails for r in t['rows']if r.get('engine')=='amortized_matching'];variant_success=sum(r['owner_success']for r in variant_rows);variant_strict=sum(r['strict_Klein']for r in variant_rows)
 checked=[]
 for f in (ROOT/'scripts').glob('aj1241*.py'):ast.parse(f.read_text());checked.append(str(f.relative_to(ROOT)))
 frozen=read(R/'PILOT_FREEZE1241.json');guards=[]
 for x in frozen['code']+[frozen[k]for k in('engine','controls','language','source')]:
  actual=pin(ROOT/x['path']);assert actual==x,('FROZEN_CODE_CHANGED',x['path']);guards.append(actual)
 for f in R.glob('TAIL_FREEZE_*_1241.json'):
  tf=read(f)
  for x in tf['code']+[tf['solver'],tf['controls']]:
   actual=pin(ROOT/x['path']);assert actual==x,('FROZEN_TAIL_COMPONENT_CHANGED',x['path']);guards.append(actual)
 for t in read(R/'LANGUAGE1241.json')['tables']:assert pin(ROOT/t['table']['path'])==t['table']
 rows=p['rows'];summary=[]
 for rung in ('R','OT12'):
  for b in (300,1200,3600):
   ss=[r for r in rows if r['rung']==rung and r['budget']==b];pp=[r for r in ss if r['kind']=='plant'];nn=[r for r in ss if r['kind']=='null'];summary.append(dict(rung=rung,budget=b,plant_correct=[r['correct']for r in pp],plant_depth=[r['max_depth']for r in pp],plant_status=[r['status']for r in pp],plant_peak_MiB=[round(r['peak_RSS_bytes']/2**20,2)for r in pp],owner=sum(r['owner_success']for r in pp),strict=sum(r['strict_Klein']for r in pp),nulls=len(nn),readable_nulls=sum(r['readable']for r in nn)))
 dump('SUMMARY1241',dict(utc=utc(),pilot=summary,chosen=p['chosen'],tail=[t['rows']for t in tails],tail_variant_cases=len(variant_rows),tail_variant_owner_success=variant_success,tail_variant_strict_Klein=variant_strict,tail_variant_readability=[r['readable']for r in variant_rows],Eye_calls=0,owner_gate_calls=0,readable_Eye=False,elapsed_seconds=elapsed,children=count,reaped=count,peak_workers=peak,active_children=0))
 source=read(R/'SOURCES1241.json');qa=read(R/'SOURCE_QA1241.json');profile=read(R/'BUDGET_PROFILE1241.json');post=read(R/'SOURCE_POSTCHECK1241.json');sl='\n'.join(f"- {b['role']} / {b['language']}: [{b['title']}]({b['url']}) (`{b['book']}`)."for b in source['books']);table=[]
 for r in rows:
  first=r['first_wrong']if r['status']=='SAT'else r.get('partial_first_wrong');partial=f"{r.get('partial_latent_correct',0)}/{r.get('partial_assigned',0)}"
  table.append(f"|{r['rung']}|{r['budget']}|{r['case']}|{r['correct']}|{partial}|{first}|{r['max_depth']}|{r['status']}|{r['peak_RSS_bytes']/2**20:.2f}|{int(r['owner_success'])}/{int(r['strict_Klein'])}|")
 tt=[]
 for i,t in enumerate(tails,1):
  for r in t['rows']:tt.append(f"|{i}|{r.get('engine')}|{r['rung']}|{r['budget']}|{r['case']}|{r['correct']}|{r.get('partial_latent_correct',0)}/{r.get('partial_assigned',0)}|{r.get('partial_first_wrong')}|{r['max_depth']}|{r['status']}|{r['peak_RSS_bytes']/2**20:.2f}|{int(r['owner_success'])}/{int(r['strict_Klein'])}|")
 unrun='\n'.join(f"- {r['case']} {r['rung']} {r['budget']} s: {r['status']}"for r in p['unrun'])or'None.'
 text=f'''# ACTJOB — step 1241, lane 3

The tail variant recovers **{variant_success}/{len(variant_rows)} fresh synthetic texts under the owner's rule**, with **{variant_strict}/{len(variant_rows)} strict global-Klein successes**. No readable Eye text appeared. No actual Eye ciphertext packet was opened, hashed or fitted by this executor; published S3 and opening-geometry metadata are fixed model priors. The original frozen scaling pilot chose `{p['chosen']['route']}` and its job remains unsubmitted. The later variant is a new candidate, not a retroactive change to that pilot or a completed owner gate. Failed or capped searches remain UNKNOWN for model exclusion.

## Timing and scope

Conservative UTC start **{START.isoformat()}**; hard four-hour measured-awake deadline **{END.isoformat()}**. The owner declares this Mac never sleeps, so all elapsed UTC is charged. Closeout snapshot: {elapsed/60:.2f} minutes. CLOCK1241 records stage and running-child checks; DISK1241 records launch and <=10-minute running-child disk checks. The launch floor is 6 GiB free and own ignored bulk cap is 2 GiB. All explicit task, compiler temporary, cache and bulk writes use owned repository paths. Maximum logged numerical workers: {peak}; all {count} logged solver children reaped. Compilation/self-test helpers also completed. No helper remains.

The initial `python` command was absent from the shell PATH, so all Python calls use `/Users/vycdev/eyeloop/venv/bin/python`. This required no installation. A first source fetch reused a failed candidate cache stem; it was fixed before any plant. Source-only qualification removed books with no natural paragraph opening-tree join, then removed sibling volumes crossing pilot/gate halves. Every earlier published source reservation remains consumed in INITIAL_RESERVATIONS1241 and SUPERSEDED_RESERVATIONS1241. Source freezes were replaced before any plant and the final PILOT_FREEZE1241 was pushed first. Initial filename-only `ls` of the explicitly named 1233 inputs/answers directories returned many filenames; no historical Eye or unrelated answer contents were opened. Subsequent known-packet reads were exact allowlisted paths.

A control checkpoint raced with live clock appends and two rebase attempts failed. The next idle budget boundary committed/rebased/pushed the work. JOURNAL_PRESERVATION1241 preserves any exact clock entries retained only in the own failed autostash; the live journal was not rewritten, and the stash was not discarded. A single exact own-controller PID query was unavailable on this host; it returned no PID and no signal/pause was attempted. Tail controls briefly refreshed language-metadata timestamps while recomputing identical table bytes; the exact frozen metadata was restored and all table hashes matched. PROCEDURE1241 and LANGUAGE_METADATA_RESTORE1241 retain these corrections; no scientific input, budget or grade was changed.

## Pins, sources and engine controls

ACTDEC solver scripts are reconstructed from **b002da3ae**, S3 from **02816852c**, root/parent metadata from **55d68d544**. A27 v3 rule remains **cc6867808a675554dfbcc516044727363b94fe4041ea63567a3fab7da863dd69**, with the original language table hash independently checked. The exact token union reads every committed RESERVATIONS filename through 1240 at the pushed origin snapshot, including running-lane pins; no substring ID filtering or scratch search is used.

{sl}

All four Finnish sources are public Wikisource narratives; distinct chapters remain one book. Two English and two Finnish books supply pilot language tables; the separate four gate sources supply no training or pilot plants. Every planted 12-character tree branch comes verbatim from a real paragraph start in its own book, using blank-line/HTML-block boundaries rather than hard-wrapped lines. Each packet uses one book; the initial pilot uses the first development book per language and the tail uses the second. The 12-character strings overwrite independent raw source windows before the remaining 1238 engineered copy, palindrome and neutral-word edits. Their unknown continuations therefore do not necessarily continue the selected paragraph. SOURCE_QA1241 independently verifies the declared paragraph boundaries and crib bytes after all outputs are sealed, and measures following-character agreement without changing any grade. These are conditional source priors, not unedited natural prose or an assertion about the Eye language.

Source audit: **{qa['verified_body_prefixes']}/{qa['verified_body_prefixes']} body prefixes verified**; the following twelve-character spans agree with the same natural paragraph in **{qa['following_equal']}/{qa['following_compared']}** cells. This documents the engineered splice; it does not establish a cause of any recovery failure. Final exact-token reservation audit through 1240: disjoint={post['disjoint']}, collisions={post['collisions']}.

The exact baseline and instrumented engine both pass **28/28 known-key packets (28,756 characters) and 4/4 faults**, across the 14 late designs. The r1 all-different filter also passes 200 six-card exhaustive checks. The frozen search uses pinned r1 propagation, 15/30/55-percent restarts and widths **512/2048/8192 at 300 s**, **2048/8192/32768 at 1200 s**, **8192/32768/131072 at 3600 s**. Clock polling occurs every state. Instrumentation records the deepest consistent partial assignment and macOS `getrusage` peak RSS. No new cipher/source constraint is supplied to the search. All frozen code and metadata guards still match at closeout.

The synthetic packet has nine reset rows of lengths 98,102,117,101,136,123,118,119,113, totaling 1,027 characters. The plaintext alphabet is `abcdefghijklmnopqrstuvwxyz ` (27 symbols). Every row starts with the same unknown 83-card naming; each latent letter emits the card at its declared site, then applies its fixed involution. The pinned S3 letter classes and full prefix-product bridge at body5/54 and body7/58 are enforced. Surface text uses the pinned ENDING1 map after position49, with no deck reset there; independent replay first inverts that map and then uses full permutation products. This is exactly the synthetic 1238 law, not a new Eye parser or framing choice.

## Scaling pilot

Outputs are sealed and pushed before the evaluator reads answers for each completed budget group. Solver input contains only ciphertext, model, development language table and the optional 12-letter whole-opening tree; keys/remaining plaintext stay in the evaluator directory. This is audited serialization and procedural sealing, not OS isolation.

`Correct` counts characters in a complete valid returned plaintext; an incomplete search has zero complete recovered characters. `Partial` is a separate latent-assignment diagnostic and never counts as a physical decode. First wrong is a zero-based body/position in the complete surface text, or in assigned latent letters for an incomplete run. Both fields are separately retained in JSON. Depth is total chronological frontier advances over 1,027 cells. A legal returned key plus independent full re-encryption certifies any differences for the owner's >=98% rule; the stricter single global x/y/z permutation is counted beside it.

|Rung|Cap s|Case|Correct /1027|Partial correct/assigned|First wrong|Depth|Status|Peak MiB|Owner/strict|
|---|---:|---|---:|---|---|---:|---|---:|---:|
{chr(10).join(table)}

The 110-minute stage ceiling prevents launching any call whose full cap plus checkpoint margin will not fit. The requested all-capped menu requires 30,600 worker-seconds before overhead; with two workers it cannot fit that stage. The predeclared call order and any resulting omissions are explicit, not relabelled as decoder failures:

{unrun}

Frozen eligibility: R needs at least one of two owner-qualified plants at <=3600 s and increased depth on the other (or both solved). Otherwise OT12 needs two of two at a larger budget where 300 s did not solve both. A matched null at the selected budget must be completed and unreadable. Route result: **{p['chosen']}**. No new cipher SIGNAL or Tier 2 promotion follows from capped search.

## Job disposition and tail

REQUEST_DRAFT_1241 is unsubmitted if no pilot route qualifies. That conditional draft plans a one-worker job capped at 44 hours: Phase A four independent held-back plants plus two matched nulls at the frozen chosen budget (possibly doubled only if the total bound fits); Phase B only after >=3/4 owner successes and no readable null, with one R Eye call plus four parents or the frozen OT12 BANK1236_SP paired menu and first-four-entry parents. Every SAT requires independent 1,027-cell replay and unchanged A27 v3. No request file, job acceptance, gate or Eye call is claimed when pilot eligibility fails. Job construction/dry-run/resume tests are conditional on pilot eligibility; missing eligibility is the task's explicit submission prohibition.

Tail rounds use fresh seeds and the second development book per language, under their own pushed freezes, at the largest budget fitting the tail cutoff. The first pair uses the unchanged pilot engine to measure its largest affordable budget. Any later round uses one tail-only search change: full Regin filtering every 64 expanded states; singleton/Hall, frontier, copied-word and bridge propagation remain active, and complete leaves still require exact matching plus independent physical replay. The separate variant again passes 28 packets and four faults before its first fresh plant. These are fresh-source diagnostics, not a paired continuation of the original pilot. They never change a frozen job or provide owner-gate credit.

|Round|Engine|Rung|Cap s|Case|Correct /1027|Partial correct/assigned|First partial wrong|Depth|Status|Peak MiB|Owner/strict|
|---:|---|---|---:|---|---:|---|---|---:|---|---:|---:|
{chr(10).join(tt)}

The successful variant outputs have {', '.join(str(r['correct'])+'/1027'for r in variant_rows if r['owner_success'])} correct characters. Their remaining differences are certified by returned legal keys and exact independent full re-encryption; strict Klein classification is separate. Successful engineered surfaces rejected by unchanged A27 v3: {sum(r['owner_success']and not r['readable']for r in variant_rows)}. Human-recognizable prose fragments are synthetic, and no Eye text was read. This does not demonstrate a 300-second call: the nominal budget controls starting width/restart settings, and the successful calls used the frozen 2460-second settings even though they ended earlier.

Across completed calls, peak RSS is {profile['max_peak_RSS_bytes']/2**20:.2f} MiB per worker, below 6 GB. Maximum reported cap overrun is {profile['max_reported_overshoot_seconds']:.3f} seconds; all such outputs fail and earn zero recovery/gate credit. Search and return/cleanup time are not separately measured. BUDGET_PROFILE1241 preserves exact elapsed/counter rows.

The optional transport audit records four SAT claims and their declared output hashes/A27 rejection flags from the allowed finished-job CHECKPOINT/RESULT metadata. Those hashes were not independently recomputed from the raw packets. Independent raw returned-packet replay is blocked: all four raw paths are outside the expressly allowed long-job `results/` tree, under `generated/cr1235/transport_jobrun/outputs`. No outside-allowlist packet was read or hashed; worker replay claims remain claims, not new independent checks.

## Preservation and reproduction

Owned paths are scripts/aj1241*, results/actjob_1241_20261110, generated/aj1241, this note and notes/pending/step1241_IDEAS_ROWS.md. No shared ledger, AGENTS, README, map, other pending file or shared script was edited, and no map build ran. No private fixture, Eye answer, ot1240 scientific path, mk1239, TC/K0, game, save, login, contact, external research post, global install, settings, power/event logs or unrelated-process intervention occurred. Git checkpoint/push is the requested repository delivery.

Reproduction in a clean task directory: `aj1241_setup.py`, `aj1241_build.py`, `aj1241_runtime.py controls`, `aj1241_pilot.py freeze`, `aj1241_pilot.py main`, `aj1241_disposition.py`, conditional job stage, `aj1241_tailfast_build.py`, `aj1241_tailfast_runtime.py controls`, `aj1241_tail.py`, `aj1241_transport_audit.py`, `aj1241_source_qa.py`, `aj1241_close_checks.py`, `aj1241_finalize.py`. Public source raw/body SHA256 and sizes, exact seeds, engine/table hashes and solver inputs/outputs are pinned. BULK_MANIFEST1241 names every ignored file with hash and size. Scientific outcomes and timings are machine dependent; frozen historical receipts are preserved. Python parsing, frozen-file guards, child accounting, whitespace and staged artifact budget are checked at closeout.
'''
 (ROOT/'notes/ACTJOB_20261110.md').write_text(text)
 nxt='Run a paired fresh-plant comparison of the twelve-character splice and natural paragraph continuations with the frozen ACTDEC decoder.'
 if tails and sum(r['owner_success']for t in tails for r in t['rows'])>=2:nxt='Freeze and gate the amortized-matching OT12 decoder on four fresh held-back plants and matched nulls at its successful budget.'
 pending=f'''# Step 1241 pending Tier 1 rows

The decoder passed its checks with known keys, but searches lasting up to twenty minutes recovered no complete pilot text. An adjusted search recovered {variant_success} of {len(variant_rows)} fresh planted texts under the owner's rule; no Eye input was decoded and the long job remained unsubmitted.

| ID | Hypothesis | Expected observation | Test | Result | Numerical line |
|---|---|---|---|---|---|
| ACTJOB1241-SCALE | A wider beam and longer budget powers ciphertext-only or whole-opening ACTDEC recovery | R >=1/2 with depth growth or OT12 2/2 after300s failure, exact legal replay | Frozen fresh paired pilot and protected shuffle; strict Klein count separate | UNCLEAR | {json.dumps(summary,separators=(',',':'))} |
| ACTJOB1241-TAIL | More budget and less frequent matching transfer to fresh source/key draws | Complete legal plant decodes at largest fitting budget | Pushed fresh-round freezes; no job alteration or gate credit | UNCLEAR | {len(tails)} rounds, {sum(len(t['rows'])for t in tails)} calls; amortized matching {variant_success}/{len(variant_rows)} owner, {variant_strict}/{len(variant_rows)} strict; successful counts {','.join(str(r['correct'])for r in variant_rows if r['owner_success'])}/1027; no owner gate or Eye run |
| ACTJOB1241-TRANSPORT | Returned contrast SAT packets independently replay | Four legal full ciphertext replays from returned keys | Allowed finished-job results metadata audit | UNCLEAR | 4 SAT/A27-rejected claims; raw packets outside allowed results tree, so0 independent returned-output replays |

Report: [ACTJOB](../ACTJOB_20261110.md). Capped/pruned searches remain UNKNOWN for model exclusion.

NEXT: {nxt}
'''
 (ROOT/'notes/pending/step1241_IDEAS_ROWS.md').write_text(pending)
 manifest=[pin(f)for f in sorted(G.rglob('*'))if f.is_file()and f.name!='.gitignore'];dump('BULK_MANIFEST1241',dict(utc=utc(),files=len(manifest),bytes=sum(x['bytes']for x in manifest),entries=manifest))
 dump('FINAL_CHECKS1241',dict(utc=utc(),python_parsed=checked,frozen_guards=guards,children_launched=count,children_reaped=count,peak_workers=peak,free_disk=disk('closeout_complete'),elapsed=clock('closeout_complete')))
 subprocess.run(['git','diff','--check'],check=True);checkpoint('final scaling report pending Tier1rows manifests and checks')
if __name__=='__main__':main()
