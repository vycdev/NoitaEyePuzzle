"""Lane1 administrative fold and current brief; no scientific input changes."""
from common import *
import re
FORBIDDEN={256,275,288,289,290}
def main():
 clock('Closeout before final ledger fold')
 p=ROOT/'notes/IDEAS.md';old=p.read_text();folds=[];deferred=[];blocks=[]
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  m=re.match(r'step(\d+)_',q.name)
  if m and int(m[1]) in FORBIDDEN:deferred.append(dict(path=str(q.relative_to(ROOT)),reason='Explicit running-step path prohibition; not read, hashed or modified.'));continue
  raw=q.read_bytes();sha=hashlib.sha256(raw).hexdigest();marker='step295-fold sha256:'+sha
  if marker not in old:
   body=raw.decode().replace('](../../results/','](../results/').replace('](../notes/','](')
   blocks.append('<!-- '+marker+' path:'+str(q.relative_to(ROOT))+' -->\n\n'+body+'\n\n<!-- /step295-fold -->\n')
  folds.append(dict(path=str(q.relative_to(ROOT)),sha256=sha,already_integrated=marker in old,table_rows=sum(s.startswith('|') for s in raw.decode().splitlines())));q.unlink()
 save('LEDGER_CLOSEOUT_FOLD.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),folded=folds,deferred=deferred,linked_science_not_read=True))
 scr=read('SCREEN.json');pil=read('PILOT.json');cat=read('CATALOG.json');lines=[]
 for a in cat['ideas']:
  id=a['id'];c=scr['cells'][id];f='/'.join(map(str,floorhits(c)));extra=''
  if id in pil.get('tests',{}):
   t=pil['tests'][id];extra=f"; pilot32 {t['positive']}/{t['negative']}/{t['ties']},Holm p={t['Holm_p']:.12g}, {pil['verdict'][id]}"
  result='UNCLEAR for cipher identity; synthetic '+('CANDIDATE' if id=='LF4' else 'PARTIAL' if id=='DS8' else 'SCREEN ONLY')
  lines.append('|2026-10-29 /Tier1 /IM19-'+id+'|'+a['definition']+'|Retain all six floors and lower E8 versus identical TC8 K0; long returns remain an additional target.|Exact conditional toy;16 fresh matched groups plus block nulls'+(';32-pair pilot' if id in pil.get('tests',{}) else '; not advanced to pilot')+'|'+result+f"; screen E8 {c['E8']['median']:.9f}; hits {f};0/16 thirteen-runs;0/16 mask"+extra+'|'+a['nearest_closed_row']+'|')
 summary='On October 29, 2026, we tested twelve ways for a temporary message reader to forget its history while keeping a persistent deck.\nThe comparison with a matching deck did not establish the previous sparse chart’s advantage.\nA new reader rule called LF4 kept the required repeated patterns and lowered early returns in twenty-nine of thirty-two fresh paired tests.\nNo tested rule produced the needed thirteen-symbol return or its full equality pattern, and no readable Eye text appeared.\nIndependent checks and a complete replay agreed, and the next useful step is an independent LF4 long-return census on fresh synthetic messages.\n\n'
 new='## Marathon19 covariant forgetting — October29,2026\n\n12 ideas /7 scoped new /12 toy survivors; synthetic verdict **CANDIDATE** for LF4, no cipher SIGNAL or recovery credit. [Report](MARATHON19_COVARIANT_FORGETTING_20261029.md).\n\n|Date /tier /id|Hypothesis|Expected|Test|Result /numbers|Nearest closed row / overlap|\n|---|---|---|---|---|---|\n'+'\n'.join(lines)+'\n\n'
 new+='|2026-10-29 /Tier1 /IM19-confound|Sparse chart improvement is separable from changing TC16 to TC8.|Lower E8 relative to TC8 K0.|16 fresh shared groups; exact paired median intervals, no new significance test.|NOTHING established; medians TB3 .380358/K0 .383548/K1W8 .458896/K2W8 .390886; both chart intervals include0.|Historical283 unchanged; its unmatched contrast cannot attribute the drop.|\n'
 new+='|2026-10-29 /Tier1 /IM19-exact|Plaintext-side registers preserve label covariance after alignment and can forget forks.|Conditional isomorph retention plus rising late return occupancy.|Every label permutation at declared N5/N7 toy states; exact common-input DP; separate inverse-location enumeration.|NOTHING for cipher inference /PASS333,120 covariance checks,0 mismatches;12/12 rising-return witnesses;49,152 independent paired suffix cases.|198 conditional symmetry;281 UPDATED tuple model does not imply this Latin model’s equality mask.|\n'
 new+='|2026-10-29 /Tier1 /IM19-power-replay|A planted late count shift is measurable with actual n32 tie floors.|Power lower95≥.8 and Holm floor<.01.|2048 balanced whole-group plants;32 fresh calibration; closed output seals; full regeneration.|NOTHING for cipher inference /PASS2048/2048,lower95 .998538; actual Holm2 floor4.65661e-10; all896 packet bytes/scores/decisions replay exactly.|Strongly paired measurement fixture, not mechanism-noise power or key recovery.|\n\n'
 new+=f"Closeout folded {len(folds)} eligible handoffs and deferred {len(deferred)} explicitly forbidden running-step paths without reading their contents. [Fold receipt](../results/marathon19_covariant_forgetting_20261029/LEDGER_CLOSEOUT_FOLD.json).\n\n"+'\n'.join(blocks)+'\n'
 p.write_text(summary+new+'## Previous ledger entries (preserved)\n\n'+old)
 (ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no readable Eye text or key recovered.** [Marathon19](notes/MARATHON19_COVARIANT_FORGETTING_20261029.md) tested twelve read-side forgetting mechanisms on synthetic public-book messages. LF4 kept all six structure floors and lowered E8 in29/32 fresh matched pairs versus the same TC8 deck (Holm p=.000002556), earning the task’s synthetic CANDIDATE verdict.

LF4’s E8 median was.19821 versus K0’s.46625 and the Eye reference.227. No tested arm made the required13-run or complete equality template, and the earlier sparse-chart advantage was not established after checking its baseline confound. These results provide no Eye fit, cipher solution or recovery-gate credit.

All896 packet bytes, scores and decisions replayed exactly. [Ledger](notes/IDEAS.md), [research map](research-map.html) and the [98% plus certified-equivalence gate](AGENTS.md) preserve the full limits. Running-step handoffs explicitly prohibited by this task remain untouched; other eligible handoffs are folded with receipts.

Build the map with `python scripts/build_research_map.py` and check it with `node tests/test_research_map.cjs`.
''')
 p=ROOT/'data/research-map.json';d=json.loads(p.read_text());n=next(n for n in d['nodes'] if n['id']=='idea-marathon-five-passage-groupoid')
 n['observed']+=' Step295 Marathon19: LF4 synthetic paired-E8 CANDIDATE,29/32 decreases,Holm p=.000002556; E8 .19821 vs identical-core K0 .46625; all six floors at4/32; no13-run/mask. Twelve ideas/seven new; all12 toy survivors. Stage1 sparse-chart lever not established.'
 n['limits']+=' Step295 is synthetic only: no readable Eye text, fitted key, recovery credit or cipher SIGNAL. Conditional read-register covariance is not full-deck merger. The13-run remains absent; the historical283 core/chart confound is not retroactively regraded.'
 n['next']='Independently replicate LF4 in a fresh synthetic long-return census against matched K0, retaining six floors and measuring the13-run deficit.'
 n['evidence'] += [dict(path='notes/MARATHON19_COVARIANT_FORGETTING_20261029.md',label='Step295 Marathon19: LF4 synthetic paired E8 CANDIDATE; long-return target unmet.'),dict(path='results/marathon19_covariant_forgetting_20261029/LEDGER_CLOSEOUT_FOLD.json',label='Step295 lane1 final handoff fold; explicit running-step exclusions preserved.')]
 p.write_text(json.dumps(d,indent=2,ensure_ascii=False)+'\n')
 clock('Closeout ledger/map checkpoint')
if __name__=='__main__':main()
