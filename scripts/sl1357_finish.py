"""Independent score replay, compact report, ledger and task closeout."""
from sl1357_common import *
from sl1357_select import selections

def audit():
    clock('audit_before');f=read(R/'FREEZE.json');seals=read(R/'STAGE1_SEALS.json');rows=[]
    for receipt in f['pins']+[f['binary']]+f['LM']:
        assert pin(ROOT/receipt['path'])==receipt
    def score(p,key):
        pr=projection(p,key);tables=tables_for(p['language'])
        suffix=sum(float(tables[f'lp{min(t+1,4)}'][tuple(row[max(0,t-3):t+1])]) for cr,row in zip(p['crib'],pr['text']) for t,x in enumerate(cr) if x is None)
        return 20*pr['crib_hits']+suffix
    for cfg in f['states']:
        p=read(ROOT/cfg['packet']);out=read(ROOT/cfg['state']);seal=next(s for s in seals['rows'] if s['tag']==cfg['tag'])
        for field in ('output','evidence'):assert pin(ROOT/seal[field]['path'])==seal[field]
        data=read(ROOT/seal['evidence']['path']);sel=read(ROOT/seal['output']['path'])
        assert selections(p,out,data,cfg['v2_seed'])==sel
        base=score(p,out['key']);assert abs(base-data['baseline'])<1e-7
        maxerr=0
        for row in data['rows']:
            assert row['complete'];k=dict(q=out['key']['q'],T=[r[:] for r in out['key']['T']]);k['T'][row['letter']]=row['best_row']
            assert legal(k,p['n'],p['a']);error=abs(score(p,k)-base-row['delta']);maxerr=max(maxerr,error);assert error<1e-7
        for r,s,delta in data['name_pairs']:
            k=dict(q=out['key']['q'][:],T=out['key']['T']);k['q'][r],k['q'][s]=k['q'][s],k['q'][r]
            error=abs(score(p,k)-base-delta);maxerr=max(maxerr,error);assert error<1e-7
        rows.append(dict(tag=cfg['tag'],selection_exact_replay=True,legal_best_rows_replayed=len(data['rows']),all_name_swaps_replayed=len(data['name_pairs']),maximum_score_error=maxerr))
    fresh=read(ROOT/'results/confsel_1356_20261117/FRESH_INPUTS.json')
    for row in fresh['rows']:
        for field in ('input','answer'):
            if field in row:assert pin(ROOT/row[field]['path'])==row[field]
    children=[json.loads(line) for line in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(r['pid'] for r in children if r['event']=='launch')==sorted(r['pid'] for r in children if r['event']=='reap')
    dump('AUDIT',dict(status='PASS',rows=rows,all_native_children_timed_disk_checked_and_reaped=True,children=sum(r['event']=='launch' for r in children),maximum_native_selection_workers=2,frozen_sources_binaries_LM_unchanged=True,fresh_seals_intact=True,fresh_answers_parsed=False,procedural_blinding='Only input+key+LM passed to native selectors; separate evaluator after committed seals; no OS isolation claim.',corrected_precheck_and_grader='Fixed initial inappropriate refill replay of prefix-inconsistent plateau before selecting; grader import-scope error corrected after sealing, before producing first grade. No selector changes or grading-dependent tuning.',awake_seconds=clock('audit_after')))
    print(json.dumps(dict(audit='PASS',states=len(rows),row_best_replays=sum(r['legal_best_rows_replayed'] for r in rows),pair_replays=sum(r['all_name_swaps_replayed'] for r in rows))),flush=True)

def pct(x):return f'{100*x:.2f}%'
def letters(xs):return ','.join('SPACE' if x==26 else ABC[x] for x in xs) or 'none'
NEXT='Test coupled legal move-and-name counterfactuals with suffix language on the eight development states, starting with the strongly supported w move.'

def document():
    clock('documentation_before');s=read(R/'STAGE1.json');assert s['status']=='STOP';metrics=s['metrics']
    report=['# SUFFIXLOC — step 1357, November 17, 2026','',
      '**No: suffix-language localization does not pass the selection test. All three frozen selectors contain every wrong move and name in 0/8 development states, versus v2’s 2/8.** LNS and fresh validation stopped under the explicit rule. No new readable text appeared; only the Stage 0 replay of a saved 1350 certificate produced readable synthetic English. The Eye input was untouched.','',
      'Stage 0 **PASS**: 1298 `a90c4657…4540fba` and refill `11babad3…697a` match byte for byte. A saved 1356 development state reproduces its key, projected text and score under zero-search 1298. The saved 1026/1027 certificate reproduces key/text/LM and all-nine independent physical re-encryption. The 7-card/3-letter known-key round trip checks 13 characters. All four 1356 fresh plants and their null retain their seals; fresh answer bytes were hashed for integrity but never parsed.','',
      'Family: L1249, 29 cards, 27 letters including space, supplied readers floor(29x/27), reset per message; emit, cyclic advance, then identity/3-cycle/two disjoint swaps. All nine supplied prefixes total **449/1027**. Names and moves remain unknown. Freeze commit `e768f201f`; every first and second block was sealed in `77df244cc` before development-answer grading. No fresh answers or other run families entered selection.','',
      'Selectors all choose **16 rows/13 names**. **S-LOC** uses the solver’s projected suffix, locating the first two consecutive 8-character windows with mean surprisal >4.5 nats; scores count emissions in the preceding 12 positions through onset, distance-weighted and normalized by square-root total usage. **S-CF** exhausts legal different single-row replacements and all name-pair swaps, ranking each entry by its best change in `20 × prefix matches + re-decoded suffix LM`. **S-HYB** prioritizes prefix-absent rows q/v/x/z over S-LOC, with the 1350 name closure trimmed by onset score. Lower IDs break ties. Invalid-reader language continuations are proposals only.','',
      '|Selector / control|Wrong-row recall|Wrong-name recall|Combined recall|Complete first blocks|Two-block ceiling|',
      '|---|---:|---:|---:|---:|---:|']
    for name in ('S-LOC','S-CF','S-HYB','v2','1356','random'):
        v=metrics[name];complete=f'{v["complete_blocks"]}/8' if name!='random' else '8/8192 draws'
        report.append(f'|{name}|{pct(v["row_recall"])}|{pct(v["name_recall"])}|{pct(v["combined_recall"])}|{complete}|{str(v["two_block_coverage_ceiling"])+"/8" if name.startswith("S-") else "—"}|')
    report.extend(['',
      'v2 retains its historical **12-row, 27–29-name** allowance; it is not size-matched. The 1356 control and 1,024 random blocks per state use 16/13. The GO rule required ≥3 complete blocks, including an en0/prior-fresh EN case, plus combined recall above v2. Every selector fails. Two-block counts assume perfect repairs inside each block under the frozen nonadaptive next-rank schedule: the union includes all 26 nonfixed rows and 26/29 names. These permissive coverage ceilings do not demonstrate refill success or bound adaptive re-ranking.','',
      'Fractions below give selected wrong rows / selected wrong names; denominators are the state’s total errors. Misses are for the strongest selector, S-CF; all other misses and support values are in STAGE1.json.','',
      '|State: wrong rows/names|S-LOC selected|S-CF selected|S-HYB selected|S-CF hidden moves; name origins|',
      '|---|---|---|---|---|'])
    for row in s['rows']:
        label=row['tag'].replace('_r716','');wb=len(row['wrong_rows']);wn=len(row['wrong_names']);cols=[]
        for name in ('S-LOC','S-CF','S-HYB'):
            arm=row['arms'][name];cols.append(f'{arm["selected_wrong_rows"]}/{wb}; {arm["selected_wrong_names"]}/{wn}')
        arm=row['arms']['S-CF'];report.append(f'|{label}: {wb}/{wn}|'+ '|'.join(cols)+f'|{letters(arm["missed_rows"])}; {",".join(map(str,arm["missed_names"])) or "none"}|')
    report.extend(['',
      '**Where prefix support failed:** the en1 w move has 13 prefix uses and supports 388–424 current matched constraints; its best different prefix row loses 34–35 matches. Adding suffix LM still makes its best single change lose 938–1559 joint-score units. S-CF includes w in two en1 states but still misses wrong names; en1_s1 retains w plus three wrong names. Wrong name origins 3/5/6/12 retain 17/15/11/15 direct prefix matches, and their best swaps all lose joint score. Errors still protect one another. S-LOC finds 64 onsets across 72 message-state pairs, but 45 are exactly at the known-prefix boundary and 51 within three characters; these windows mostly identify the supplied/unknown transition. The absent-letter safeguard raises row recall but displaces other errors. Prior fresh0’s 19 wrong rows/15 wrong names cannot fit a single 16/13 block at all.','',
      'Correctness: seven-card exhaustive independent scoring matches both legal-row maxima (130 alternative rows each) and all 21 name swaps. Full-size evaluation exhausts **697,840 different legal rows + 3,248 name swaps**, 10.81–11.40 seconds/state, without caps. Independent Python replay checks all 208 selected row maxima and all 3,248 pair scores, plus every sealed block. Every native child is timed, launched above 6 GiB free and reaped; at most two single-thread native workers.','',
      '|Date|Step|Solver|Family version|Known letters needed|Budget / tracked result|',
      '|---|---|---|---|---|---|',
      '|2026-11-17|1357|Suffix localization / single-change counterfactuals + planned exact refill|L1249 p29,A27, supplied readers; names/moves unknown|449/1027; no new qualifying recovery row|180s selector cap/state; all eight complete; 0/8 complete blocks per selector; 900s/arm LNS unlaunched|','',
      f'Start **2026-11-17T05:36:02Z**; documentation checkpoint **{clock("report_clock"):.1f}/14400 measured awake seconds**. Stage 2 certifications **0/0 attempts**, control **0/0**, and no new null run; Stage 3 fresh gate **not run**, all answers remain sealed. There is no fresh handoff authorization after Stage 1 STOP. Bulk/cache/temp stays under generated/sl1357/; historical pins and the 98% plus proven-equivalence owner gate are unchanged. Compact freeze, seals, recall/support, audit, child and regeneration receipts: results/suffixloc_1357_20261117/.','',
      'NEXT: '+NEXT])
    (ROOT/'notes/SUFFIXLOC_20261117.md').write_text('\n'.join(report)+'\n')
    summary=['<!-- BEGIN_DAILY_STEP1357 -->','## Daily summary — November 17, 2026, step 1357','',
      'We tested three ways to use the unknown ends of practice messages to choose which puzzle moves and card names need replacing.',
      'None selected every mistake in any of eight saved English searches, so the required repair and fresh tests did not run.',
      'The strongest method found about eighty-seven percent of wrong moves and sixty-three percent of wrong names, below the earlier rule overall.',
      'Wrong moves and names can still support each other, and most detected language breaks sat at the edge of the supplied text.',
      'Only a saved synthetic certificate replay was readable, the new practice answers remain sealed, and the real puzzle stayed untouched.',
      '<!-- END_DAILY_STEP1357 -->','','<!-- BEGIN_SUFFIXLOC1357 -->','## Step 1357 — SUFFIXLOC','',
      '|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|','|---|---|---|',
      '|2026-11-17 /1357-CORRECT|Pinned tools and independent suffix scoring reproduce synthetic controls before selection.|PASS: byte-identical1298/refill; saved dev/certificate replay;7-card known-key and exhaustive130row/21pair score checks;208row maxima/3248pair scores replay; fresh seals intact. [Report](SUFFIXLOC_20261117.md).|',
      '|2026-11-17 /1357-LOC|Sustained suffix surprisal localizes all wrong rows/names in a16/13block.|NOTHING: S-LOC41.63%rows/55.89%names,48.76%combined,0/8complete; ideal two-block ceiling8/8.45/64onsets at known boundary.|',
      '|2026-11-17 /1357-CF|Best single legal row/name counterfactual under prefix+suffixLM exposes protected errors.|NOTHING: S-CF86.79%/63.17%,74.98%combined,0/8complete; ideal two-block ceiling7/8;697840row+3248pair changes; w still loses938–1559score units.|',
      '|2026-11-17 /1357-HYB|Absent-letter rows plus onset ranking and trimmed1350name closure cover hidden rare errors.|NOTHING: S-HYB69.12%/55.89%,62.50%combined,0/8complete; ideal two-block ceiling8/8. v2combined86.85%,2/8complete;1356combined72.13%,0/8; random53.10%,8/8192draws.|',
      '|2026-11-17 /1357-LNS-FRESH|Passing suffix selector enables paired LNS and sealed bilingual validation.|NOT_RUN_STAGE1_STOP: selector/control0/0attempts,null unattempted,fresh gate unrun;4plants+null intact. No Eye fit,new recovery credit or qualifying tracked row.|','',
      'NEXT: '+NEXT,'<!-- END_SUFFIXLOC1357 -->','']
    ledger=ROOT/'notes/IDEAS.md';pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));fold=[];extras=[]
    for path in pending:
        # Lane1 owns these compact ledger additions; preserve their exact text.
        content=path.read_text();fold.append(dict(source=pin(path),characters=len(content)));extras.append(content.rstrip());path.unlink()
    ledger.write_text('\n'.join(summary)+'\n'+ ('\n\n'.join(extras)+'\n\n' if extras else '')+ledger.read_text())
    dump('LEDGER_FOLD',dict(rows=fold,count=len(fold),lane=1,utc=utc()))
    (ROOT/'README.md').write_text('''# Noita Eye Messages

**No readable Eye text appeared.** [SUFFIXLOC](notes/SUFFIXLOC_20261117.md) tested three suffix-language selectors on the 29-card practice deck with 449/1027 supplied characters. Each contained every wrong move and name in 0/8 development states, versus 2/8 for the earlier v2 rule. The strongest selector recalled 86.79% of wrong moves and 63.17% of wrong names. The required stop rule kept LNS and fresh validation unrun; four fresh plants and their null remain sealed. Only a saved synthetic certificate replay produced readable text.

[Ledger](notes/IDEAS.md) · [Research map](research-map.html)

|Date/step|Solver and family|Known letters / result|Budget|
|---|---|---|---|
|2026-11-11/1321|Physical-key annealing, L1249 p29, names unknown|75% (766/1027), fresh4/4 certified; null legal but unreadable|1200s/case|
|2026-11-17/1350|Exact refill +1298 full-budget v2, same practice family|449/1027; saved EN2/6 vs control0/6; fresh1/3 partial|900s/arm; fresh up to1200+1200s|
|2026-11-17/1356|Exact prefix-support selection, same practice family|449/1027;0/8 complete blocks; later stages stopped|240s confidence cap/state|
|2026-11-17/1357|Suffix localization / single-change counterfactuals|449/1027; all selectors0/8 complete blocks; no new recovery row|180s cap/state, actual10.81–11.40s|

Wrong moves and names can jointly support a misleading prefix fit. Suffix evidence improved move selection but still missed the names needed for an exact refill. These practice results leave the recovery frontier unchanged and do not authorize an Eye run.

NEXT: Test coupled legal move-and-name counterfactuals with suffix language on the eight development states, starting with the strongly supported w move.
''')
    dump('REPORT',dict(status='STAGE1_STOP',metrics=metrics,fresh_gate_ran=False,new_readable_text=False,saved_synthetic_certificate_replay_readable=True,next=NEXT,awake_seconds=clock('documentation_after')))

if __name__=='__main__':globals()[sys.argv[1]]()
