"""Compact HEAVYMOVE report and side-lane ledger rows, from audited receipts."""
from hw1321_run import *
def get(name):
 p=R/(name+'.json');return read(p)if p.exists()else dict(status='NOT_RUN',rows=[],passes=0)
def compact(rows):
 return '\n'.join('|'+ '|'.join(map(str,[r['tag'],f"{r['correct']}/1027",f"{r['names']}/29",f"{r['exact_move_rows']}/27",'yes'if r['pass_rule']else'no']))+'|'for r in rows)
def run():
 clock('report_before');s1=get('STAGE1');pilot=get('PILOT');p75=get('KNOWN75');ctrl=get('CONTROLS');s3=get('STAGE3');audit=get('AUDIT');assert audit['status']=='PASS'
 def passes(rows):return sum(r['pass_rule']for r in rows)
 narrow=[r for r in s1['rows']if r['tag'].startswith('s1_l_')];wrong=[r for r in s1['rows']if r['tag'].startswith('s1_w4')]
 passed=p75['passes']>=3
 answer='The widened W4 solver passes the75% known-letter development rung.'if passed else 'The widened W4 solver does not establish the75% known-letter rung.'
 whole=f"{pilot['passes']}/{len(pilot['rows'])}";known=f"{p75['passes']}/{len(p75['rows'])}"
 text=answer+' '+f"Whole-text pilot: {whole} certified;75%: {known} certified. "
 if not p75['rows']:text+='The declared pilot stop rule prevented the75% calls. '
 text+='Synthetic practice only; no Eye ciphertext was read, hashed or fitted, and there is no83-card or owner-gate credit.\n\n'
 text+='Stage1 uses the unchanged1283 annealer: narrow plants '+f"{passes(narrow)}/{len(narrow)}"+' pass; W4 plants under the narrow solver '+f"{passes(wrong)}/{len(wrong)}"+' pass. Counts include766 supplied prefix characters. Uncertified projections are not recovered text.\n\n'
 text+='|Stage1 case|Correct|Names|Exact moves|Certified≥98%|\n|---|---:|---:|---:|---|\n'+compact(s1['rows'])+'\n\n'
 text+='|W4 whole-text pilot|Correct|Names|Exact moves|Certified≥98%|\n|---|---:|---:|---:|---|\n'+compact(pilot['rows'])+'\n\n'
 if p75['rows']:text+='|W4,75% known|Correct|Names|Exact moves|Certified≥98%|\n|---|---:|---:|---:|---|\n'+compact(p75['rows'])+'\n\n'
 ranks=[r for row in pilot['rows']for r in row.get('true_move_ranks',[])if r['letter']]
 if ranks:
  text+=f"Rounding scores all221,474 W4 moves exactly; no top-K cutoff. Across the pilot’s{len(ranks)} nonfixed letter rows, the true move is a marginal-score maximum in{sum(r['true_maximum']for r in ranks)}; its strict one-based rank ranges{min(r['rank']for r in ranks)}–{max(r['rank']for r in ranks)}. "
  text+='Warm-to-final exact move rows: '+', '.join(f"{r['language']} {r['warm_exact_moves']}→{r['exact_move_rows']}"for r in pilot['rows'])+'. '
  text+='Warm-to-final names: '+', '.join(f"{r['warm_names']}→{r['names']}"for r in pilot['rows'])+'. Per-letter ranks and physical misses are in PILOT.json.\n\n'
 if ctrl['rows']:
  c=[r for r in ctrl['rows']if'shuffle'not in r['tag']];null=[r for r in ctrl['rows']if'shuffle'in r['tag']]
  baseline={r['language']:r['correct']for r in narrow}
  text+='Widened narrow-law controls: '+f"{passes(c)}/{len(c)}"+' certified; no character loss: '+str(all(r['correct']>=baseline[r['language']]for r in c))+'. '
  text+='Shuffled-text null: '+str(sum(r['certificate']for r in null))+'/'+str(len(null))+' certificates; no supplied letters in this null, as frozen.\n\n'
 else:text+='Widened no-loss controls and shuffled-text null: not run under the pilot stop rule; no null success or no-loss claim.\n\n'
 text+='Stage3: '+s3['status']
 if s3['rows']:text+=';50% '+str(passes([r for r in s3['rows']if r['known']==511]))+'/'+str(sum(r['known']==511 for r in s3['rows']))+'; fresh75% '+str(passes([r for r in s3['rows']if r['known']==766]))+'/'+str(sum(r['known']==766 for r in s3['rows']))
 text+='. '
 plants=get('PLANTS');rr=[r for r in plants['plants']if r['tag'].startswith('w4_')]
 text+=f"The four W4 pilot keys have{min(r['outside_L1249']for r in rr)}–{max(r['outside_L1249']for r in rr)} moves outside L1249. All generated keys reject{plants['rejection_rate']:.6%} of proposed rows under the unchanged no-double rule. Sources are alias-checked unused works;1298/1313/1315/1319 works excluded.\n\n"
 text+='Correctness: toy7 matches all407 legal moves among7! permutations, with cycle counts1 identity/21 swaps/70 triples/210 four-cycles/105 double swaps;24 independent vector-score and legality oracles agree. Both languages pass original and W4 known-key round trips and W4 one-hot rounding; saved1309 EN75% pass and exact rounding replay. An initial card0 padding bug was fixed before plants; all correctness checks then passed. The smoother has no hard narrow-law restriction and is unchanged. Only exact W4 rounding and random-row proposals change; conjugations already preserve support. Readers are the supplied standard p29 A27 bank floor(29j/27), following1283;3j applies at83 cards.\n\n'
 text+='Each certificate checks a legal key, all supplied letters and exact independent replay of all nine messages. An alternative certified plaintext/key on the original ciphertext proves every residual difference equivalent. Readable synthetic practice appeared in '+str(sum(r['pass_rule']for r in audit['rows']))+' counted certified≥98% outputs; invalid projections are not passages.\n\n'
 text+='|Date|Step|Solver|Family version|Known letters needed|Budget|\n|---|---|---|---|---|---|\n'
 tracked='766/1027, fresh development '+known if passed else ('1027/1027 whole-text only;766 not established'if pilot['passes']>=3 else 'No qualifying rung established;766 not established')
 text+=f'|2026-11-11|1321|1283 prefix smoother + exact W4 rounding + key annealing|W4,support≤4,names unknown,29 cards,A27|{tracked}|1200s inclusive/call;2 workers|\n\n'
 elapsed=clock('report_checkpoint');text+=f'Start2026-11-11 14:19:21 UTC; report{elapsed:.1f}s charged awake of12600s. Numerical children are timed and reaped; disk checks precede launches (minimum{audit["min_launch_free_bytes"]/1024**3:.2f}GiB). All writes are task-owned and repository-local. Receipts and bulk hashes: results/heavymove_1321_20261111/. Bounded failure is unknown for family exclusion.\n\n'
 nxt='Test a legal-W4-mixture smoother on fresh whole-text practice plants, using the worst true-move ranks to diagnose the current relaxation.'if not passed else 'Test fresh W4 plants at50% known with the same frozen solver and matched controls.'
 text+='NEXT: '+nxt+'\n';(ROOT/'notes/HEAVYMOVE_20261111.md').write_text(text)
 summary=f"HEAVYMOVE tested the29-card names-unknown solver on W4 moves touching at most four cards, with exact enumeration and physical certificates. Narrow controls passed{passes(narrow)}/{len(narrow)}, narrow-on-W4 passed{passes(wrong)}/{len(wrong)}, whole-text W4 passed{whole}, and75% W4 passed{known}; no Eye input was fitted."
 pending=summary+'\n\n|Date|Step/tag|Hypothesis and expected result|Test|Result and numerical line|\n|---|---|---|---|---|\n'
 pending+=f'|2026-11-11|1321 HEAVYMOVE|Widening legal moves preserves75% recovery; narrow controls pass and narrow-on-W4 fails.|4 W4 plants,2EN2FI;1200s/call;exact221474-move rounding;whole-text then75% pilot rule.|'+('SIGNAL for synthetic tracked rung only'if passed else'NOTHING for a new75% rung;UNKNOWN for family exclusion')+f';whole{whole},75%{known};narrow{passes(narrow)}/{len(narrow)},wrong-law{passes(wrong)}/{len(wrong)}.|\n\n'
 pending+='Tracked row:2026-11-11;step1321;1283 smoother/exact W4 rounding/annealer;W4,names unknown,29cards,A27;known letters:'+tracked+';1200s inclusive,2workers.\n\nNEXT: '+nxt+'\n';(ROOT/'notes/pending/step1321_IDEAS_ROWS.md').write_text(pending)
 dump('CLOSE',dict(utc=utc(),charged_awake_seconds=elapsed,limit_seconds=LIMIT,narrow_passes=passes(narrow),narrow_calls=len(narrow),wrong_law_passes=passes(wrong),wrong_law_calls=len(wrong),whole_passes=pilot['passes'],whole_calls=len(pilot['rows']),known75_passes=p75['passes'],known75_calls=len(p75['rows']),readable_counted_certificates=sum(r['pass_rule']for r in audit['rows']),topK=False,next=nxt))
 print(text,flush=True)
if __name__=='__main__':run()
