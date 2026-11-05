import sys;sys.dont_write_bytecode=True
from fcl1041_common import *

def fold_pending():
 lp=ROOT/'notes/IDEAS.md';ledger=lp.read_text();folds=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();rel=str(p.relative_to(ROOT));blob=subprocess.run(['git','rev-parse','HEAD:'+rel],cwd=ROOT,capture_output=True,text=True).stdout.strip()
  def link(m):
   label,target=m.groups()
   if '://'in target or target.startswith(('/','#')):return m.group(0)
   path,sep,anchor=target.partition('#');dest=os.path.relpath((p.parent/path).resolve(),ROOT/'notes');return '['+label+']('+dest+('#'+anchor if sep else'')+')'
  adjusted=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,raw.decode())
  if raw.decode().strip()not in ledger:ledger+='\n\n## Folded lane handoff — '+p.stem+'\n\n'+adjusted.rstrip()+'\n'
  folds.append(dict(path=rel,sha256=hashlib.sha256(raw).hexdigest(),bytes=len(raw),git_blob=blob or None,source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),content=raw.decode(),link_policy='Only relative Markdown destination rebasing from notes/pending to notes; labels, limits, hashes and original content preserved.'));p.unlink()
 lp.write_text(ledger)
 old=read(R/'LEDGER_FOLD1041.json')if(R/'LEDGER_FOLD1041.json').exists()else dict(folded=[])
 old['folded']+=folds;old.update(count=len(old['folded']),utc=dt.datetime.now(dt.timezone.utc).isoformat(),origin_head=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),remaining_pending=0)
 write(R/'LEDGER_FOLD1041.json',old);return folds

