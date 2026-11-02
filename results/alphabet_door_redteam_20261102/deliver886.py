from common886 import *
import re
def prose_spaces(text):
 for a,b in [('gap2','gap 2'),('gap4','gap 4'),('gap9','gap 9'),('full11-gap','full 11-gap'),('observer881 matches','observer881 matches'),('labeled83-cycle','labeled 83-cycle'),('independent128-key','independent 128-key'),('**:16','**: 16'),('fixed.002','fixed .002'),('lane1','lane 1'),('**,2000','**, 2000')]:text=text.replace(a,b)
 prefixes='count|is|from|to|contributes|deadline|named|No|no|covers|on|as|sums|Mode|delays|last|passes|Pilot|unchanged|has|across|original|estimates|below|per|the|Main|plus|versus|rises|first|second|The|First|means|after|removes|undo'
 text=re.sub(r'\b('+prefixes+r')(?=\d)',r'\1 ',text)
 # This runs only on the human report/pending strings; no paths contain these.
 text=text.replace('45min','45 min').replace('Letter-dependent+1','Letter-dependent +1').replace('Context−1','Context −1')
 return text
def fmt(x):return '—'if x is None else f'{x:.2f}'
def pv(x):return f'{x:.4g}'
def joined(xs):return '/'.join(fmt(x)for x in xs)
def run():
 checkpoint('close_before');main=read(D/'MAIN_TABLES.json');pilot=read(D/'PILOT_TABLES.json');comp=read(D/'MAIN_COMPARISONS.json');ver=read(D/'VERDICTS.json');spec=read(D/'SPECTRUM.json')['groups'];grid=read(D/'GRID_GAP9.json');prices=read(D/'PRICES.json');power=read(D/'POWER.json');byte=read(D/'BYTE_COMPARISON.json');recount=read(D/'RECOUNT_MAIN.json');rp=read(D/'RECOUNT_PILOT.json');rebuilt=read(D/'VERDICT_REBUILD.json');integrity=read(D/'MAIN_INTEGRITY.json')
 assert all(x['passed']for x in [recount,rp,rebuilt,integrity,read(D/'CONTROLS.json'),read(D/'CONTROL_REPLAY.json')])
 for p in [recount,rp]:assert all(n==8 for n in p['balanced'].values())and len(p['balanced'])==40
 cells=['REF','AW03','AW33','AK03','AK33'];texts=['SB3L','FSL'];keys=[c+'_'+t for c in cells for t in texts]
 linesout=[
 '# Alphabet door red team — step 886, lane 3','',
 'No readable unknown text appeared or was sought. **Part A: '+ver['labels']['A']+'. Part B: '+ver['labels']['B']+'.** The smaller-alphabet W escape survives the independent rebuild, and the K tape enters the same short-range door at its own cheaper legality price. Both AW delays and both AK delays pass on both texts. This is a synthetic generator result, not an Eye plaintext, key, cipher-origin claim or recovery-gate credit.','',
 '**The door trades much of the gap2 and gap4 mismatch for a gap9 mismatch.** W means gap9=8.39–8.66 and K=8.32–8.73 against the committed Eye count18; REF is11.39–11.51. The full11-gap mean-distance sum improves from26.84/27.17 in REF to19.95–21.52 in the smaller-alphabet cells, but gap9 alone contributes9.83–11.25 of that sum. Short-gap statistics alone move no score.','',
 f"Start **{TASKSTART.isoformat()}**; deadline10:44:48.441538 UTC. Main wall **{read(D/'MAIN_WALL.json')['seconds']:.3f}s**, sum of the two worker elapsed times **{sum(read(D/f'MAIN_RUN{s}.json')['seconds']for s in [0,1]):.3f}s**, both <45min. At most two numerical workers, each single-threaded. No startup stalls, installation or downloads. [CLOCK](../results/alphabet_door_redteam_20261102/CLOCK.jsonl) records checks before/after stages; all UTC is charged awake.",
 '',
 'Protocol and the prose codec were written before opening the named882 implementation files. One author subsequently read those files and keys, so this is **not blind independent authorship**. The initial prose assumed a different symbol serialization order; source inspection resolved it to EN `ABCDEFGHIJKLMNOPQRSTUVWXYZ ` and FI `ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ ` before the comparison. No882 defect was found, and no882 number needs correction. [Protocol](../results/alphabet_door_redteam_20261102/PROTOCOL.md), [access disclosure](../results/alphabet_door_redteam_20261102/READ_ACCESS.md), [read log](../results/alphabet_door_redteam_20261102/READS.jsonl), [repairs](../results/alphabet_door_redteam_20261102/REPAIRS.json).','',
 f"The saved check covers128 keys per cell/text, including REF: **{sum(byte['keys_by_cell'].values())} packets/{byte['characters']:,} characters**, byte-identical in the prose and native encoders. Fold comparison covers128 parent draws per text, balanced by language (256 packets). The action sampler independently matches every action and rejection count on128 saved keys; observer881 matches all requested saved scalar/event values on1536 parent/null packets. The only observer-helper extension is uncapped all-nine-body closures, as882's final path already uses; a nine-body-ring final-path fault catches an eight-body cutoff. [Byte check](../results/alphabet_door_redteam_20261102/BYTE_COMPARISON.json), [sampler replay](../results/alphabet_door_redteam_20261102/ACTION_SAMPLER_REPLAY.json), [observer replay](../results/alphabet_door_redteam_20261102/OBSERVER_SAVED_REPLAY.json).",'',
 '## Fixed law, controls and pilot','',
 'English folds J→I,Q→K,X→S,Z→S (A23); Finnish folds B→P,C→K,F→V,Q→K,W→V,X→S,Z→S,Å→O (A22). Fold after source construction and before encryption, identically for every packet. No folded no24 rejection is rerun. The frozen cyclic gap laws are A22:1×2,6×3,12×4,3×5; A23:2×2,5×3,16×4. Each sums83; order and phase are uniform. Mode0, original K0P eight-swap proposal/support, +1 frame. G03/G33 use delays0/3 and SUM of the last3 earlier letters+1, with zero missing history. REF is natural W A27/A30 at G33.','',
 'W requires S[R] and every U[a][R] disjoint R. K requires U[a][R] to omit R[a]; its guard is live and redirects a selected collision to the first nonbank site without changing the action tape. AW03/AW33 share each W tape, and AK03/AK33 share each K tape. The independent natural-bank DP samples a uniform independent subset of the labeled83-cycle then a uniform cyclic name. Deck naming is uniformly shuffled and all measured events are face-relabeling invariant.','',
 'The separately written inverse-position decoder passes128 full-size keys per cell, alphabet and text: **2,629,120 characters**, zero doubles. Every clean saved path and all eleven operational faults reach the production final-label wrapper. Faults cover fold timing/choice, omitted gap/circumference, K legality in W, counted-unapplied guard, text-reading sampler, missing grid, capped closure, S2-less JOINT51, one-sample shared REF and NOT_BUILT-as-zero. Saved fixtures exercise every branch of both verdicts. [Controls](../results/alphabet_door_redteam_20261102/CONTROLS.json), [final-path replay](../results/alphabet_door_redteam_20261102/CONTROL_REPLAY.json).','',
 f"Pilot128/cell/text, balanced languages, books rotated through the unchanged759 source path; no pilot rows enter the main. Whole-rule power at measured complete-tuple donor rates is **{power['power']['A']:.3f} for REBUILD_AGREES and {power['power']['B']:.3f} for K_ENTERS**,2000 replicates. Source indices, both texts, all arms and shared sampled REF stay paired; own-null indices use an independent channel. These are plug-in power estimates, not a near-boundary guarantee. Negative labels contradicted by the pilot did not stop any main cell. [Power](../results/alphabet_door_redteam_20261102/POWER.json).",'',
 '|Pilot cell/text|LATE5/CMm5/JOINT51 /128|S2 median|G2/G4/G9 means|active/selected guards mean|','|---|---:|---:|---:|---:|']
 for a in keys:
  q=pilot[a+'/all'];e=q['events'];m=q['means'];linesout.append(f"|{a}|{e['LATE5']}/{e['CMm5']}/{e['JOINT51']}|{fmt(q['medians']['S2'])}|{joined([q['gaps_mean'][i]for i in [0,2,7]])}|{fmt(m['guards'])}/{fmt(m['selected_guards'])}|")
 linesout+=['','Pilot S2/raw-bin summaries, gaps2–12, CMm5, box shares, JOINT51, first-failing-clause counts and language splits are fully enumerated in [PILOT_TABLES.json](../results/alphabet_door_redteam_20261102/PILOT_TABLES.json). No AK cell was NOT_BUILT.','',
 '## Proposal prices and actual guards','',
 'Price is the conditional action rejection sum Σletters log2(proposed/accepted), plus log2(1280)=10.321928 grid bits for both AW and AK. Each price sample has128 fresh accepted actions per letter across128 key-law draws; no text is available to the sampler. These are prior prices conditional on the bank/support law, not full key entropy or recovered bits.','',
 '|Route/A|Action bits|Grid bits|Total bits|','|---|---:|---:|---:|']
 for route in ['W','K']:
  for A in ['22','23']:
   q=prices[route][A];linesout.append(f"|{route}/{A}|{q['action_bits']:.6f}|{q['grid_bits']:.6f}|{q['total_bits']:.6f}|")
 linesout+=['','The original882 W price estimates34.445/36.947 bits are preserved. This independent128-key prior sample estimates36.489/40.436; it does not replace or regrade those finite estimates. AK totals are below43 in both alphabets. [Per-letter proposed/accepted counts](../results/alphabet_door_redteam_20261102/PRICES.json).','',
 '|K cell/text|Active/selected mean per1027|Active/selected per1018 eligible clocks|Selected/active|','|---|---:|---:|---:|']
 for a in keys:
  if not a.startswith('AK'):continue
  q=main[a+'/all']['means'];active=q['guards'];sel=q['selected_guards'];linesout.append(f"|{a}|{active:.3f}/{sel:.3f}|{100*active/1018:.3f}%/{100*sel/1018:.3f}%|{100*sel/active:.3f}%|")
 linesout+=['','Every W active/selected guard count is zero. The separately written decoder recounts every guard in every generated parent packet, including both K delays.','',
 '## Fresh main','',
 '1024 packets/cell/text,512 own nulls/cell/text, balanced EN/FI. REF uses the same parent draws as all four other cells. REF also has512 extra own nulls for descriptive comparison. Own nulls use the759 channel: parent ancestry, protected isomorph blocks/openings, body histograms and no-doubles are retained. Missing cells are never filled with zero. Main10240 parents plus5120 nulls; no source draw was dropped and no Eye input was read.','',
 '|Cell/text|LATE5|CMm/CMm5|JOINT51|S2 median|Raw-bin medians1–5|E8 median|Omega median / placement|R/J/M medians|largest/passages|raw/merged closures|','|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|']
 for a in keys:
  q=main[a+'/all'];e=q['events'];m=q['medians'];linesout.append(f"|{a}|{e['LATE5']}|{e['CMm']}/{e['CMm5']}|{e['JOINT51']}|{fmt(m['S2'])}|{joined(q['bins_median'])}|{m['E8']:.3f}|{m['Omega']:.3f}/{q['Omega_placement']:.3f}|{joined([m[k]for k in ['R','J','M']])}|{fmt(m['largest'])}/{fmt(m['passages'])}|{fmt(m['closures'])}/{fmt(m['closures_m'])}|")
 linesout+=['','Omega placement is the fraction of own packets below the committed Eye Omega, with half ties. Exact raw/merged closure distributions, full scalar means/medians, five raw-bin means/medians, gaps2–12 and language splits are retained in [MAIN_TABLES.json](../results/alphabet_door_redteam_20261102/MAIN_TABLES.json).','',
 '|Cell/text|Mean gaps2–12|G2≤5 / G4≥26 / box / JOINT51 counts|JOINT51 p REF / own null|LATE5 share / REF share|','|---|---|---:|---:|---:|']
 for a in keys:
  q=main[a+'/all'];e=q['events'];t=a.rsplit('_',1)[1];ref=main['REF_'+t+'/all'];p=comp[a]['JOINT51'];ps='—'if a.startswith('REF')else pv(p['REF_'+t]['p_greater']);linesout.append(f"|{a}|{joined(q['gaps_mean'])}|{e['gap2_le5']}/{e['gap4_ge26']}/{e['gap_box']}/{e['JOINT51']}|{ps}/{pv(p[a+'_NULL']['p_greater'])}|{e['LATE5']/1024:.5f}/{ref['events']['LATE5']/1024:.5f}|")
 linesout+=['','All eight non-REF corners pass: JOINT51≥2%, ≥4×sampled REF on that text, one-sided two-sample Fisher p<.002 against REF and own null, LATE5≥half REF. The source pairing is retained for power; the fixed label uses the requested two-sample count tables. [Exact counts/p values](../results/alphabet_door_redteam_20261102/MAIN_COMPARISONS.json), [ESCAPE corners](../results/alphabet_door_redteam_20261102/VERDICTS.json).','',
 '|Cell/text|Own-null LATE5/CMm5/JOINT51 /512|Own-null mean G2/G4/G9|p REF (LATE5/CMm5/JOINT51)|p null (LATE5/CMm5/JOINT51)|','|---|---:|---:|---:|---:|']
 for a in keys:
  q=main[a+'_NULL/all'];e=q['events'];t=a.rsplit('_',1)[1];pr='—'if a.startswith('REF')else '/'.join(pv(comp[a][ev]['REF_'+t]['p_greater'])for ev in ['LATE5','CMm5','JOINT51']);pn='/'.join(pv(comp[a][ev][a+'_NULL']['p_greater'])for ev in ['LATE5','CMm5','JOINT51']);linesout.append(f"|{a}|{e['LATE5']}/{e['CMm5']}/{e['JOINT51']}|{joined([q['gaps_mean'][i]for i in [0,2,7]])}|{pr}|{pn}|")
 linesout+=['','These three-event comparison p values are one-sided greater; only JOINT51 uses the p threshold in ESCAPE. LATE5 needs the observed retention ratio, and CMm5 is descriptive. Full two-sided comparisons are also retained.','',
 '|AW versus882|Two-sided Fisher p LATE5|Two-sided Fisher p JOINT51|','|---|---:|---:|']
 for a in keys:
  if a.startswith('AW'):linesout.append(f"|{a}|{pv(comp[a]['LATE5']['882']['p_two_sided'])}|{pv(comp[a]['JOINT51']['882']['p_two_sided'])}|")
 linesout+=['','AW33 SB3L rises72 versus43 JOINT51; p=.0069635 remains above the fixed.002 agreement cutoff. Both AW cells agree on both texts at that cutoff.','',
 '|Cell/text/language|LATE5/CMm5/JOINT51 /512|S2 median|G2/G4/G9 mean|R/J/M medians|','|---|---:|---:|---:|---:|']
 for a in keys:
  for lang in ['en','fi']:
   q=main[a+'/'+lang];e=q['events'];m=q['medians'];linesout.append(f"|{a}/{lang}|{e['LATE5']}/{e['CMm5']}/{e['JOINT51']}|{fmt(m['S2'])}|{joined([q['gaps_mean'][i]for i in [0,2,7]])}|{joined([m[k]for k in ['R','J','M']])}|")
 linesout+=['','First-failing-clause order is S2<45, S2>95, bin0>6, bin1<8, bin2>24, bin3<28, bin4>24; PASS otherwise.','',
 '|Cell/text|First failing clause counts|','|---|---|']
 for a in keys:linesout.append(f"|{a}|"+'; '.join(f'{k}: {v}'for k,v in main[a+'/all']['first_fail'].items())+'|')
 linesout+=['','## Whole spectrum — report only, no label or weight','',
 '|Cell/text|G9≥18 / G8≤11 / G12≤7 / JOINT51∧G9≥18 counts /1024|Σ(Eye−mean)²/mean|Gap9 term|Held-out Eye lower-tail placements (two directions)|','|---|---:|---:|---:|---:|']
 for a in keys:
  q=spec[a];n='/'.join(str(q[k])for k in ['gap9_ge18','gap8_le11','gap12_le7','JOINT51_and_gap9_ge18']);linesout.append(f"|{a}|{n}|{q['Eye_sum']:.4f}|{q['Eye_terms'][7]:.4f}|{q['placements'][0]['Eye_lower_tail']:.4f}/{q['placements'][1]['Eye_lower_tail']:.4f}|")
 linesout+=['','|Cell/text|Each term for gaps2–12|','|---|---|']
 for a in keys:linesout.append(f"|{a}|"+'/'.join(f'{x:.4f}'for x in spec[a]['Eye_terms'])+'|')
 linesout+=['','[SPECTRUM.json](../results/alphabet_door_redteam_20261102/SPECTRUM.json) includes these packet shares and terms for every own null too. For each cell, the first512 balanced packets are calibration and the second512 a held-out reference, then directions are reversed. At equal packet opportunities, the two-sample statistic is Σ(x−mean(reference))²/[pooled_mean×(1+1/m)], with pooled_mean=(x+sum(reference))/(m+1). The Eye and calibration packets use the same sampled held-out group. No packet contributes to its own reference. The full-mean sum requested in the task is separately retained. These placements are empirical and descriptive; overlapping gap columns do not justify a chi-square reference distribution. The Eye vector lies inside these broad packet distributions, so the mean gap9 miss is not a universal family refutation.','',
 '|A|Largest in-box frozen-screen exact-kernel gap9 mean (16 keys)|Largest saved confirmation mean (128 keys)|','|---|---:|---:|']
 for A in ['21','22','23','24','25','26','27','30']:
  q=grid['maxima'][A];qq=grid['saved_confirmation_maxima'][A];linesout.append(f"|{A}|{fmt(q['gap9_mean'])if q else'no in-box spec'}|{fmt(qq['gap9_mean'])if qq else'no in-box spec'}|")
 linesout+=['','The366 saved screen rows only held gaps1–4;72 in-box specs were deterministically replayed with their original seeds to12. First4 means, every proposal count and all construction counts match. No new spec, seed search or selection was introduced. A22/A23 maximum in-box grid prior means11.30/11.93 remain below18; this is a finite frozen-menu result, not a theorem about every possible bank law. The full winning specs are in [GRID_GAP9.json](../results/alphabet_door_redteam_20261102/GRID_GAP9.json).','',
 '## Recount, verdicts and interpretation','',
 f"The separate previous-occurrence/BFS/dictionary-map/all-nine-cycle recount checks **{sum(recount['counts'].values())} main packets** and **{sum(rp['counts'].values())} pilot packets**:16 balanced packets per parent and null cell (eight/language), plus every fresh CMm5 or JOINT51 corner. All fields agree. Every generated parent already passed the separate inverse decoder. Both verdicts were rebuilt once directly from saved rows with separate grouping and Fisher logic: **{rebuilt['labels']['A']} / {rebuilt['labels']['B']}**. [Main recount](../results/alphabet_door_redteam_20261102/RECOUNT_MAIN.json), [pilot recount](../results/alphabet_door_redteam_20261102/RECOUNT_PILOT.json), [verdict rebuild](../results/alphabet_door_redteam_20261102/VERDICT_REBUILD.json), [code/input integrity](../results/alphabet_door_redteam_20261102/MAIN_INTEGRITY.json).",'',
 '**Exposed/post hoc:** the box,2% floor,43-bit limit and both doors were written with the Eye exposed. The bank law was selected on the box. K cells and the spectrum tally were added after882. This task freezes those choices before fresh pilot/main, but does not turn them into unexposed discoveries. Both text sources still carry Eye-derived sites. The new source/seed draws and two-sample comparisons do not remove that limitation.','',
 '**K_ENTERS means** the letter-dependent family gets the same short-range pattern at its own legality price. The smaller alphabet removes30.11 nominal action bits per letter (EN27→23:120.44; FI30→22:240.88); none is recovered information. Folding loses distinctions and adds equalities. There is no evidence here that the eyes used either alphabet, and the gap9 trade remains. The planner rule would give Letter-dependent+1 and Context−1; REBUILD_AGREES does not undo882. The shared ledger, scores, research map and AGENTS are untouched; lane1 reviews the pending handoff.','',
 'No raw Eye read/hash/fit, private fixture or historical answer access, game/saves/login, global install, external contact/post, other-process intervention, power/system setting or event-log access occurred. The 98% plus proven-equivalence recovery gate is unchanged and unused. All task writes/temp/cache/bulk are repository-local; historical sources and other clones are read-only. No readable unknown text or cipher SIGNAL appeared.','',
 'Unbuilt follow-ups, none started:','',
 '1. Replicate the frozen A22/A23 W/K law on untouched public books with source relations chosen without Eye-derived sites.','2. Derive and exhaustively validate a physical guard-aware finite-reset gap kernel, including spare-site redirection.','3. Give bank/support/fold selection a complete description code beyond conditional action rejection and the charged grid.','4. Predict R/J/M changes from folding before encryption and validate on a fresh source-only cohort.','',
 'NEXT: Replicate the frozen A22/A23 W/K law on untouched public sources without Eye-derived equality sites.','']
 report='\n'.join(linesout)
 report=report.replace('Full two-sided comparisons are also retained.','Full two-sided comparisons are also retained. FSL median M is 8 in AW/AK versus 9 in REF, below the card target 12; FSL CMm5 is only 4–13/1024. The short-range ESCAPE rule does not require a full map-card fit.')
 (ROOT/'notes/ALPHABET_DOOR_REDTEAM_20261102.md').write_text(prose_spaces(report))
 pending='''# Step 886 pending Tier 1 rows

The smaller-alphabet W escape matched882 byte for byte and replicated on fresh draws, while K entered the same short-range door at11.37/11.79 total bits with its guard live. Both doors retain a gap9 mean miss, all choices remain Eye-exposed, and no readable unknown text, Eye fit, cipher SIGNAL or recovery-gate credit appeared.

|Step / family|Hypothesis / scope|Result|Tier 1 status|Receipt|
|---|---|---|---|---|
|886 / context, alphabet door rebuild|Independent prose codec/sampler, frozen A22/A23 W G03/G33, synthetic only|REBUILD_AGREES;128 saved keys/cell/text byte-identical; AW JOINT51 80/58 and72/53 of1024 vs REF6/1; no882 defect|UNCLEAR for Eye mechanism; generator replication passes|notes/ALPHABET_DOOR_REDTEAM_20261102.md; results/alphabet_door_redteam_20261102/VERDICTS.json|
|886 / letter-dependent, K alphabet door|Same frozen banks/folds, K legality with live guard, G03/G33|K_ENTERS; AK JOINT51 99/62 and66/55, all four corners pass; A22/A23 prices11.366/11.789 bits; planner rule Letter-dependent+1, Context−1, for lane1 review|UNCLEAR for Eye mechanism; synthetic door enters|results/alphabet_door_redteam_20261102/PRICES.json; VERDICT_REBUILD.json|
|886 / whole short-gap spectrum|Report-only paired-gap spectrum and frozen882 grid replay|Mean G9 about8.3–8.7 vs Eye18; frozen in-box A22/A23 grid maxima11.30/11.93; trade from G2/G4 miss to G9 miss; no label or score|UNCLEAR; no independent cipher SIGNAL|results/alphabet_door_redteam_20261102/SPECTRUM.json; GRID_GAP9.json|

Only lane1 should fold these rows into the shared ledger. REBUILD_AGREES does not undo882; both alphabet doors, box,2% floor,43-bit limit and bank selection are post hoc with the Eye exposed, and source texts retain Eye-derived sites.

NEXT: Replicate the frozen A22/A23 W/K law on untouched public sources without Eye-derived equality sites.
'''
 (ROOT/'notes/pending/step886_IDEAS_ROWS.md').write_text(prose_spaces(pending).replace('matched882','matched 882').replace('at11.37','at 11.37').replace('and72/53','and 72/53').replace('and66/55','and 66/55').replace('of1024','of 1024').replace('REF6/1','REF 6/1').replace('prices11.366','prices 11.366').replace('about8.3','about 8.3').replace('Eye18','Eye 18'))
 # No generated archive/binary is committed; retain sizes and SHA256 receipts.
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_symlink():manifest.append(dict(path=str(p.relative_to(ROOT)),symlink=os.readlink(p)))
  elif p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 write(D/'GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See REPRODUCE.md; absolute Python -B; task source scripts and fixed namespaces. Historical public-source inputs are read-only.',raw_eye_inputs=0))
 write(D/'TIMING.json',dict(start=TASKSTART.isoformat(),report_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),report_awake_s=elapsed(),main_wall_s=read(D/'MAIN_WALL.json')['seconds'],main_worker_seconds=sum(read(D/f'MAIN_RUN{s}.json')['seconds']for s in [0,1]),maximum_numerical_workers=2,maximum_threads_per_worker=1,hard_limit_s=12600))
 checkpoint('report_complete',labels=ver['labels'],manifest_files=len(manifest))
if __name__=='__main__':run()
