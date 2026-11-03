"""Lane1 shared ledger/map update after all authorized scientific calls finish."""
from m65_common import *
from m65_close import ledger_fold

def main():
 clock('ledger_before');ledger_fold();s=read(R/'SUMMARY.json');p=ROOT/'notes/IDEAS.md';old=p.read_text();tag='<!-- step963 h3-marathon65 -->'
 assert tag not in old,'NO_DUPLICATE_963_LEDGER';summary='''## Daily summary — November 3, 2026 (UTC), step963

We completed the next frozen English decoding rule and tested thirteen small-key machines from four less-tested kinds of cipher.
Every machine was checked on artificial messages before a passing recovery test could permit one search of the Eye messages.
The searches also used matching shuffled controls and independent checks of every complete key count.
No readable Eye text appeared in the completed searches.
These results cover only the stated machines, naming rules and framing, so the larger cipher families remain open.
'''
 rows=['|Date / tier / ID|Hypothesis and frozen test|Outcome|Scope|','|---|---|---|---|'];h=s['h3'];rows.append('|2026-11-03 / Tier1 / 963-H3|Complete unchanged946 H3 A27 whole-key gate through957 in-step path, both collectors, two947 stand-ins/eight nulls, pushed freeze and four actual-parent nulls before one Eye run.|'+str(h['gate'])+'; plant correct '+str(h['plant_correct'])+'; gate nulls '+str(h['gate_null_keys'])+'; '+str(h['eye'])+'.|Original package/books/seeds; finite base933/affine scope only, no family exclusion. [Report](H3A27_MARATHON65_20261103.md).|')
 for x in s['proposals']:
  pclass='NOTHING'if x['label']=='EYE_EMPTY'else'UNCLEAR';rows.append('|2026-11-03 / Tier1 / 963-'+x['id']+'|'+x['family']+'; '+x['tag']+';181,521 fully paid keys/17.470bits; four hard plants and57 historical whole-domain inequivalence witnesses.|'+pclass+' / '+x['label']+'; pilot '+str(x['pilot'])+'/2; gate correct '+str(x['gate_correct'])+'; Eye depths '+str(x['eye_depths'])+';20-null maxima '+str(x['null_max'])+'.|'+('Eye comparison is report-only; above-all-null bodies '+str(x['above_every_null_bodies'])+'. 'if x['eye_depths']else'No Eye authorization from this pilot failure. ')+'Frozen English source/naming/frame only; no family exclusion or cipher SIGNAL. [Report](H3A27_MARATHON65_20261103.md).|')
 prefix=tag+'\n'+summary+'\n## Step963 — Frozen H3 completion and Marathon65\n\n'+'\n'.join(rows)+'\n\n<!-- /step963 h3-marathon65 -->\n\n'
 # Annotate the final948 version and954 row; preserve every earlier duplicated historical handoff.
 resolution=' Lead resolution recorded in963: this synthetic gate null has82 labels, exactly matching its82-label parent;959 HOLD resolved, with no Eye rerun or historical regrading.'
 needle='|M62 D4 finite keyword deck/update prior explains the framed Eyes|';idx=old.rfind(needle)
 if idx>=0:
  end=old.index('\n',idx);line=old[idx:end];old=old[:idx]+line[:-1]+resolution+'|'+old[end:]
 needle='|954 M62 D4 A30|';idx=old.find(needle)
 if idx>=0:
  end=old.index('\n',idx);line=old[idx:end];old=old[:idx]+line[:-1]+resolution+'|'+old[end:]
 note='\nCurrent lead resolution (step963):948 D4 gate3 and954 D4 gate2 have82-label nulls that exactly match their82-label synthetic parents. The959 HOLD is resolved by the lead; its historical receipt and all original gate/Eye grades remain preserved. No Eye or historical gate was rerun.\n'
 marker='NEXT: Resolve the two historical D4 coverage holds against their frozen source contracts, without rerunning Eyes.'
 if marker in old:old=old.replace(marker,marker+'\n'+note,1)
 p.write_text(prefix+old)
 text=f'''# Noita Eye Messages

**Step963: no readable Eye text appeared.**

The frozen English H3 gate is {h['gate']} with plant grades {h['plant_correct']}; its single Eye result is {h['eye']}. Marathon65 froze an original twelve machines and a separately preregistered thirteenth across multi-voice state, an83-cycle backbone, generic shuffles and small groups. The exact gate/pilot outcomes are in the compact summary; the persona audit and separate supplemental freeze preserve the first batch unchanged. The completed Eye outcomes and20-null depth comparisons are in the [report](notes/H3A27_MARATHON65_20261103.md) and [compact summary](results/marathon65_20261103/SUMMARY.json).

Every permitted Eye run required a pushed freeze, independently checked recovery and four certified empty parent nulls. The results cover only the finite named-key domains and fixed framing; the broader families remain open. The ledger preserves958/959/960 and any newer pending handoffs with their original limits. The lead resolved the old D4 occupancy hold because each82-label null matches its82-label synthetic parent.

[Ledger](notes/IDEAS.md), [research map](research-map.html).

NEXT: Test a bounded multi-voice machine with independent voice reader banks on fresh map-framed synthetic prose before proposing another Eye gate.
'''
 (ROOT/'README.md').write_text(text)
 mp=ROOT/'data/research-map.json';data=read(mp);by={x['id']:x for x in data['nodes']};n=by['short-rule-map-screen'];n['title']='Frozen English short-rule gates and single Eye outcomes';n['observed']+=' Step963 completes the957-deferred H3 through the unchanged946/947 path: '+str(h['gate'])+', plant correct '+str(h['plant_correct'])+'/1027, gate nulls '+str(h['gate_null_keys'])+', runner validated, sole Eye result '+str(h['eye'])+'. Earlier952 L1 and957 H2/T1 Eye runs were empty; their original limits remain historical.';n['limits']+=' Step963 is limited to the frozen H3 A27/base933/affine named domain; no broader family exclusion. Stage0 hash-only source authentication precedes the separately pushed content-access freeze. The unchanged H3 counters do not provide per-body maxima. B2 A27 belongs to the separate lane3 direction and is outside963.';n['next']='Preserve consumed authorizations; any changed model/naming/framing needs a new frozen recovery gate.';n['evidence'].append(dict(path='notes/H3A27_MARATHON65_20261103.md',label='Step963 H3 completion, Marathon65 and preservation limits'))
 n=by['small-key-recovery-gate-controls'];n['observed']+=' Lane1 administrative fold:948/954 D4 gates/Eye runs remain historical, and the lead resolves959 occupancy holds because the82-label nulls match82-label synthetic parents. Folded958:ten historical machines pass4/4 gates and each Eye run is empty. Folded959:FRAMING_SOUND, six framing mutants caught; actual-parent nulls sound; four A30 ports pass and return empty Eye runs. Folded960:all48 short-rule/layout cells are exact output renamings, with0new deck dynamics and177118812 synthetic character checks; unsearched word-correlated naming receives no transferred Eye exclusion. Its frozen control replay covers13920788742 word completions and296 keys naming one exact text, with no new gate credit. Step963 Marathon65:13 complete17.470-bit proposals in four minor families, with the last separately preregistered to repair a persona overlap,48 hard plants/240 faulty facts,the original684 independently checked finite whole-domain inequivalence witnesses against57 prior models, plus the separately recorded MVX witnesses,8 pilots2/2 and8 gates4/4exact;4 pilots1/2 stop. Current terminal outcomes '+str(s['labels'])+'.';n['limits']+=' Step963 uses four shared English gate books, artificial source seams, frozen A27v3 and a fully paid finite naming prior. The four pilot failures have legal decodes but no v3 admission for one PG1200 packet; they earn no Eye exclusion. Group orders6/24/12 are literal hypotheses, not broad group-family exclusions. Depth placements compare20 matched nulls per passing model and are report-only. Shared definition tables are disclosed in the independent algorithm audit. All source-preflight repairs occur before synthetic generation. The958/959/960 folds preserve original scientific scope and supply no independent replay credit in963. The960 result stops only duplicate dynamics; its row-major/word-correlated naming priors remain unsearched by that step.';n['next']='Test independent voice reader banks on fresh synthetic plants; require a new owner gate before any Eye use.'
 for path,label in [('notes/MARATHON64_20261103.md','Folded958 finite historical models and limits'),('notes/EYE_FRAMING_REDTEAM_20261103.md','Folded959 framing/null audit and original occupancy HOLD'),('notes/INITIAL_DECK_VARIANTS_20261103.md','Folded960 output-renaming proof; unsearched naming remains open'),('notes/H3A27_MARATHON65_20261103.md','Step963 actual gate/Eye grades,20-null comparisons and limits')]:
  if not any(x['path']==path for x in n['evidence']):n['evidence'].append(dict(path=path,label=label))
 # A compact receipt binds the already folded960 handoff without opening its other artifacts.
 fold=read(R/'LEDGER_FOLD.json');n['evidence'].append(dict(path='results/marathon65_20261103/LEDGER_FOLD.json',label='Original958/959/960 fold SHA receipts and this closeout pending scan'))
 write(mp,data);write(R/'LEDGER_UPDATE.json',dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),daily_summary_sentences=5,rows=14,updated_existing_map_nodes=['short-rule-map-screen','small-key-recovery-gate-controls'],D4_lead_resolution_added=True));clock('ledger_checkpoint')
if __name__=='__main__':main()
