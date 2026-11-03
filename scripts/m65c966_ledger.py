"""Lane1-only handoff fold and existing research-map node maintenance."""
from m65c966_common import *

def main():
 clock('stage5_ledger_before');summary=read(R/'SUMMARY.json');p=ROOT/'notes/IDEAS.md';text=p.read_text();fold=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_text();h=sha(q);marker='step966-fold '+str(q.relative_to(ROOT))+' sha256:'+h
  if marker not in text:text+='\n\n<!-- '+marker+' -->\n'+raw.rstrip()+'\n'
  fold.append(dict(path=str(q.relative_to(ROOT)),sha256=h,original_limits_preserved=True));q.unlink()
 write(R/'LEDGER_FOLD.json',dict(rows=fold,origin_commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),step963_already_integrated='<!-- step963 h3-marathon65 -->'in text,step964_965_pending_present=any('step964_'in r['path']or'step965_'in r['path']for r in fold),scope='Fold every pending IDEAS_ROWS handoff found in lane1 after origin fetch; no live/unpublished artifacts opened. No duplicate963 rows.'))
 tag='<!-- step966 m65-completion-depth -->'
 assert tag not in text,'ALREADY_FOLDED_966'
 daily='''## Daily summary — November 3, 2026 (UTC), step966

We completed five earlier cipher tests using legal decoding alone on fresh artificial messages from new books.
All five passed their recovery tests, but their permitted searches of the Eye messages found no readable text.
Most searches stopped when a symbol appeared for the first time, and matching shuffled messages stopped on the same kind of event almost as often.
A new test based on that pattern rejected only four of sixty-three earlier machines, so it did not justify building another batch.
The next task is to test whether restricted label naming or starting states explain the early stops before trying more machines.
'''
 lines=['|Date / tier / ID|Hypothesis and frozen test|Outcome|Scope|','|---|---|---|---|']
 for r in summary['models']:
  lines.append('|2026-11-03 / Tier1 / 966-'+r['model']+'|Explicit post-pilot legality-only rule;181521paid keys, numeric-smallest legal selection, new2plant/2null pilot then4plant/4null owner gate; exact physical re-encryption and reverse census.|NOTHING / LEGAL_PILOT_RECOVERS2/2; GATE_PASSES4/4 at1027/1027; EYE_EMPTY; depths '+str(r['depths'])+';20-null maxima '+str(r['null_max'])+'.|No body above every20null; original963 pilot result preserved. Fixed English/naming/framing only. [Report](M65_COMPLETION_DEPTH_TARGET_20261103.md).|')
 lines.append('|2026-11-03 / Tier1 / 966-anatomy|Freeze local first-occurrence/return-gap/opening/isomorph event classes; reuse exact depths;4M62 instrumented diagnostic parents and16original nulls, no acceptance change.|UNCLEAR / ANATOMY_SHARED; first occurrence524/612Eye versus2078/2448null deaths; all6campaign strata majorities;0bodies have a majority at one exact position; W3 above4nulls19/68.|Generic class, no Eye-specific flag or cipher SIGNAL.63prior receipt-listed machines versus supplied61, plus5new.4/12replay cap used, all remain empty. Counts dependent; [Report](M65_COMPLETION_DEPTH_TARGET_20261103.md).|')
 lines.append('|2026-11-03 / Tier1 / 966-screen|East-only first14output novelty >=61/70 in>=6/8own-model natural-prose plants; powered against all63runnable prior machines; reversible novelty-positive control.|UNCLEAR / SCREEN_UNINFORMATIVE; failure predicted4/63=6.35% versus required51/63; positive8/8;504synthetic power packets.|Owner stop skips Stage4:0new proposals/gates/Eye runs. West tails excluded from target; no posthoc replacement cutoff. [Report](M65_COMPLETION_DEPTH_TARGET_20261103.md).|')
 lines.append('|2026-11-03 / Tier1 / 966-audit|Independently recount saved gate/Eye grades, seals, inputs, pins, census counts and screen decisions; lane1pending fold and map maintenance.|PASS;165production+165reverse censuses,29950965keys in each direction;5owner gates exact20/20plants;5Eye parents+100nulls empty.|No new Eye census during closeout; no broader-family exclusion, no private fixture, no AGENTSgrowth. [Audit](../results/m65_completion_966_20261103/FINAL_AUDIT.json).|')
 p.write_text(tag+'\n'+daily+'\n## Step966 — Marathon65 completion and early-death target\n\n'+'\n'.join(lines)+'\n\n<!-- /step966 m65-completion-depth -->\n\n'+text)
 (ROOT/'README.md').write_text('''# Noita Eye Messages

**Step966: no readable Eye text appeared.**

The five pilot-stopped Marathon65 machines now pass fresh legality-only gates, each4/4exact, and all five earned Eye runs are empty. The frozen local anatomy is shared with shuffled controls: first-occurrence labels mark524/612Eye deaths and2078/2448null deaths. W3 remains the most frequent deeper body, with dependent four-null comparisons.

The east-derived synthetic design test rejects only4/63runnable prior machines; its positive control passes8/8. That fails the80%power rule, so no new-machine campaign or Eye run is authorized from this screen. The [report](notes/M65_COMPLETION_DEPTH_TARGET_20261103.md), [compact summary](results/m65_completion_966_20261103/SUMMARY.json) and [anatomy table](results/depth_target_966_20261103/ANATOMY_TABLE.md) retain exact limits and the historical61-versus63inventory discrepancy. Pending handoffs are folded into the ledger with their original qualifications.

These are finite named-key and framing results; the broader cipher families remain open. The owner98%plus proven-equivalence recovery gate is unchanged.

[Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: Test paid naming and initial-state priors that broaden early legal support, using fresh synthetic controls before another marathon.
''')
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='small-key-recovery-gate-controls')
 node['observed']+=' Step966 completes the five963pilot-stopped machines under an explicitly changed legality-only rule on fresh books/seeds: MV2,MVA,G28,SG12,MVX all pilot2/2and owner gate4/4exact1027/1027, all matched nulls0legal; five pushed-freeze Eye calls and100Eye-parent nulls are empty. Frozen anatomy over63prior receipt-listed M60–M65machines plus5completions finds first-occurrence deaths524/612Eye versus2078/2448null, majority in6/6campaign strata, no body with a shared majority exact position. Four instrumented M62parent replays agree; no other old Eye search reruns. East-derived14symbol novelty screen rejects4/63prior machines with8/8positive controls: SCREEN_UNINFORMATIVE, so Stage4not run.'
 node['limits']+=' Step966 preserves all original963v3pilot failures and uses a new legally exhaustive numeric-key selection. Six fresh public-prose book IDs are disjoint from inherited M59–M65 inventory; artificial source seams and same-executor procedural sealing remain. Supplied61baseline disagrees with63published M60–M65rows; all63are retained and no independence is claimed. First-occurrence class is generic in nulls and is not a proven cause of exhaustion. W3above four controls19/68is descriptive; none of5new models beats20null maxima. The failed target earns0new-model/gate/Eyecredit; western tails are excluded from design. Owner98%+certified-equivalence gate unchanged.'
 node['next']='Separate paid naming and initial-state support from update-law failure with a fresh synthetic discriminator; qualify its power before another machine batch.'
 for path,label in [('notes/M65_COMPLETION_DEPTH_TARGET_20261103.md','Step966 legality-only completion, generic anatomy, failed design power'),('results/depth_target_966_20261103/ANATOMY_TABLE.md','Frozen per-machine death depths and matched-null comparison')]:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=label))
 mp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n');write(R/'LEDGER_UPDATE.json',dict(rows=len(lines)-2,daily_summary_full_sentences=5,existing_map_node='small-key-recovery-gate-controls',pending_fold=len(fold),AGENTS_unchanged=True));clock('stage5_ledger_checkpoint',pending=len(fold))

