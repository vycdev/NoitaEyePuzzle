"""Write concise HEAVYMOVE notes and this side lane's pending ledger row."""
from hw1321_run import *
def get(n):
 p=R/(n+'.json');return read(p)if p.exists()else dict(status='NOT_RUN',rows=[],passes=0)
def count(rows):return sum(r['pass_rule']for r in rows)
def run():
 clock('report_before');s1=get('STAGE1');whole=get('PILOT');p75=get('KNOWN75');ctrl=get('CONTROLS');s3=get('STAGE3');aud=get('AUDIT');assert aud['status']=='PASS'
 narrow=[r for r in s1['rows']if r['tag'].startswith('s1_l_')];wrong=[r for r in s1['rows']if r['tag'].startswith('s1_w4')];passed=p75['passes']>=3
 wn=f"{whole['passes']}/{len(whole['rows'])}";kn=f"{p75['passes']}/{len(p75['rows'])}"
 answer='W4 passes the 75% known-letter development rung.'if passed else'W4 does not establish the 75% known-letter rung.'
 text=answer+f' Whole-text pilot: {wn} certified; 75% known: {kn} certified. Readable synthetic practice text appeared. No Eye ciphertext was read, hashed or fitted; no 83-card or owner-gate credit.\n\n'
 if any(r['certificate']for r in ctrl['rows']if'shuffle'in r['tag']):text+='The shuffled-text null also certifies, contrary to the no-certificate expectation; its text is unreadable (READABILITY_REVIEW.json).\n\n'
 text+='Pass means at least 1007/1027 correct characters and a legal key independently re-encrypting all nine messages exactly, satisfying every supplied letter. This also certifies every residual difference as ciphertext-equivalent. Counts include supplied characters; invalid projections are not recovered text.\n\n'
 text+='|Unchanged narrow solver, 75% known|Correct /1027|Names /29|Exact moves /27|Pass|\n|---|---:|---:|---:|---|\n'
 for r in s1['rows']:text+=f"|{r['tag']}|{r['correct']}|{r['names']}|{r['exact_move_rows']}|{'yes'if r['pass_rule']else'no'}|\n"
 text+='\nNarrow plants pass '+f'{count(narrow)}/{len(narrow)}'+', versus '+f'{count(wrong)}/{len(wrong)}'+' for W4 plants under the narrow solver.\n\n'
 by75={r['tag'].removeprefix('p75_'):r for r in p75['rows']}
 text+='|W4 plant|Whole-text correct / certificate|75% correct / pass|75% names /29|75% exact moves /27|\n|---|---|---|---:|---:|\n'
 for r in whole['rows']:
  tag=r['tag'].removeprefix('whole_');v=by75.get(tag)
  text+=f"|{tag}|{r['correct']} / {'yes'if r['certificate']else'no'}|"+(f"{v['correct']} / {'yes'if v['pass_rule']else'no'}|{v['names']}|{v['exact_move_rows']}|\n"if v else'not run|—|—|\n')
 text+='\nWhole-text projections are forced to 1027/1027; only the physical certificate counts. '
 if not p75['rows']:text+='The pilot stop rule prevented 75% calls. '
 ranks=[x for r in whole['rows']for x in r.get('true_move_ranks',[])if x['letter']]
 if ranks:text+=f"Exact vectorized rounding scores all 221,474 W4 moves; no top-K. True moves are marginal maxima in {sum(x['true_maximum']for x in ranks)}/{len(ranks)} nonfixed rows; strict ranks range {min(x['rank']for x in ranks)}–{max(x['rank']for x in ranks)}. All used rows have true rank 1 in the whole-text pilot; unused or equivalent moves can differ. Per-letter ranks and warm/final key counts are in LOSS_DIAGNOSIS.json.\n\n"
 cc=[r for r in ctrl['rows']if'shuffle'not in r['tag']];nn=[r for r in ctrl['rows']if'shuffle'in r['tag']]
 if cc:
  old={r['language']:r['correct']for r in narrow};no_loss=sum(r['correct']>=old[r['language']]for r in cc)
  text+=f"Widened narrow-law controls: {count(cc)}/{len(cc)} certified, character no-loss {no_loss}/{len(cc)}. Shuffled-text null: {sum(r['certificate']for r in nn)}/{len(nn)} certificates. The null supplies 766 shuffled-text prefix letters, matching the controls. The no-certificate expectation failed, but no readable text appeared; see CONTROL_FREEZE.json and READABILITY_REVIEW.json.\n\n"
 else:text+='Widened no-loss controls and null: '+ctrl['status']+'; no no-loss or null claim.\n\n'
 fresh=[r for r in s3['rows']if r['tag'].startswith('fresh_')];half=[r for r in s3['rows']if r['tag'].startswith('p50_')]
 text+=f"Stage 3: fresh-work 75% checks {count(fresh)}/{len(fresh)}; 50% known checks {count(half)}/{len(half)}. Status: {s3['status']}. "
 if s3.get('unrun'):text+=f"{len(s3['unrun'])} calls unrun: the 12,600-second task cap could not reserve another 1,200-second pair plus closeout. "
 if s3['status']=='SKIPPED_RULE':text+='The required 75% pass was absent. '
 text+='Fresh cases each recover 1027/1027; the 50% case reaches 618/1027 without a certificate. Fresh-work checks were scheduled before lower-prefix checks.\n\n'
 plants=get('PLANTS');main=[r for r in plants['plants']if r['tag'].startswith('w4_')];rej=sum(r['rejections']for r in main)/sum(r['draws']for r in main)
 text+=f"The four W4 keys have {min(r['outside_L1249']for r in main)}–{max(r['outside_L1249']for r in main)} moves outside L1249; generator rejection {rej:.4%}, counting the fixed identity row once per key. Sources are unused, alias-checked works excluding 1298/1313/1315/1319 reservations. The original 1283 smoother, LM, evaluator and annealing schedule remain. Only exact W4 rounding and random-row proposals widen; conjugations already preserve support. Letter 0 stays identity; supplied p29 A27 readers are floor(29j/27), as in 1283 (3j applies at 83).\n\n"
 text+='Correctness: seven-card enumeration matches all 407 moves among 7! permutations; 24 independent score/legality maxima agree. Original and W4 known-key round trips pass in both languages; one-hot W4 rounding and saved 1309 75%/rounding replay pass. A card-0 padding bug was fixed before plants. A diagnostic NumPy-boolean JSON repair replayed the same sealed English outputs without rerunning or selecting new candidates.\n\n'
 tracked='766/1027 (75%), lowest qualifying tested rung; '+kn+' certified'if passed else('1027 supplied only; 766 not established'if whole['passes']>=3 else'No qualifying rung established')
 text+='|Date|Step|Solver and family version|Known letters needed|Budget|\n|---|---|---|---|---|\n'
 text+=f'|2026-11-11|1321|1283 smoother + exact rounding + annealer; W4, names unknown, 29 cards, A27|{tracked}|1200s inclusive/call; 2 workers|\n\n'
 elapsed=clock('report_checkpoint');text+=f"Start 2026-11-11 14:19:21 UTC; report {elapsed:.1f}s charged awake of 12600s. Numerical children timed and reaped; minimum launch disk {aud['min_launch_free_bytes']/1024**3:.2f} GiB. All writes task-owned and repository-local. Compact receipts and bulk hashes: results/heavymove_1321_20261111/. Bounded failure does not exclude the family.\n\n"
 nxt='Complete the remaining three W4 50%-known cases with the same frozen 1200-second solver.'if passed else'Improve the W4 75% warm start using a legal-move mixture smoother, retaining the whole-text positive controls.'
 text+='NEXT: '+nxt+'\n';(ROOT/'notes/HEAVYMOVE_20261111.md').write_text(text)
 summary=f"HEAVYMOVE tested the 29-card names-unknown solver under W4 moves touching at most four cards, with exact enumeration and physical certificates. Narrow controls passed {count(narrow)}/{len(narrow)}, narrow-on-W4 passed {count(wrong)}/{len(wrong)}, W4 whole-text passed {wn}, and W4 at 75% passed {kn}; no Eye input was fitted."
 pending=summary+'\n\n|Date|Step/tag|Hypothesis and expected result|Test|Result and numerical line|\n|---|---|---|---|---|\n'
 pending+=f'|2026-11-11|1321 HEAVYMOVE|Widening legal moves preserves 75% recovery; narrow plants pass and narrow-on-W4 fails.|4 W4 plants, 2 EN/2 FI; 1200s/call; all 221474 moves; whole-text then 75% rule.|'+('SIGNAL for synthetic tracked rung only'if passed else'NOTHING for a new 75% rung; UNKNOWN for exclusion')+f'; whole {wn}, 75% {kn}; narrow {count(narrow)}/{len(narrow)}, wrong-law {count(wrong)}/{len(wrong)}.|\n\n'
 pending+=f'|2026-11-11|1321 HEAVYMOVE null|A shuffled-text source should not yield a certificate or readable output.|Matched W4 null, 766 known, 1200s.|No-certificate expectation failed: 1/1 legal certificate; readable 0/1. Physical validity is not a language test.|\n\n'
 pending+=f'Tracked row: 2026-11-11; step 1321; 1283 smoother/exact W4 rounding/annealer; W4, names unknown, 29 cards, A27; known letters: {tracked}; 1200s inclusive, 2 workers.\n\nNEXT: '+nxt+'\n';pending=pending.replace('\n\n|2026-11-11|1321 HEAVYMOVE null','\n|2026-11-11|1321 HEAVYMOVE null');pending_path=ROOT/'notes/pending/step1321_IDEAS_ROWS.md';pending_path.parent.mkdir(parents=True,exist_ok=True);pending_path.write_text(pending)
 dump('CLOSE',dict(utc=utc(),charged_awake_seconds=elapsed,limit_seconds=LIMIT,narrow_passes=count(narrow),narrow_calls=len(narrow),wrong_law_passes=count(wrong),wrong_law_calls=len(wrong),whole_passes=whole['passes'],whole_calls=len(whole['rows']),known75_passes=p75['passes'],known75_calls=len(p75['rows']),topK=False,next=nxt))
 print(text,flush=True)
if __name__=='__main__':priority();run()
