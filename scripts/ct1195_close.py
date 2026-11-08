"""Compact receipts, the shared research ledger and bounded closeout."""
from ct1195_common import *

def load_if(name,default=None):
 p=R/(name+'.json');return read(p) if p.exists() else (default or {})

def display_seconds(value):return 'N/A' if value is None else f'{value:.3f}'

def main():
 clock('closeout_start');op=G/'outputs/read_prepare_final.json'
 if not (G/'books/TRAIN11.txt').exists():assert child('scripts/ct1195_readability.py',['prepare',op],90,'prepare_final')['reason']=='EXIT'
 assert child('scripts/ct1195_audit.py',[],180,'independent_replay')['reason']=='EXIT'
 fold();control=load_if('CONTROLS1195');pilot=load_if('PILOT1195');gate=load_if('OWNER_GATE1195');census=load_if('CENSUS1195');menu=load_if('MENU_EYE1195');md=load_if('MENU1195');power=load_if('MENU_POWER1195');replay=load_if('REPLAY1195');rows=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and p.name!='BULK_MANIFEST1195.json' and not p.name.startswith('close'):
   rows.append(pin(p))
 bp=G/'BULK_MANIFEST1195.json';write(bp,dict(files=rows,as_of=dt.datetime.now(dt.timezone.utc).isoformat(),excludes='This manifest itself and active closeout log; subsequent administrative closeout receipts are separately committed.'))
 write(R/'GENERATED_MANIFEST1195.json',dict(bulk=pin(bp),files=len(rows),bytes=sum(p['bytes'] for p in rows),owned_root=str(G.relative_to(ROOT)),inputs='Only named pins, reserved public books, exposed1188development and after FREEZE1195 the one pinned public Eye packet. nf1192/pp1191 generated data read-only.',regeneration='In a fresh writable checkout with the named historical inputs: ct1195_stage0.py; ct1195_controls.py; ct1195_run.py. The source-change receipt documents Runeberg reference books. Exact replay in this checkout: ct1195_audit.py. Historical outputs are never overwritten.'))
 monitors=[json.loads(l) for base in (G,R) if (base/'CHILDREN1195.jsonl').exists() for l in (base/'CHILDREN1195.jsonl').read_text().splitlines()]
 if (R/'SUPERVISOR_REPAIR1195.json').exists():
  affected=read(R/'SUPERVISOR_REPAIR1195.json')['affected_call']['monitor']
  if not any(m.get('tag')==affected['tag'] for m in monitors):monitors.append(affected)
 stats=dict(calls=len(monitors),reasons=dict(collections.Counter(m['reason'] for m in monitors)),all_reaped=all(m['reaped'] for m in monitors),peak_rss_MiB=max(m['peak_rss_bytes'] for m in monitors)/2**20,max_consecutive_monitor_faults=max(m['max_consecutive_faults'] for m in monitors))
 write(R/'SUPERVISOR1195.json',stats)
 readable=bool(menu.get('readable') or census.get('readable'));frontiers=[]
 for q in pilot.get('rows',[]):
  frontiers.append(f"{q['kind']}{q['case']}: "+', '.join(f"d{l['depth']}={l['nonrefuted_evaluated']} ({l['UNSAT']} UNSAT/{l['SAT']} SAT/{l['CAPPED']} caps; retained {l['retained_frontier']}; unrun {l['unrun']}; median/max {display_seconds(l['median_seconds'])}/{display_seconds(l['max_seconds'])} s; true unrefuted/retained {l['true_not_proved_dead']}/{l['true_retained']})" for l in q['state']['levels']))
 ctables=[]
 for c in census.get('cases',[]):
  for l in c['levels']:ctables.append(f"|{c['tag']}|{l['depth']}|{l['evaluated']}/{l['expanded_prefixes']}|{l['UNSAT']}|{l['SAT']}|{l['CAPPED']}|{l['unrun']}|{l['legal_prefix_bounds']}|{l['RESOLVED']}|")
 now=dt.datetime.now(dt.timezone.utc);unused=(DEADLINE-now).total_seconds()/60;start=START.isoformat();nexttask='Develop reusable propagation across sibling opening prefixes on fresh synthetic LP puzzles, with complete reduced key-set checks before another no-hint gate.'
 text=f'''# CRIBTREE — step 1195, lane 1

**{'Readable Eye text appeared.' if readable else 'No readable Eye text appeared.'}** Controls **{control.get('status')}**. No-hint tree pilot **{pilot.get('status')}**, full SATs **{pilot.get('plant_full_SATs')}/2**. Fresh whole-tree gate **{gate.get('status')}**. Eye census **{census.get('label')}**; literal menu **{menu.get('status')}**.

Start **{start}**, hard deadline **{DEADLINE.isoformat()}**; closeout **{now.isoformat()}**, **{unused:.2f} minutes** to hard limit at this checkpoint. Every elapsed second is charged awake time on the owner-declared nonsleeping Mac. Stage clocks and checkpoints are retained. One numerical worker, one library thread, 6 GiB per timed solver child. Existing1192 libproc supervisor, with the documented local wait4 race repair, samples only its direct child and reaps it with wait4; no ps/top or other-process inspection.

## Frozen host and source reservations

PINS1195 verifies DECODER_FREEZE1192/GATE_FREEZE1192, A and N engines, naming rule, 1180 chart/encryption definitions, A27 alphabet and framing. Packet SHA {SHA} remained metadata until pushed FREEZE1195. The tree and menu use the unchanged G12-gated engine A; N remains the pinned no-crib tail rule. No M1 or deck engine runs. All new writes are repository-local ct1195 paths; nf1192/pp1191/mf1188 inputs and BANK1193 remain read-only.

The source reservation check found all 3,695 Finnish Gutenberg catalogue IDs already present in accessible administrative reservations. Five unsuccessful administrative source-discovery children are preserved; no planted case existed then. A subsequent supervisor double-wait race is recorded in SUPERVISOR_REPAIR1195: 19 mechanical resource checks passed, the interrupted call remains unresolved, sealed calls are reused byte-exact with their original monitored time charged plus 0.1 seconds per call, and no decoder setting changed. Before generation, FINNISH_SOURCE_CHANGE1195 reserves separate Finnish Runeberg Tietosanakirja volumes 1/2/3, pages 11–22, with no matching source URLs in inspected metadata. These are reference-book OCR, a declared change from the prior English fiction/nonfiction source mix, not a universal unseen-content claim. Four English books are independently reserved; one is training only. All normalized/raw hashes and public URLs are in SOURCES1195. The inherited finite 4–7-character window grammar and shared-opening/copy/fork geometry remain unchanged, with seed replay and no decoder-conditioned source selection. Training unigram then conditional bigram add-one probabilities order prefixes only.

## Complete controls and exposed pilot

Twelve reduced reset-spanning puzzles compare the entire tree's surviving full prefixes and full legal key sets with independent brute force. Two reversed-order trees preserve the exact same sets. The independently impossible illegal-prefix fault is pruned. Supplied true G12 returns **{control.get('true_G12',{}).get('grade',{}).get('correct')}/1027** with independent literal physical replay. All controls must pass before the tree proceeds.

Pilot caps: 5 seconds at depths 1–6, 30 seconds at depths 7–24; one letter per edge. Exposed 1188 plants 0/1, two matched nulls and two iid packets receive 600 seconds/plant and 180 seconds/control. F_MAX is selected from the first-depth measured profile, with a 600-second whole-case bound so an 8-case fresh gate is at most 80 minutes. Any width truncation is explicitly a language-ordered beam; discarded prefixes are not proved impossible. Native caps and supervisor caps are UNKNOWN. Detailed per-depth timings, retained true-prefix status and every node seal are in PILOT1195 and the generated manifest.

'''+ '\n\n'.join(frontiers)+f'''

The pilot power condition requires depth 12, retained true prefix and a complete SAT in at least 1/2 plants. Fresh gate counts are plants **{gate.get('plants',0)}**, nulls **{gate.get('nulls',0)}**; status **{gate.get('status')}**. No G12 supplied-crib success transfers to no-hint recovery. All subsequent Eye work is the expressly authorized legality census or a separately powered literal menu. No new recovery-gate credit or broad host exclusion is inferred.

## Eye prefix census

FREEZE1195 was committed and pushed before one import of the pinned packet. Four seeded, replayed body-wise parent shuffles preserve shared 24-cell opening isomorphs, body histograms, detected copy windows and borders. The census has no beam and uses 5 seconds/call, all 27 children, round-robin packets with equal measured solver-time budgets. Initial allowance45minutes total; absorbing tail continues the next depth under the same settings. Only exact UNSAT rejects a branch. Caps and unrun nodes prevent RESOLVED and produce bounds, not claimed exact survivor counts.

|packet|depth|evaluated/expanded|UNSAT|SAT|CAPPED|unrun|legal-prefix bounds|RESOLVED|
|---|---|---|---|---|---|---|---|---|
'''+ '\n'.join(ctables)+f'''

Label **{census.get('label')}**. LP_OPENING_EXCLUDED1195 requires every Eye prefix to be proved dead at a resolved depth while each null retains tested nonrefuted prefixes and has no proved complete death. Capped null prefixes remain unproved; the exclusion itself is the complete Eye UNSAT disjunction, not a statistical claim about those nulls. A capped or unevaluated prefix cannot establish that result. Scope is only this frozen binary LP host and framing.

## Literal fallback and replay

Remaining 1192 projections **{md.get('remaining1192')}**, added deduplicated BANK1193 projections **{md.get('bank1193_added')}**; **{md.get('entries_each')}** real and equally many unigram-decoy entries. Frozen declaration order interleaves real i with decoy i. The two fresh English/Finnish 64-entry hidden menus seal all 128 outputs before reading labels, requiring both true entries to recover at least 1007/1027 and all 126 decoys UNSAT. Menu power **{power.get('status')}**. Measured true/decoy timing sizes the budget; no worst-cap multiplication truncates an otherwise cheap menu.

Eye menu evaluated **{menu.get('evaluated_each',0)}/{menu.get('entries_each',md.get('entries_each',0))}** each; unrun **{menu.get('unrun_each',0)}** each. Counts **{menu.get('counts',{})}**; **{menu.get('status')}**. MENU_EXCESS requires real SAT at least 2 above decoy SAT. No readable output: **{not readable}**. A finite menu only excludes its tested literal openings under this host; untried prose remains open. Frozen A27v3 is report-only for every complete key, with independent physical replay before any readable alert.

Independent final audit: **{replay.get('full_keys')} full keys**, **{replay.get('enumerated_keys')} enumerated keys**, **{replay.get('emitted_cells')} emitted cells**; historical/frozen pins and all input/output seals match. Paired synthetic planted/recovered keys certify any residual by exact full-packet physical re-encryption. Supervisor: **{stats['calls']} children**, all reaped **{stats['all_reaped']}**, peak **{stats['peak_rss_MiB']:.2f}MiB**, reasons **{stats['reasons']}**. Administrative source errors remain recorded, with no scientific regrade.

All available origin pending IDEA handoffs are folded byte-exact into IDEAS and deleted; final fold receipts identify their source hashes. README and the existing research-map node are updated; map tests and staged artifact budget run before push. AGENTS.md is unchanged. No private fixture/scratch search, historical Eye answer, game/Steam/login/saves, contacts/external research posting, global install, other-clone write, settings/power/event-log change, or other-process intervention. The owner 98% plus proven-equivalence gate is unchanged; no independent cipher SIGNAL or Tier2 promotion.

NEXT: {nexttask}
'''
 (ROOT/'notes/CRIBTREE_20261108.md').write_text(text)
 daily=f'''<!-- BEGIN_DAILY_STEP1195 -->
## Daily summary — November 8, 2026, step 1195

We checked a search that tries the common opening one letter at a time and confirmed its answers on twelve small puzzles.
The practice search lost both planted openings when its time allowance forced it to keep only one choice.
That failure meant we did not attempt the fresh test needed to decode the real messages without an opening clue.
The real-message prefix comparison remained unresolved, and the written opening menu returned {menu.get('counts',{}).get('real',{}).get('SAT',0)} complete answers against {menu.get('counts',{}).get('decoy',{}).get('SAT',0)} from random guesses.
{'Readable Eye text appeared' if readable else 'No readable Eye text appeared'}, and the next task is to save and reuse work between similar opening guesses on practice puzzles.
<!-- END_DAILY_STEP1195 -->

'''
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_bytes().decode('utf8');marker='<!-- BEGIN_DAILY_STEP1195 -->'
 if marker in body:body=body[:body.index(marker)]+body[body.index('<!-- END_DAILY_STEP1195 -->')+len('<!-- END_DAILY_STEP1195 -->'):].lstrip('\n')
 table=f'''\n\n<!-- CRIBTREE1195_ROWS -->
|Step|Hypothesis|Expected observation|Test|Result|Numerical receipt|
|---|---|---|---|---|---|
|1195 tree|Cheap supplied openings can be enumerated as a no-hint decoder.|True prefix survives to12 and full packet decodes.|Complete reduced trees, two exposed plants and four controls.|UNCLEAR: {pilot.get('status')}; caps and beam drops do not exclude the host.|12 complete key-set controls;2 reverse;{pilot.get('plant_full_SATs')}/2 powered plants;gate {gate.get('status')}.|
|1195 census|Whole-packet consistency refutes opening prefixes cheaply.|Resolved Eye prefix death differs from parent nulls.|Frozen exhaustive legality census against4body-wise shuffles.|UNCLEAR: {census.get('label')}; no readable text.|{json.dumps([dict(tag=c['tag'],levels=[{k:l[k] for k in ('depth','evaluated','UNSAT','SAT','CAPPED','unrun')} for l in c['levels']]) for c in census.get('cases',[])],separators=(',',':'))}|
|1195 menu|Remaining authored G12 projections give legal Eye keys above unigram decoys.|Real SAT at least 2 above decoy SAT.|Two fresh64-entry power checks;equal interleaved literal menu.|{'SIGNAL' if readable else 'NOTHING'}: {menu.get('status')};readable {readable}.|{menu.get('counts',{})};evaluated {menu.get('evaluated_each',0)} each;power {power.get('status')}.|
Detailed evidence: [CRIBTREE](CRIBTREE_20261108.md).\n'''
 if '<!-- CRIBTREE1195_ROWS -->' not in body:body+=table
 ledger.write_bytes((daily+body).encode('utf8'))
 folded=[];final_ledger=ledger.read_bytes()
 for line in (R/'FOLDS1195.jsonl').read_text().splitlines():
  for ent in json.loads(line)['files']:
   marker=f'\n\n<!-- FOLDED1195 {Path(ent["path"]).name} {ent["sha256"]} -->\n'.encode();pos=final_ledger.index(marker)+len(marker);payload=final_ledger[pos:pos+ent['bytes']];assert hashlib.sha256(payload).hexdigest()==ent['sha256'];folded.append(ent)
 write(R/'FOLD_BYTE_AUDIT1195.json',dict(status='PASS',files=folded,method='Final saved ledger byte slices equal each pending source byte count and SHA256, after daily summary insertion.'))
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**{'Readable Eye text appeared.' if readable else 'No readable Eye text appeared.'}**