def latefold():
 clock('stage5_late_fold_before');p=ROOT/'notes/IDEAS.md';text=p.read_text();receipt=read(R/'LEDGER_FOLD.json');added=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_text();h=sha(q);marker='step966-fold '+str(q.relative_to(ROOT))+' sha256:'+h
  if marker not in text:text+='\n\n<!-- '+marker+' -->\n'+raw.rstrip()+'\n'
  row=dict(path=str(q.relative_to(ROOT)),sha256=h,original_limits_preserved=True);receipt['rows'].append(row);added.append(row);q.unlink()
 p.write_text(text)
 receipt.update(origin_commit=subprocess.check_output(['git','rev-parse','origin/main'],text=True).strip(),step964_965_pending_present=any('step964_'in r['path']or'step965_'in r['path']for r in receipt['rows']),late_fold=True);write(R/'LEDGER_FOLD.json',receipt)
 if any('step964_'in r['path']for r in added):
  p=ROOT/'README.md';text=p.read_text();mark='[Ledger](notes/IDEAS.md), [research map](research-map.html).'
  text=text.replace(mark,'Step964’s [published handoff](notes/B2EYE_JOINTLONG_20261103.md) is folded with its original limits: B2 passes its frozen English gate4/4exact, all five gate nulls are v3-empty, and its single Eye run and four actual-parent nulls have0legal keys. Separate synthetic unknown K/KL pilots remain UNKNOWN after20minutes each; the requested44-hour joint job is synthetic-only and has no gate or Eye credit.\n\n'+mark);p.write_text(text)
  p=ROOT/'data/research-map.json';data=read(p);by={n['id']:n for n in data['nodes']};n=by['short-rule-map-screen'];n['observed']+=' Step966 lane1fold of published964: frozen B2/A27gate4/4exact1027,5/5gate nullsv3-empty; one pushed single Eye run and4actual-parent nulls0legal/0v3. All729partitions and4076397261settings exhausted per search. B2authorization consumed, no rerun.';n['limits']+=' Folded964 scope remains B2/A27/base933/affine/v3 only; no per-body depths or new SIGNAL/Tier2. Separate synthetic cube pilots remain UNKNOWN for K/KL after20minutes each; joint_long_964_20261103 was requested for44hours/2workers after publication and idle-slot check. Its result is not collected here and has0gate/Eyecredit.'
  evidence=dict(path='notes/B2EYE_JOINTLONG_20261103.md',label='Published964 handoff: empty B2 Eye and synthetic-only joint request')
  if not any(e['path']==evidence['path']for e in n['evidence']):n['evidence'].append(evidence)
  p.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n')
 update=read(R/'LEDGER_UPDATE.json');update['pending_fold']=len(receipt['rows']);update['late_fold_rows']=added;write(R/'LEDGER_UPDATE.json',update);clock('stage5_late_fold_checkpoint',pending=len(added))

if __name__=='__main__':latefold()if len(sys.argv)>1 and sys.argv[1]=='latefold'else main()
