print('788_LEDGER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common788 import *
import re
def run():
 checkpoint('ledger_before');facts=read(D/'REPORT_FACTS.json');lab=facts['labels']['pooled'];p=ROOT/'notes/IDEAS.md';old=p.read_text();marker='<!-- arc-parity step788 -->';lines=old.splitlines();previous=lines[:5];assert len(previous)==5
 pending=[];fold=[]
 # This is delivery's explicitly authorized pending-row fold, including any
 #785/786 rows delivered on origin. Their notes/results are never opened.
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  pending.append(dict(path=str(q.relative_to(ROOT)),sha256=filehash(q),bytes=q.stat().st_size));body=re.sub(r'\]\(\.\./([^)]*)\)',r'](\1)',q.read_text().rstrip());fold.extend(['',f'### Administrative fold: {q.name}','',body])
 if marker not in old:
  b={'ARC_SPAN':'spreading the same number of swap sites removed the late-match advantage','FEW_SITES':'the same small number of sites retained the late-match advantage even when spread out','SPAN_PART':'spreading the swap sites kept part of the late-match advantage','SPAN_MIXED':'the effect of spreading the swap sites remains mixed'}.get(lab['B'],'the site-placement comparison remains unresolved')
  c='the independent rebuild retained the statistical pattern'if lab['C']=='REBUILD_HOLDS'else'the independent rebuild did not meet its full confirmation rule'
  summary=['On November 1, the Eye messages are still unreadable.','Fresh artificial texts tested whether confining swaps to a short arc explains the pattern of late matches.',"The requested change to K0 could not be built under its unchanged acceptance rule, so that comparison remains open.",f"In the completed comparisons, {b}, and {c}.",'No real Eye text was read or fitted, and the next proposed task is to determine which small supports the unchanged K0 rule can legally use.']
  z=read(D/'MAIN_COMPACT_TABLES.json')['groups'];numbers='; '.join(f"{a} CMm5={z[a+'/all']['events']['CMm5']['k']}, LATE5={z[a+'/all']['events']['LATE5']['k']}"for a in ['I_ARC','I_ARC_RB','I_SCAT','I_SB3L','K0_F1L','K0_FSL'])
  section=[marker,'## Step788 — arc parity, rebuild and equal-size scattered support','','|Date / Tier / ID|Hypothesis and frozen test|Result and scope|','|---|---|---|',f"|2026-11-01 /Tier1 /788-K0|Give K0 the same14/13-site dial without changing its frame, guard, swaps or RA12 rejection.|NOT_BUILT on both texts; first EN/FI keys hit100000 rejection cap at letter1/2. An unmoved read preimage forces rejection on every proposal.21/20 also fails. No lawful-cohort conditioning or rescue. [Report](ARC_PARITY_20261101.md).|",f"|2026-11-01 /Tier1 /788-FRESH|Fresh4096 paired blocks per built primary,1024 own nulls; arc/rebuild/scattered/anywhere on common SB3L, K0 on each own text.|UNCLEAR conditional: {lab}; {numbers}. Full intervals, exact pairs, language splits and report-only cells in the report. No unknown readable text, Eye fit, key bits or recovery credit.|",f"|2026-11-01 /Tier1 /788-REBUILD|Independent encoder/decoder written before reading787’s branch; supplied-key replay and fresh law comparison.|32/32 saved packets byte-identical;256 fresh key-law checks and128 full-size keys per built new law pass. Owner words short: none. Frozen Part C={lab['C']}; only lead review applies ranking changes.|",'|2026-11-01 /Tier1 /788-MOVED|4096 uniform-letter draws per built law, spacings1/2/4/8, book strata fixed first; no Eye fitting.|DESCRIPTIVE: after16 differing letters at spacing1, moved sites arc52.09, scattered80.87, anywhere81.49, K081.26; advantage shrinks with spacing. Moved size alone does not explain source-conditioned tied returns. K0A cannot supply lawful draws.|']
  for v in read(D/'UNBUILT_IDEAS.json')['ranked']:section.append(f"|2026-11-01 /Tier1 /788-U{v['rank']}|{v['idea']}|UNBUILT; {v['minutes']}min; subjective plausibility{v['subjective_plausibility']}; cheapness×plausibility{v['cheapness_times_plausibility']};0 empirical credit.|")
  p.write_text('\n'.join(summary)+'\n\n'+'\n'.join(section)+'\n'+('\n'.join(fold)+'\n'if fold else'')+'\n'+'\n'.join(lines[5:]).lstrip()+'\n')
 else:
  if fold:p.write_text(old.rstrip()+'\n\n## Step788 additional delivery handoffs\n'+'\n'.join(fold)+'\n')
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):q.unlink()
 prior=read(D/'PENDING_FOLD.json')if(D/'PENDING_FOLD.json').exists()else dict(files=[],previous_summary=previous)
 prior['files'].extend(pending);prior.update(deleted_only_after_fold=True);prior['785_786_read_scope']='Only pending rows at delivery; no notes/results accessed';write(D/'PENDING_FOLD.json',prior)
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='k0-source-side-lateness')
 if 'Step788 arc parity'not in node['observed']:
  node['observed']+=f" Step788 arc parity: labels {lab}; six built primaries4096, two own nulls1024, six report-only1024. K0A14/13 and21/20 NOT_BUILT: unchanged RA12 cap with forced unmoved-preimage witnesses; no legal-key selection. Rebuild32 saved packets byte-identical,128-key legality and256-key law checks; no Eye fit or unknown readable text."
  node['limits']+=' Step788 remains conditional on posthoc map/site plaintext equalities, text/card/BACK/target-bin and inherited support sizes. Reduced uniform moved-set simulations support overlap qualitatively but do not predict book-conditioned tied returns. No key bits, recovery credit or Eye-run authorization; ranking changes require lead review.'
 node['next']=facts['next']
 for path,labeltext in [('notes/ARC_PARITY_20261101.md','Step788 arc/scattered parity, failed K0 dial and independent rebuild'),('results/arc_parity_20261101/FINAL_LABEL.json','Frozen three-part first-match labels'),('results/arc_parity_20261101/K0A_CAP_WITNESSES.json','Structural proof of unchanged RA12 cap'),('results/arc_parity_20261101/VALIDATION.json','Full physical/source/null/recount and empty replay')]:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=labeltext))
 mp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n');checkpoint('ledger_complete',pending_files=len(pending),map_node=node['id'])
if __name__=='__main__':run()
