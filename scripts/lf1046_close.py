"""Independent compact-count recount, receipts and side-lane handoff."""
from lf1046_io import *
from scipy.stats import binomtest

def recount():
 clock('closeout_recount_before');protocol=read(R/'CENSUS_PROTOCOL1046.json');rows=[];checks=[];anatomy=[];packets=words=raw=0
 for a in [27,30]:
  census=read(R/f'CENSUS_A{a}1046.json');assert census['status']=='COMPLETE'
  check=read(R/f'RECHECK_A{a}1046.json');assert check['status']=='PASS';checks+=check['frames'];anatomy+=read(R/f'ANATOMY_A{a}1046.json')['rows']
  for row in census['frames']:
   fr=row['frame'];h,mode=parameters(fr);e=[json.loads(s)for s in(R/f'COUNTS_A{a}_{fr}_EYE1046.jsonl').read_text().splitlines()];n=[json.loads(s)for s in(R/f'COUNTS_A{a}_{fr}_NULL1046.jsonl').read_text().splitlines()]
   assert len(e)==row['entries']and len(n)==4*len(e)
   eyes=[bool(z[1])for z in e];nulls=[[bool(n[4*j+i][2])for j in range(len(e))]for i in range(4)]
   E=sum(x and not y for x,y in zip(eyes,nulls[0]));N=sum(y and not x for x,y in zip(eyes,nulls[0]));p=float(binomtest(E,E+N,.5,alternative='greater').pvalue)if E+N else 1.
   assert sum(eyes)==row['Eye']and list(map(sum,nulls))==row['nulls']and E==row['eye_only']and N==row['null_only']and p==row['p']
   assert not row['SIGNAL']and not row['Eye'],'Stage4admission requires completing the fresh owner gate; do not close here.'
   expected_words=a*a if not mode else a*(2*a-1)*(a if h==2 else 1)
   expected_raw=a*a if not mode else a**(2+h)
   for kind in ['eye','null']:
    full=read(G/f'census_A{a}_{fr}_{kind}_full.json')
    for o in full:
     assert o['status']=='ROOT_CENSUS'and o['words']==expected_words and o['base_roots']==a*a and o['represented_roots']==expected_raw
     assert o['language_evaluations']==o['naming_branches']==o['key_outputs']==0
     def weight(id):
      if not mode:return 1
      rootcls=id//(a if h==2 else 1);root,cls=divmod(rootcls,2);x=root//a
      return a if x==0 else 1 if cls==0 else a-1
     assert sum(d[3]for d in o['death_histogram'])+sum(weight(id)for id in o['survivor_ids'])==expected_raw
     packets+=1;words+=o['words'];raw+=o['represented_roots']
   rows.append(dict(A=a,frame=fr,entries=len(e),Eye=sum(eyes),nulls=list(map(sum,nulls)),p=p,threshold=row['threshold'],SIGNAL=False,status='COMPLETE',expected_reduced_roots_per_entry=expected_words,raw_roots_per_entry=expected_raw))
 write(R/'RECOUNT1046.json',dict(status='PASS',rows=rows,complete_count_packets=packets,reduced_root_decisions=words,represented_raw_root_decisions=raw,unresolved=0,readable_text=False,language_calls=0,naming_branches=0,key_outputs=0))
 write(R/'RECHECK1046.json',dict(status='PASS',frames=checks,total_entry_rechecks=sum(c['comparisons']for c in checks),dead_Eye=sum(c['dead_eye']for c in checks),dead_null0=sum(c['dead_null0']for c in checks),survivors_rechecked=sum(c['all_survivors']for c in checks)))
 write(R/'ANATOMY1046.json',dict(status='COMPLETE',rows=anatomy,scope='Frozen suffix-first canonical order; framed zero-based positions; paired exact keyword-root comparisons to original offset0. Not chronological prefix-first first-death claims.'))
 write(R/'STAGE4_ADMISSION1046.json',dict(status='NOT_ADMITTED',reason='All8alphabet/framing tests have0Eye survivors andp=1; none reaches the frozenSIGNALthreshold. No owner-gate plants,8negative gate packets or survivor-onlyEye naming run generated.',owner_gate='>=98percent plus certified ciphertext equivalence and exact all-message physical re-encryption,>=3/4fresh plants; unchanged.',reserved_gate_books=[b['book']for b in read(R/'RESERVATIONS1046.json')['books']],gate_plants=0,negative_gate_packets=0,Eye_decode_runs=0,readability_judge='None adopted; no language/naming outputs produced.'))
 clock('closeout_recount_complete',packets=packets,reduced_root_decisions=words,represented_raw_root_decisions=raw,rechecks=sum(c['comparisons']for c in checks))
 return rows,checks,anatomy