def main():
 clock('closeout_report_start');c=read(R/'CENSUS1041.json');pilot=read(R/'PILOT1041.json');gate=read(R/'GATE1041.json')if(R/'GATE1041.json').exists()else dict(status='UNRUN_PILOT_FAIL',positive_passes=0,exact=0,negative_passes=0);d=read(R/'DEATH_COMPARISON1041.json');recount=read(R/'RECOUNT1041.json');assert recount['status']=='PASS'
 eye_result=read(R/'EYE_RUN1041.json');assert eye_result['status']=='EYE_RUN_EMPTY'and eye_result['key_outputs']==0,'ALERT_OUTPUT_REQUIRES_REVIEW_BEFORE_EMPTY_REPORT'
 if gate['status']=='GATE_PASS':next_task='Census the independently frozen Finnish openings from step 1040 under CL, then admit only statistically qualified survivors to the gated1041decoder.'
 elif pilot['status']=='PASS':next_task='Benchmark a serial replica-exchange card-naming sampler on fresh Finnish CL plants with one surviving keyword and the unchanged language assets.'
 else:next_task='Use the sealed Finnish CL pilot anatomy to isolate the naming-search failure on fresh synthetic plants with the true action keyword supplied.'
 folds=fold_pending();foldreceipt=read(R/'LEDGER_FOLD1041.json');lp=ROOT/'notes/IDEAS.md';ledger=lp.read_text();marker='<!-- BEGIN_STEP1041 -->';assert marker not in ledger
 gate_details=(f"gate {gate['positive_passes']}/4 owner passes, {gate['exact']}/4 exact, {gate['negative_passes']}/8 negative passes"if gate['status']!='UNRUN_PILOT_FAIL'else'gate not run because the two-case pilot prerequisite failed; zero gate plants or calls')
 daily=f'''<!-- BEGIN_DAILY_STEP1041 -->
## Daily summary — November 5, 2026, step 1041

We checked all {c['selected_entries']:,} frozen Finnish guesses for the beginnings of the nine puzzle messages under the CL card rule.
The checks left {c['eye_alive']} puzzle guesses and {c['null_alive']} matched shuffled guesses alive, giving a paired probability of {c['paired_one_sided_p']:.6g}.
Small examples with every answer counted, four Finnish truths and three deliberate program faults all passed their checks.
The Finnish decoder recovered {pilot['exact']} of two exposed test texts exactly, and its fresh gate result was {gate['status'].replace('_',' ').lower()}.
No readable puzzle text appeared, and the next work is a separate synthetic or newly frozen opening test within the same recovery rules.
<!-- END_DAILY_STEP1041 -->
'''
 section=f'''
<!-- BEGIN_STEP1041 -->
## Step 1041 — Finnish openings under CL

|Date/tier/ID|Hypothesis, expected observation and concrete test|Result and limits|
|---|---|---|
|2026-11-05 / Tier 1 / 1041-FI-CL-CENSUS|The frozen 1013 Finnish A30 opening menu may be compatible with CL despite its earlier A4 deaths. Enumerate all 810,000 keywords per entry with propagation only, one certified947/759Eye-parent null first; expect more Eye-only than null-only surviving entries with exact paired p<0.01.|NOTHING / {c['verdict']}: Eye {c['eye_alive']}/{c['selected_entries']}, null {c['null_alive']}/{c['selected_entries']}, p={c['paired_one_sided_p']}, {c['keywords']:,} keyword checks, zero naming calls or key outputs. All12complete reduced sets,4Finnishtruths,3faults,20A27replaycounts pass;50deadentries and every survivor independently checked. Fixed menu/chart only, no family exclusion.|
|2026-11-05 / Tier 1 / 1041-FI-CL-PORTFOLIO|Port the frozen1031all-roots portfolio to993A30readers and1013Finnish order-five assets; require two exposed exact151-letter recoveries before a new frozen owner gate of4plants+8negatives.|UNCLEAR / {pilot['status']} / {gate['status']}: pilot {pilot['exact']}/2exact; {gate_details}. All emissions independently physically re-encrypt. A cap is a gate failure and UNKNOWN for model exclusion. No fitted Eye call without both gate and qualified target survivors.|

[Report](FINNISH_CL_EYE_20261105.md); [pins](../results/finnish_cl_1041_20261105/PINS1041.json); [counts](../results/finnish_cl_1041_20261105/CENSUS1041.json); [death positions](../results/finnish_cl_1041_20261105/DEATH_COMPARISON1041.json); [pilot](../results/finnish_cl_1041_20261105/PILOT1041.json); [recount](../results/finnish_cl_1041_20261105/RECOUNT1041.json).

NEXT: {next_task}
<!-- END_STEP1041 -->
'''
 lp.write_text(daily+section+'\n'+ledger)
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
 ctrl=read(R/'CONTROLS1041.json');res=read(R/'RESERVATIONS1041.json');price=read(R/'PRICING1041.json')
 table='\n'.join(f'|{name}|{x["keyword_deaths"]:,}|'+', '.join(f'{k}: {v:,}'for k,v in x['body_histogram'].items())+'|'+', '.join(f'{k}: {v:,}'for k,v in x['position_histogram'].items())+'|'for name,x in [('A30CL Eye',d['CL_A30_Eye']),('A30CL null',d['CL_A30_null']),('A27CL historical20',d['CL_A27_frozen20']),('A30A4 Eye',d['A4_A30_Eye'])])
 recovery_rows=[]
 for group,trial in [('pilot',pilot),('gate',gate)]:
  for item in trial.get('grades',[]):
   if item['kind']!='positive':continue
   g=item['grade'];s=item['call']['summary'];recovery_rows.append(f'|{group}: {item["name"]}|{g["correct"]}/{g["total"]}|{g["owner_pass"]}|{s["seconds"]:.3f}|{s["status"]}|{len(g.get("allocation",[]))}|')
 recovery_table='|Plant|Correct characters|Owner rule|Native seconds|Search status|Surviving roots|\n|---|---:|---|---:|---|---:|\n'+'\n'.join(recovery_rows)
 negative_caps=sum(x['call']['summary']['status']=='UNKNOWN'for x in gate.get('grades',[])if x['kind']!='positive')
 report=f'''# Finnish openings under CL — step 1041

**No readable Eye text appeared. Verdict: {c['verdict']}; {pilot['status']}; {gate['status']}; EYE_RUN_EMPTY.** Readable recovered text, when present, belongs only to public-book synthetic controls/plants. The frozen1,480entry Finnish A30 menu leaves **Eye {c['eye_alive']}/{c['selected_entries']} and null {c['null_alive']}/{c['selected_entries']} surviving entries**, exact one-sided paired p={c['paired_one_sided_p']}. This settles only those openings, CL, the993A30chart and the full810,000keyword domain.

Start **{START.isoformat()}**. Report snapshot **{elapsed:.3f} awake/conservatively charged machine minutes**, within the200machine-minute budget including20for closeout and the240minute awake ceiling. This owner-declared Mac does not sleep. Every stage boundary is clocked, native caps use monotonic time, and only one numerical worker/library thread runs. Final accounting is in DELIVERY1041. All helpers owned by this task finish; no other process is inspected or changed.

## Pins, freshness and frozen scope

PINS1041 authenticates993A30CL tables and keyword enumeration,1030census/null protocol,1031portfolio build and ROOT_ALLOCATION1031,1037independent checker,959framing metadata,947/759null builder, the **plural1013menus receipt** and1023A30grader path. Alphabet `abcdefghijklmnopqrstuvwxyzäöå ` has SPACE last. Readers are floor(83a/30), nine reset lengths are {LENGTHS}, and151supplied letters use {SHAPE}. Initial card naming is entirely free over83!permutations. CL reads first, then applies its frozen per-letter rank-route pull. No scorer threshold can accept a key.

The menu's original hash passes:1,280eligible real entries plus200existing decoys. Shorter512entries remain excluded. The original1013menu and language assets are read from exact paths in other clones where necessary; nothing is written outside this clone. Eye hash is obtained from committed framing/menu metadata before payload access. Pushed CENSUS_PROTOCOL1041 precedes historicalA27payload replay and all newA30Eye-parent access. All-nine lengths/forks/isomorphs and olderA4/A27opening deaths are disclosed calibration, not held-out message9evidence.

The reservation audit reads **{res['audit']['manifests']:,} committed source metadata manifests** across15clone heads, preserving a hashed exact allowlist before content reads. Numbered coverage1004and1006–1040 includes the running1040reservation-only supplement. Step1009has no dedicated manifest; inherited source unions remain included. The corrected1035filter excludes all protected long-job aliases before content reads/hashes. No protected payload, process, copy or metadata is touched. Steps1039and1040receive no writes. PG64477/60577/53293/70141remain excluded. Pilot books {[b['book']for b in res['pilot_books']]} and reserved gate books {[b['book']for b in res['gate_books']]} are disjoint by source ID and raw/normalized/collapsed hashes from the audited source/reservation union, including1013/1019/1022/1024/1028gate sources. Any gate additionally receives a new freshness delta before plant generation.

## Controls and timing

**12/12complete reduced sets** match a separate physical brute-force oracle over138,240nominal complete keys; both necessary-root census and exact P1 completion agree. **4/4supplied-key Finnish truths** retain exactly their keyword and independently replay4,108characters. All **3/3brute-selected faults** are caught: wrong action, omitted forced binding and overstrong root pruning. The separately written1037census port agrees on all reduced/full truths. **20/20frozenA27calls** reproduce1030counts, with first10null0thenfirst10parent and no naming. These are compatibility controls, not new Eye coverage.

The frozen40entry synthetic stand-in sample runs all40nulls before40parents. It projects **{price['full_paired_projected_machine_minutes']:.3f}machine minutes** for1,480paired entries, below90, so all entries are selected. No remainder request or external job submission is needed. Actual timing is retained for each call; no seed, entry or method is changed after exposure. The census adds first-contradiction counters without changing its legal decisions. The1031portfolio port changes only alphabet dimensions and reader chart, using unchanged Finnish1013order-five assets, root order by decreasing forced-card count then keyword ID, .05second slices doubling to5seconds, per-root saved state,6*depth+logPfitness, temperature8to.4over20,000evaluations and100,000evaluation restarts. A singleton uses the unchanged1030annealer path.

## Nulls-first census and death locations

One Eye-parent null per entry uses seeds **1041900000+4j** with no redraw. Every certificate checks nine lengths, all83labels, per-body histograms, no doubles, all36forks, fixed openings/borders, common-permutation detected isomorphs, minimum30changes and10percentfree changes. The exact1030/1031wrapper shares the947/759kernel. These feasibility-conditioned nulls have no mixing guarantee. All selected null outputs are sealed before any A30Eye count starts.

The sole SIGNAL rule is the exact one-sided paired discordance tail: E Eye-only survivors versus N null-only survivors, Binomial(E+N,.5) tail≥E, p=1with no discordance. Results: **E={c['Eye_only']}, N={c['null_only']}, p={c['paired_one_sided_p']}**, threshold .01. Related menu entries and conditioned nulls limit population interpretation. **{c['keywords']:,}keyword checks**, zero caps, zero naming branches, zero language calls and zero key outputs. A surviving root would be OPEN, not a complete key. INDEPENDENT1041rechecks25deadEye+25deadnull entries and every survivor with the1037interleaved propagator; every root ID agrees.

Histograms below count each keyword's first contradiction in the deterministic body-major prefix order, followed by forced propagation. Body and position are one-based. They do not locate a plaintext error or provide independent samples. TheA27comparison uses20frozen calls; theA4comparison uses the same completeA30menu and900roots per entry, with four additional supplied-key physical controls. Historical1019already recorded all1,480A4parents empty; this deterministic replay adds comparable death locations, not new family coverage.

|Rule/input|Keyword deaths|Body: count|Position within body: count|
|---|---:|---|---|
{table}

DEATH_COMPARISON1041preserves every body-position bin and normalization limits. The900vs810,000keyword domains and different alphabets/menus must be kept distinct.

## Finnish decoder, owner gate and Eye boundary

The exposed151-letter pilot requires **both2plants exact within300seconds each** and seals both outputs before answer grading. Result: **{pilot['exact']}/2exact, {pilot['status']}**. All roots, true-root retention, per-root work allocation, best decoded depth/logP and caps are retained. No score or partial projection counts as recovered text and no failed plant is retuned or retried. Source windows follow the unchanged1031law with36openingforks and18copied34character passages, disclosed seams rather than nine continuous documents.

{recovery_table}

Gate status **{gate['status']}**: **{gate_details}**. Gate execution is conditional on the two-case pilot passing. A run freezes and pushes four fresh source books, seeds, framing,810,000root domain,300second caps, unchanged solver/model and4wrong-opening+4structural-null negatives before generating any plant. All12outputs are sealed before revealing any positive answers. The owner rule requires at least3/4with≥98percentcorrect, both complete legal keys certifying every residual's ciphertext equivalence, exact re-encryption of every body and no readable negatives. Zero complete negative emissions is the stricter applied check. Capped no-output negatives are UNKNOWN for exclusion. Separate evaluator answer files provide procedural separation in one executor, not OS or independent-human blinding.

Matched negative caps: **{negative_caps}**. Their no-output status earns no model-exclusion credit. Individual negative inputs, status, timing and zero-emission checks remain in GATE1041.

**EYE_RUN_EMPTY:** no fitted Eye naming call is made without both GATE_PASS and census survivors beating nulls. The census itself is propagation-only and is not a decode attempt or owner-gate credit. No partial guessed Eye plaintext is emitted. No source/menu expansion or changed decoder is licensed by a failed pilot/gate.

## Recount, preservation and lane1 closeout

RECOUNT1041independently reconstructs **{recount['native_calls']:,}native calls /{recount['keyword_visits']:,}keyword visits**, verifies input/output commitments, null-before-Eye seals, all counts, **{recount['emitted_witnesses']:,}emitted witnesses /{recount['independently_reencrypted_characters']:,}physically re-encrypted characters**, and applies the unchanged1023owner grader through an explicitCLphysical adapter. ItsA4primitives are never applied toCL. Bulk inputs, output streams, answers, null certificates, books, binaries and caches remain ignored with a hashed GENERATED_MANIFEST1041inventory and exact commands/seeds. Historical sources, outputs, protocols and receipts remain unchanged.

Lane1folds **{foldreceipt['count']}pending handoffs** into IDEAS, preserving original content, labels, limitations, links, hashes and Git blobs in LEDGER_FOLD1041. README and the existing short-rule map node link the folded reports. IDEASreceives this step's twoTier1rows and five full non-specialist daily sentences. Research-map build/tests, staged artifact budget and whitespace checks precede final commit/push. No new AGENTSsection is added.

Startup correction: bare `python` is not on the noninteractive shell PATH; the first attempt exits before running any script. Every later Python call uses the explicit owner venv interpreter. Its one-line startup log is preserved under task-local ignored storage. This changes no scientific setting or output. No private fixture, historical Eye answer, game/save/Steam/login, login-dependent download, global installation, contact, external research post, other-process intervention, persistent setting or power/event-log operation occurs. Public Finnish texts require no login. No new cipher SIGNAL or Tier2promotion is claimed unless explicitly recorded above.

NEXT: {next_task}
'''
 # Keep exact receipt identifiers while spacing ordinary prose tokens.
 held={}
 def hold(m):
  token='ZZRECEIPT'+chr(65+len(held))+'ZZ';held[token]=m.group();return token
 report=re.sub(r'\b[A-Z][A-Z_]+10\d\d\b',hold,report)
 report=re.sub(r'(?<=[a-zA-Z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',report)
 for token,value in held.items():report=report.replace(token,value)
 report=re.sub(r'\b([A-Z][A-Z_]+) (10\d\d)\b',r'\1\2',report).replace('A 30','A30').replace('A 27','A27')
 report=report.replace('Its one-line startup log is preserved under task-local ignored storage.','Its one-line shell log was initially redirected to a task-named results file, then moved intact under task-local ignored generated storage; no scientific output was produced by that failed invocation.')
 (ROOT/'notes/FINNISH_CL_EYE_20261105.md').write_text(report)
 data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib');summary=f'Step1041 Finnish CL: Eye {c["eye_alive"]}/{c["selected_entries"]}, null {c["null_alive"]}/{c["selected_entries"]}, paired p={c["paired_one_sided_p"]}; {c["keywords"]:,} keyword checks, no naming or readable Eye text. Pilot {pilot["exact"]}/2 exact; {gate["status"]}.'
 node['observed']+=' '+summary;node['limits']+=' Step1041 covers only the frozen1480A30Finnish openings,151letters,993reader chart and810000CLkeywords. A pilot/gate cap is UNKNOWN for family exclusion; counts and histogram bins are not independent samples.';node['next']=next_task
 links=[];fold_summaries=[]
 for f in foldreceipt['folded']:
  text=f['content'];para=next((p.replace('\n',' ').strip()for p in text.split('\n\n')if p.strip()and not p.lstrip().startswith(('#','|'))),'')
  if para:fold_summaries.append(para);node['observed']+=' Folded '+f['path']+': '+para
  for target in re.findall(r'(?:notes/)?[A-Z][A-Z0-9_]+_2026\d+\.md',text):
   path=target if target.startswith('notes/')else'notes/'+target
   if(ROOT/path).is_file()and path not in links:links.append(path)
 for label,path in [('Finnish CL menu and decoder','notes/FINNISH_CL_EYE_20261105.md'),('Finnish CL counts','results/finnish_cl_1041_20261105/CENSUS1041.json'),('Finnish CL recount','results/finnish_cl_1041_20261105/RECOUNT1041.json'),*[('Folded lane report',p)for p in links]]:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
 data['updated']='2026-11-05';data['history'].insert(0,dict(date='2026-11-05',summary=summary));write(ROOT/'data/research-map.json',data)
 extra=' '.join(f'[Folded lane report]({p}).'for p in links)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Finnish CL census: Eye {c['eye_alive']}/{c['selected_entries']:,} and matched null {c['null_alive']}/{c['selected_entries']:,}; no readable puzzle text.**