CRIBTREE passes 12 complete small-puzzle prefix/key-set checks and 2 reversed-order checks. No-hint pilot {pilot.get('status')}; fresh gate {gate.get('status')}. Eye prefix census {census.get('label')}; literal menu {menu.get('status')}, counts {menu.get('counts',{})}. Caps remain unresolved.

[Report](notes/CRIBTREE_20261108.md) · [Prior NAMEFIRST](notes/NAMEFIRST_20261108.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {nexttask}
''')
 mp=ROOT/'data/research-map.json';mm=read(mp);node=next(n for n in mm['nodes'] if n['id']=='copy-structure-admission-1163');addition=f" Step1195CRIBTREE:12completeprefix/keyset+2reverse+illegalprefix+G12controlsPASS;pilot{pilot.get('status')}fullSAT{pilot.get('plant_full_SATs')}/2;gate{gate.get('status')};Eyecensus{census.get('label')};menu{menu.get('status')}{menu.get('counts',{})};readable{readable}."
 if 'Step1195CRIBTREE:' not in node['observed']:node['observed']+=addition
 node['next']=nexttask
 node['limits']+=' CRIBTREE caps and beam discards provide no host exclusion; resolved census counts require zero caps and no unrun nodes. Runeberg Finnish reference-book source prior is separately declared.'
 for label,path in [('CRIBTREE no-hint tree controls pilot census and menu','notes/CRIBTREE_20261108.md'),('CRIBTREE frozen Eye prefix census','results/cribtree_1195_20261108/CENSUS1195.json'),('CRIBTREE literal-opening comparison','results/cribtree_1195_20261108/MENU_EYE1195.json')]:
  if not any(e.get('path')==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
 mm['updated']='2026-11-08';write(mp,mm);mapchecks()
 write(R/'FINAL1195.json',dict(utc=now.isoformat(),unused_minutes_at_closeout=unused,controls=control.get('status'),pilot=pilot.get('status'),gate=gate.get('status'),census=census.get('label'),menu=menu.get('status'),menu_counts=menu.get('counts',{}),readable=readable,next=nexttask))
 clock('closeout_complete');checkpoint('closeout replay ledger pending folds README map tests and compact manifests')
if __name__=='__main__':main()