def finish():
 rows,checks,anatomy=recount();now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds()
 controls=read(R/'CONTROLS1046.json');pilot=read(R/'PILOT1046.json');fr=read(R/'FRAMINGS1046.json')
 verdicts={r['frame']:r['verdict']for r in anatomy if r['A']==27 and r['kind']=='Eye'}
 lines=['# Shared leaders before the hidden text — step1046','',
  'No readable Eye text appeared. The frozen A27 and A30 menus have zero surviving entries under all four powered leader framings, and all four matched null replicates are also empty. Every paired p-value is1; noSIGNAL, owner gate or Eye naming run is admitted.','',
  f'Started {START.isoformat()}; research/recount finished {now.isoformat()}, {elapsed/60:.3f} conservative elapsed machine/awake minutes. The Mac is declared never-sleeping; elapsed time is charged in full. One numerical child at a time, library thread counts1; no detached helpers. Budget ceiling220minutes including20closeout, within240awake minutes.','',
  'The task changes only the specified leader/framing assumption. The old1013crib of each body loses its firsthletters; the suffix is anchored at original framed positionh. It does not insert the entire original crib after the leader. Body lengths and all36fork lengths are transported byh for the detached suffix. All1534A27and1480A30entries remain unique at bothhvalues.','',
  'DETACH_h treats the firsthframed symbols as metadata and resets the cipher at positionh. Any one common83-card initial-state permutation R is absorbed by q0=H^-1 R H q, exactly extending1039. This covers a common indicator-controlled deck and shared legal preactions with fixed readers/word/update, and excludes body-specific states, changed mechanics or extra memory. ENCIPH_h emits the leader as unknown common letters; after the exact1008first-letter equivalence reduction there are1431/38637A27and1770/53100A30root choices for h1/h2, versus729/900DETACHroots. Full proofs and start-state limits are inFRAMINGS1046.json. The mechanism overlaps1020CT, but its framed common leader is not1020different rawc0values; no duplicate mechanism novelty credit.','',
  'Controls:12complete seven-card sets per framing, all7!namings under all4keywords,48sets total; all root sets agree with the separate physical exhaustive oracle. All12brute-selected framing faults are caught. Eight full-size supplied-key truths re-encrypt. Independent forward-position checks and the production pull-table counter share no state implementation. Fixed-key tests use a first-letter representative because that reduction assumes free naming.','',
  '| Framing | Truth kept | Median wrong-entry kill | Null packets surviving | Pilot |','|---|---:|---:|---:|---|']
 for r in pilot['frames']:lines.append(f"|{r['frame']}|{r['truth_kept']}/4|{r['median_wrong_kill']:.0%}|{r['null_surviving_packets']}/16|{r['status']}|")
 lines +=['','Each pilot has50transported wrong entries plus one shuffled true crib per parent, four natural-window public-source parents and16matched nulls, with all outputs sealed before grading. The predeclared disjunction passes through100percent wrong-entry discrimination despite substantial null survival. The pilot is source-conditioned and procedurally separated, not an owner recovery gate or OS-enforced blind test.','',
  'Both alphabets and all four framings were frozen and pushed before the first Eye-payload read. For each alphabet all null entries were counted, sealed and pushed before any Eye counts, including the offset0anatomy baseline. The family threshold reserves both arms:0.01/8=0.00125. Null seeds are1046900000+4*j+i; all4replicates are retained andi0is the sole paired primary control. The fixed1030/959law is applied to the retained suffix with dynamic lengths, preserving histograms, labels, no doubles, all forks, fixed opening/divergence positions and detected blocks/borders. The native and independent block detectors agree; no null redraw.','',
  '| Alphabet | Framing | Entries | Eye survivors | Null survivors i0/i1/i2/i3 | Exact paired p |','|---|---|---:|---:|---|---:|']
 for r in rows:lines.append(f"|A{r['A']}|{r['frame']}|{r['entries']}|{r['Eye']}|{'/'.join(map(str,r['nulls']))}|{r['p']:g}|")
 re=read(R/'RECOUNT1046.json');lines +=['',f"All {re['complete_count_packets']:,} primary census packets complete, representing {re['reduced_root_decisions']:,} reduced and {re['represented_raw_root_decisions']:,} raw root decisions. Forced suffix contradictions are reused across equivalent leading choices, not rerun as independent evidence. No caps, language evaluations, naming branches or key outputs. The independent physical checker matches all roots on50dead Eye plus50deadi0null entries per framing/alphabet:800entry rechecks. There are no survivors requiring additional rechecks.",'',
  'Anatomy uses the explicitly frozen suffix-first canonical P1order, not chronological prefix-first order. Positions are zero-based framed coordinates, and both the current and offset0baseline use the same reverse-body propagation. Paired comparisons include canonical suffix deaths with matching body; any additional leader-binding deaths are separately present in bulk receipts. This order can report a different body from historical body0first-death summaries.','',
  '| Alphabet | Framing | Packet | Verdict | Same framed position | Shift exactly h | Comparable roots |','|---|---|---|---|---:|---:|---:|']
 for r in anatomy:lines.append(f"|A{r['A']}|{r['frame']}|{r['kind']}|{r['verdict']}|{r['fixed_fraction']:.3%}|{r['shift_h_fraction']:.3%}|{r['comparable_same_body_roots']:,}|")
 lines +=['','The full framed-position, shift and body histograms are inANATOMY1046.json. These anatomy labels are descriptive and do not change the frozenSIGNALrule. The negative result closes these two transported menus under these four framings; it neither excludes arbitrary leader/state laws nor the A4family or other openings.','',
  'Stage4isNOT_ADMITTED: there is noSIGNALand noEye survivor. All four English gate books remain unplanted; no8negative gate suite and noP1Eye decode were generated. The owner98percent-plus-proven-equivalence gate and the absence of an adopted readability judge remain unchanged.','',
  'Freshness:959finite committed metadata records/239unique blobs cover1004and1006–1044with explicit books/used_ids fields;1009has none. Protected namespaces were excluded by Git before discovery, following the corrected1035filter plus the explicit1045prefix.1045metadata is forbidden by this task and was not accessed; consequently its reservation overlap cannot be independently certified here. IDs57400/57401/57402/57403are clear of accessible prior reservations and all explicit exclusions and reserved provisionally, with a mandatory re-audit before any later admitted gate. No gate uses them in this run. Pilots use exposed56600/56601.','',
  'Implementation/accounting corrections: the shell lacks the unqualifiedpython command, so all execution uses the exact venv interpreter. An initial missinglcphelper stopped before pilot numeric outputs; adding the task-local helper and replaying the same seeds fixed it without tuning. Lane1consumed the preliminary pending file while this task ran; checkpointing now tolerates its absence and the final handoff is recreated. The included unused renamedP1main emits a compiler return warning; no naming code is executed.','',
  'Preservation: no private fixture, protected job path/payload, historical Eye answer, game/account/save, unrelated process, power/event log, persistent setting, installation or external research post was accessed. Only public-source book downloads and the authorized Git checkpoints used the network. Existing1044pins were checked; all changes are task-owned, with no shared ledger/map edits. Bulk packets, source text, tables, executables and per-call outputs stay in ignoredgeneratedstorage, withGENERATED_MANIFEST1046.jsonand exact scripts for regeneration.','',
  'Regenerate in a fresh task-output directory/checkout: runlf1046_stage0.py,lf1046_build.py,lf1046_controls.py,lf1046_framings.py,lf1046_pilot.py; thenlf1046_census.py freeze, nulls27, eyes27, nulls30, eyes30; finallylf1046_close.py. Use /Users/vycdev/eyeloop/venv/bin/python and preserve the constants/seeds. Stage0freshness reservations are inherently state-dependent; reproducing a future owner gate requires a new audit. Scientific pins, compact counts and hash manifests are committed; no ignored files are promised to exist in another clone.','',
  'NEXT: Power-test a fork-consistent opening menu from independent public Noita lore, with its source construction frozen before another null-first legality census.']
 (ROOT/'notes/LEADER_FRAME_20261105.md').write_text('\n'.join(lines)+'\n')
 pending=['The old opening menus stay empty after removing or enciphering a common one- or two-symbol leader. Both alphabets match all four null controls with p=1, so no readable text or recovery gate is admitted.','',
  '|Tier|ID|Hypothesis|Test|Result|Numerical evidence|Report|','|---|---|---|---|---|---|---|']
 for r in rows:
  ar=next(z for z in anatomy if z['A']==r['A']and z['frame']==r['frame']and z['kind']=='Eye')
  pending.append(f"|1|step1046_A{r['A']}_{r['frame']}|The transported frozen crib is legal after a common{r['frame'][-1]}symbol leader.|12tiny complete sets/framing;4parent/16nullpilot; nulls-first full roots; independent50+50rechecks.|NOTHING / LEGALITY_EMPTY; noSIGNALor recovery credit.|Eye0/{r['entries']}; null0/0/0/0; p=1; anatomy{ar['verdict']};0caps.|[Leader report](../LEADER_FRAME_20261105.md)|")
 (ROOT/'notes/pending/step1046_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
 # Pins are read only inside task-owned generated storage; no new scientific
 # payload analysis is performed by this artifact manifest.
 manifest=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and not any(s in p.parts for s in ['tmp','cache'])]
 write(R/'GENERATED_MANIFEST1046.json',dict(status='COMPLETE',files=manifest,total_bytes=sum(p['bytes']for p in manifest),regeneration='See notes/LEADER_FRAME_20261105.md and scripts/lf1046_*. Exact inputs/seeds and per-call input/output hashes are retained.',scope='Task-owned ignored outputs only. No private or protected job namespace scan.'))
 clock('closeout_complete',awake_minutes=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60)
 checkpoint('complete both leader-frame arms, rechecks and no-admission closeout')
if __name__=='__main__':finish()
