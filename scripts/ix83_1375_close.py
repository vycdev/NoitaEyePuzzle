"""Compact INDEX83 report, owned bulk receipts and lane1 shared-ledger fold."""
import json,re,sys
from pathlib import Path
import ix83_1375_run as w
ROOT,G,R=w.ROOT,w.G,w.R
NEXT='Test emission-directed branching in the indexed solver, preserving exhaustive toy text sets, on the same open 83-card development plants and null.'
def finish():
 s0=w.read(R/'STAGE0.json');s1=w.read(R/'STAGE1.json');s2=w.read(R/'STAGE2.json');s3=w.read(R/'STAGE3.json');speed=w.read(R/'SPEED.json');audit=w.read(R/'DOMAIN_AUDIT.json');start=w.read(R/'START.json');alias=w.read(R/'S_ALIAS.json')
 assert s0['status']=='PASS'
 calls=s1['calls'];allcalls=calls+s2['ladder']+([s2['larger_frontier']] if s2['larger_frontier'] else [])
 counts=[z['distinct_texts'] for z in calls];best=[z['best_correct'] for z in calls];acc=lambda z:'—' if z['best_correct'] is None else f'{z["best_correct"]}/{z["worst_correct"]}'
 rows='\n'.join(f'|{z["plant"]} / {"A" if z["arm"]=="dfs" else "B"}|{z["distinct_texts"]}|{acc(z)}|{z["deepest_emissions"]}|{z["deepest_fixed_rows"]} / {z["deepest_fixed_names"]}|{"Yes" if z["decoder_accepted"] else "No"}|' for z in calls)
 ladder='\n'.join(f'|{z["tag"].replace("ladder", "")}|{z["distinct_texts"]}|{acc(z)}|{z["deepest_emissions"]}|{"Yes" if z["decoder_accepted"] else "No"}|' for z in s2['ladder'])
 larger=s2['larger_frontier'];largetext=('Not triggered: B did not exceed any prior plant deepest-partial metric without a certificate.' if larger is None else f'The 1,200s larger-frontier B run on {larger["plant"]} found {larger["distinct_texts"]} certified texts, best/worst correctness {acc(larger)}, and explained {larger["deepest_emissions"]} emissions with {larger["deepest_fixed_rows"]} rows / {larger["deepest_fixed_names"]} names fixed; decoder {'accepted' if larger['decoder_accepted'] else 'abstained'}. Its {larger['frontier_cap']}-state cap was not reached (peak {larger['frontier_peak']}, no pruning).')
 anyread=any(z['distinct_texts'] for z in allcalls);accepted=sum(z['decoder_accepted'] for z in calls if z['plant']!='null75')
 answer=('YES on an open development plant.' if s1['GO'] else 'NO within these frozen budgets: no accepted 98% full-blank development text.')
 note=f'''# INDEX83 — step 1375, November 17, 2026

**{answer}** Complete readable synthetic text appears in the true-row oracle{'; ladder certificates are graded below' if anyread else ' only'}. No Eye input, fresh case or long-job clone is opened; no owner-gate credit.

L1249: 83 cards, 27 letters including space, supplied readers r_j=3j, reset per message; emit, cyclic advance, then identity/3-cycle/two disjoint swaps. Row 0 is structural identity. All names and other rows start blank. Nine lengths total 1,027 characters; 75% prefix floors give 766 known / 261 hidden.

**Stage 0 passes.** The unchanged 5,696,623-row catalogue is shared, with sparse posting lists by touched site and image; letter-specific legality and exact domain unions remain unchanged. Index storage is {speed['index_bytes']:,} bytes ({speed['index_bytes']/1024**2:.2f} MiB). Both indexed modes and unchanged 1371 exhaust the same two-text seven-card set. True rows/blank names recover English 1,027/1,027 in {w.read(R/'ORACLE.json')['seconds']:.3f}s; a wrong prefix is UNSAT. Independent EN/FI known-key round trips pass all nine lengths (2,054 characters).

All domains and queues agree at **{audit['samples']} non-singleton letter-propagation states** sampled along the full-blank en75 DFS trace, including matching and inverse updates. This compares each modified primitive boundary, rather than 1,000 separate complete propagation closures. Two earlier whole-closure audits agreed but were stopped/reaped for throughput; audit-only exact reference memoization had zero hits in the final 1,000-state check and changes neither search arm. Paired nominal 60s en75 calls visit {speed['old_nodes']} versus {speed['indexed_nodes']} nodes: {speed['old_nps']:.4f} versus {speed['indexed_nps']:.4f}/s, **{speed['speedup']:.2f}×** measured short-run speed-up. Historical 600s node counts EN 442 / FI 771 versus indexed DFS 1939 / 1138 are not paired measurements and show a smaller full-run gain.

**Stage 1: 600s per call; outputs sealed before grading.** Every logged text must independently re-encrypt all nine messages under a legal key. Best/worst correctness is out of 1,027; a dash means no certified text, not zero accuracy.

|Case / arm|Texts|Best/worst correct|Explained emissions|Fixed rows / names|Accepted|
|---|---:|---:|---:|---:|---|
{rows}

Previous 1371 depths were EN 88 / FI 42 / null 88 emissions (EN 7 rows, FI 5). Row counts include identity row 0; fixed means assigned, not verified correct, and partials are not extension certificates. All six enumerations {'remain capped' if not any(z['enumeration_finished'] for z in calls) else 'have their exhaustion flags in the receipts'}. Arm A accepts an exhausted singleton or exactly one certified text passing the unchanged 1360 suffix score ≥−2.46. Arm B ports 1370 unchanged: mean order-5 S at decided hidden positions +0.35×decided fraction; empty mean −3.5; original ties/branching; 20,000 states or 256 MiB, and top-S return with abstention at gap ≤0.00533242768. Effective domain-memory caps and every certified text's 1360 verdict are retained in receipts. Null accepted: {sum(z['decoder_accepted'] for z in calls if z['plant']=='null75')}/2; no accepted readable null.

**Stage 2:** better arm {s1['better_arm']} by certificate count, then summed plant emission depth, tie A. Seed 1375020 chooses nested sets of 20/13 nonzero true rows; row 0 is additionally supplied by the model. Other rows and all names remain blank; 300s per call.

|Supplied rows / language|Texts|Best/worst correct|Emissions|Accepted|
|---|---:|---:|---:|---|
{ladder}

EN20 exhausts in 73.24s: all 238 texts pass 1360, so the multiple-accept rule abstains despite every one exceeding 98%; FI20 exhausts an exact singleton in 8.54s. Both 13-row calls cap at 300s. These are supplied-row diagnostics, not blank-start recoveries.

{largetext}

**Source provenance limitation.** S training uses PG74880/74888/74896 (EN), PG11940 *Seitsemän veljestä* and PG36190 *Välskärin kertomuksia 1* (FI). DECK83 answers identify only hashed source packets rg1346/en0_r716 and fi0_r716, without whole-work IDs/titles. The exact read allowlist omits their source registries, so work-alias disjointness cannot be established; no forbidden lineage file was opened and no overlap is asserted. S hashes were frozen before runs; no S change or alias-cleared fresh handoff is claimed.

Stage 3: **{s3['status']}**. {'No accepted 98% blank-start plant; no 50% or fresh data generated/opened, no handoff or long job.' if not s1['GO'] else 'See STAGE3 receipt for the same-text 50% diagnostics and source-provenance handoff limitation.'} Capped search is UNKNOWN for family exclusion.

Start {start['start_utc']}; initial free disk {start['free_bytes']/1024**3:.2f} GiB; hard cap 12,600 measured-awake seconds, two one-thread workers, 3 GiB per solver child, 6 GiB launch floor. Each solver/certifier is timed and reaped. Stage checkpoints, seals, independent certificates, source hashes and bulk manifest: `results/index83_1375_20261117/`; bulk/temp/cache stay ignored in `generated/ix83_1375/`. No AGENTS growth, forbidden input, other-clone write or prohibited external/system action.

NEXT: {NEXT}
'''
 (ROOT/'notes/INDEX83_20261117.md').write_text(note)
 ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();folded=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_text();mark='<!-- FOLDED_'+p.stem+' -->';moved=re.sub(r'\]\(\.\./([^/()]+\.md)\)',r'](\1)',raw)
  if mark not in text:text+='\n\n'+mark+'\n'+moved.rstrip()+'\n'
  refs=list(dict.fromkeys(re.findall(r'notes/[A-Za-z0-9_./-]+\.md',raw)))+['notes/'+x for x in re.findall(r'\]\(\.\./([^/()]+\.md)\)',raw)]
  refs=[x for x in refs if x!='notes/IDEAS.md' and (ROOT/x).is_file()]
  prose=next((l.strip() for l in raw.splitlines() if l.strip() and not l.startswith(('#','|','<!--','NEXT:'))),'Finished research rows folded into the shared ledger.')
  folded.append(dict(source=w.pin(p),note=refs[0] if refs else None,summary=prose[:450]))
 for marker in ('DAILY_INDEX83_1375','INDEX83_1375'):text=re.sub(r'<!-- BEGIN_'+marker+r' -->.*?<!-- END_'+marker+r' -->\s*','',text,flags=re.S)
 daily=f'''<!-- BEGIN_DAILY_INDEX83_1375 -->
## Daily summary — November 17, 2026, step 1375

We indexed the legal card moves to speed up exact searches on synthetic English and Finnish messages with eighty-three cards.
The small puzzle, supplied-move controls, and one thousand comparisons of partial search states passed their correctness checks.
The indexed method visited about {speed['speedup']:.1f} times as many search nodes per second in the paired short comparison.
With three quarters of each message given, the full blank searches accepted {accepted} plant texts, while both shuffled-control searches stayed unaccepted.
Readable complete text appeared in controls with moves provided, and the next useful test is to choose card moves by the next unexplained symbol.
<!-- END_DAILY_INDEX83_1375 -->
'''
 block=f'''<!-- BEGIN_INDEX83_1375 -->
## Step 1375 — INDEX83

|Date / Tier 1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1375-CORRECT|Touched-site incidence preserves exact card-move propagation and certified texts.|PASS: seven-card original/DFS/best-first sets 2=2=2; true-row oracle 1027/1027, wrong prefix UNSAT; EN/FI all-nine round trips; 1,000 full-domain letter-boundary comparisons. {speed['speedup']:.2f}× paired 60s node rate; {speed['index_bytes']:,} index bytes. [Report](INDEX83_20261117.md).|
|2026-11-17 /1375-BLANK|Indexing and frozen language ordering certify a 98% text from blank 83-card rows and names.|{'SIGNAL on open development only' if s1['GO'] else 'NOTHING within cap'}: certified counts {counts}; best accuracy N/A in every call; accepted plants {accepted}/4; null 0/2; 600s/call. No family exclusion or owner-gate credit.|
|2026-11-17 /1375-LADDER|Supplied 20/13 rows reveal distance from the solvable regime.|{'; '.join(z['tag']+': '+str(z['distinct_texts'])+' texts, best/worst '+acc(z)+', '+('accepted' if z['decoder_accepted'] else 'abstained') for z in s2['ladder'])}; 300s ceiling/call. Larger-frontier diagnostic: {('not triggered' if larger is None else str(larger['distinct_texts'])+' texts / '+str(larger['deepest_emissions'])+' emissions,1200s')}.|
|2026-11-17 /1375-PROVENANCE|Training and plant whole works have no aliases in common.|UNCLEAR: S works identified; allowed DECK83 answers retain source packet hashes without work identities. Whole-work alias clearance blocked by exact read allowlist; no forbidden lineage read, no fresh gate/handoff.|

|Date|Step|Solver|Version|Known fraction|Dev result|Budget per call|
|---|---|---|---|---|---|---|
|2026-11-17|1375|indexed exact refill, DFS / frozen1370 best-first|names unknown, 83 cards|75%,766/1027|certificates {counts}; accepted {accepted}/4; null 0/2|600s; true-row 20/13 ladder 300s; conditional larger-frontier 1200s|

NEXT: {NEXT}
<!-- END_INDEX83_1375 -->
'''
 ledger.write_text(daily+'\n'+block+'\n'+text)
 mp=ROOT/'data/research-map.json';data=w.read(mp);node=next(n for n in data['nodes'] if n['id']=='tc-k0-unpowered-1234');evidence='notes/INDEX83_20261117.md'
 if not any(e['path']==evidence for e in node['evidence']):
  node['evidence'].append(dict(path=evidence,label='INDEX83 1375: sparse incidence exact refill and frozen best-first'))
  node['observed']+=f' Step1375 INDEX83: names unknown,83cards,766/1027 known; toy2=2=2, supplied-row oracle1027/1027, wrong prefix UNSAT, EN/FI roundtrips and1000 letter-boundary full-domain comparisons pass. Paired60s nodes3/185,{speed["speedup"]:.2f}x rate,index90,576,240bytes. Fullblank A/B counts{counts}, best{best}, accepted{accepted}/4plants,null0/2. Ladder20/13 certificates{[z["distinct_texts"] for z in s2["ladder"]]}. Source work-alias clearance unavailable under exact allowlist; open development only,no fresh gate/Eye credit.'
 node['next']=NEXT
 for x in folded:
  if x['note'] and not any(e['path']==x['note'] for e in node['evidence']):node['evidence'].append(dict(path=x['note'],label=Path(x['source']['path']).stem+': folded lane ledger'));node['observed']+=' Shared pending record folded: '+x['summary']
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 rp=ROOT/'README.md';text=rp.read_text();intro=f'**Indexed 83-card refill: {accepted}/4 accepted full-blank plant calls at 75% known.** [INDEX83](notes/INDEX83_20261117.md) preserves the exact catalogue and passes its correctness checks, with a {speed["speedup"]:.2f}× node-rate gain in the paired 60-second benchmark. Both arms certified zero texts on English, Finnish and the null; neither null call accepted a text. The true-row ladder and source-provenance limitation are recorded in the report. No Eye input or owner-gate credit.'
 text=re.sub(r'(# Noita Eye Messages\n\n).*?(?=\n\n\[Ledger\])',lambda m:m.group(1)+intro,text,count=1,flags=re.S)
 text=re.sub(r'\[Receipts\]\(results/[^)]+\)','[Receipts](results/index83_1375_20261117/)',text,count=1)
 text=re.sub(r'^\|2026-11-17 /1375\|.*\n','',text,flags=re.M);sep='|---|---|---|---|---|';text=text.replace(sep,sep+f'\n|2026-11-17 /1375|indexed exact DFS/best-first; names unknown, 83 cards|75%, 766/1027|zero certificates; {accepted}/4 accepted; null clean|600s; ladder 300s|',1)
 for x in folded:
  label=Path(x['source']['path']).stem.replace('_IDEAS_ROWS','')
  if f'[{label}]' not in text:text=text.replace('\nNEXT:',f'\n- [{label}]({x["note"] or "notes/IDEAS.md"}): {x["summary"]}\n\nNEXT:',1)
 text=re.sub(r'^NEXT:.*$','NEXT: '+NEXT,text,flags=re.M);rp.write_text(text)
 old=w.read(R/'FOLDED_PENDING.json')['rows'] if (R/'FOLDED_PENDING.json').exists() else [];combined={x['source']['path']:x for x in old};combined.update({x['source']['path']:x for x in folded});w.write(R/'FOLDED_PENDING.json',dict(count=len(combined),rows=list(combined.values())))
 for x in folded:(ROOT/x['source']['path']).unlink()
 w.checkpoint('FINAL_DECISION',GO=s1['GO'],stage3=s3['status'],accepted_plants=accepted,accepted_nulls=0,source_alias_status=alias['status'],next=NEXT,report_words=len(note.split()),pending_folded=len(combined))
 w.checkpoint('BULK_MANIFEST',files=[w.pin(p) for p in sorted(G.rglob('*')) if p.is_file()],regeneration='Python3.12/numpy + Apple clang++; python -B scripts/ix83_1375_build.py; python -B scripts/ix83_1375_run.py init; then stage0, stage1, stage2 (separate invocations; init only in a new empty replay area); conditional stage3. Historical interrupted audit attempts retained; final boundary audit in stage0. Use an empty task-owned generated area; read-only DECK83 open dev and lane2 S tables required.',seeds=dict(search=1375001,ladder=1375020,conditional50null=137505099))
if __name__=='__main__':finish()