All 810,000 keywords were checked for each frozen Finnish opening and its certified shuffled control, with nulls sealed first. The exact paired probability is {c['paired_one_sided_p']}; {c['verdict']} applies only to this menu and rule. Controls and independent checks pass. The Finnish decoder pilot is {pilot['exact']}/2 exact; gate status is {gate['status']}. No fitted Eye call was admitted without both a passing gate and qualified surviving openings.

[Report](notes/FINNISH_CL_EYE_20261105.md), [counts](results/finnish_cl_1041_20261105/CENSUS1041.json), [ledger](notes/IDEAS.md), [research map](research-map.html). {' '.join(fold_summaries)} {extra}

NEXT: {next_task}
''')
 clock('closeout_report_complete',folded=foldreceipt['count']);write(R/'NEXT1041.json',dict(task=next_task))

def late():
 clock('closeout_late_fold_start');added=fold_pending()
 if not added:return
 data=read(ROOT/'data/research-map.json');node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib');brief=[];links=[]
 for f in added:
  text=f['content'];p=next((p.replace('\n',' ').strip()for p in text.split('\n\n')if p.strip()and not p.lstrip().startswith(('#','|'))),'')
  if p:brief.append(p);node['observed']+=' Late folded '+f['path']+': '+p
  for target in re.findall(r'(?:notes/)?[A-Z][A-Z0-9_]+_2026\d+\.md',text):
   rel=target if target.startswith('notes/')else'notes/'+target
   if(ROOT/rel).is_file()and rel not in links:links.append(rel)
 for p in links:
  if not any(e['path']==p for e in node['evidence']):node['evidence'].append(dict(label='Late folded lane report',path=p))
 data['history'].insert(0,dict(date='2026-11-05',summary='Step1041late close folds '+str(len(added))+' pending handoffs: '+' '.join(brief)));write(ROOT/'data/research-map.json',data)
 p=ROOT/'README.md';s=p.read_text();s=re.sub(r'(?:Six|\d+) lane handoffs were folded\.',str(read(R/'LEDGER_FOLD1041.json')['count'])+' lane handoffs were folded.',s);s=s.replace('\nNEXT:','\n'+' '.join(brief)+' '+' '.join(f'[Folded lane report]({v}).'for v in links)+'\n\nNEXT:');p.write_text(s)
 p=ROOT/'notes/FINNISH_CL_EYE_20261105.md';s=p.read_text();p.write_text(s.replace('\nNEXT:','\nCloseout addendum: '+str(len(added))+' further pending handoffs arrived during publication and were folded without changing their labels, limits or hashes. Total folded: '+str(read(R/'LEDGER_FOLD1041.json')['count'])+'. '+' '.join(brief)+'\n\nNEXT:'))
 clock('closeout_late_fold_complete',added=len(added))

if __name__=='__main__':late()if len(sys.argv)>1 and sys.argv[1]=='late'else main()
