from common747 import *
import subprocess
clock('delivery_ledger_before',True)
ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();fold=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 b=p.read_bytes();text+='\n\n<!-- step747 administrative fold: '+str(p.relative_to(ROOT))+' -->\n\n'+b.decode()+'\n';fold.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));p.unlink()
# Administrative byte folding only; no pending result is used scientifically.
paragraph,sep,rest=text.partition('\n\n')
if paragraph.startswith('On '):text=rest
summary='\n'.join([
'On October 30, I built artificial messages whose repeated passages follow the published Eye map.',
'The map preserved every required first difference but supplied no matching positions at the same clock after those differences.',
'After a placement correction and fresh trials, none of the three main machines passed the match-count rule.',
'The counting tool added accidental passage edges, so its repeat-group total did not exactly recover the planted map.',
'No unknown message was read, and the next useful task is to separate true shared groups from accidental edges.'])
g=load(P/'SCREEN_TABLES.json')['groups'];sel=load(P/'SELECTION.json');cov=load(P/'COVARIANCE_RETENTION.json')
block=['## Step747 — machines on a source tied to the Eye repeat map','', '|Date / Tier / ID|Hypothesis and frozen test|Result and scope|','|---|---|---|']
for placement,ms in [('PROPORTIONAL',MACHINES),('UNIFORM',['K0','IRREG_R6_3'])]:
 for s in DIALS:
  for m in ms:
   d=g[f'{placement}_s{s}__{m}/all'];k=d['CM']['count'];code='P' if placement=='PROPORTIONAL' else 'U'
   block.append(f'|2026-10-30 /Tier1 /747-{code}-s{s}-{m}|Conditional MAP(s), {placement}, explicit same-clock pair budget{s};64 paired blocks32EN/32FI, unchanged machine; expect more S2 with added sharing.|DESCRIPTIVE; S2={d["S2"]["median"]},E8={d["E8"]["median"]:.5g},R/J/M={d["R"]["median"]}/{d["J"]["median"]}/{d["M"]["median"]},CM={k}/64 exact95={d["CM"]["exact95"]}. s*={sel[m]["s_star"]}. CONSTRUCTION_LIMITED overall; no family or key-bit credit. [Report](EYE_MAP_SOURCE_20261030.md).|')
block += [
'|2026-10-30 /Tier1 /747-map-audit|Opening plus18 passage ties, exact lengths, all first-fork inequalities; conditional source only.|No MAP_CONFLICT; zero deletions. T363/111/252, zero same-clock class ties, W2/W3 absent. Corrected supplied offset list:12 and10 each occur twice.|',
'|2026-10-30 /Tier1 /747-detector-control|Known synthetic map, K0s0,128blocks; every missed/extra passage recorded.|0/128 exact detected T despite all planted equalities. Accidental fringes/extra edges change J; no failure of source ties and no map-truth inference.|',
'|2026-10-30 /Tier1 /747-covariance|Median detectedJ/111 at s0 and paired againstK0, regardless of later gates.|J medians K0=114,R63=107.5,IRREG=108,R80=113,UP_SUM3=111,FRAME=101. Ratios may exceed100% due accidental edges; full bootstrap/language intervals in report.|',
'|2026-10-30 /Tier1 /747-controls|Real seven faulty consumers,11 serialized labels/finalizer/renderer/cohort validator, actual sealed repair ledger.|PASS:1logic repair with all48 settings freshly redrawn;2post-screen no-value fixes;2pre-screen setup fixes;2bookkeeping corrections with unchanged measurements. Initial screen preserved/excluded. Compiler inherited-TMPDIR deviation disclosed.|',
'|2026-10-30 /Tier1 /747-stage-stop|K0 must reach medianS2≥45 before pilot; S2 tuned per machine, no evidence.|CONSTRUCTION_LIMITED: bestK0=38.5 at200, short6.5; R63=33,IRREG=30. Pilot/instrument/power/main NOT_APPLICABLE; no substitute dial. Only report-onlyFRAME has s*=128,S2=68.|',
'|2026-10-30 /Tier1 /747-robustness|Direct-edge cut and dropP09/P11/P15,256blocks K0/IRREG at their s*.|NOT_APPLICABLE: both required s* undefined under frozen stop. Static graph counts and pre-draw passage rule retained; no extra empirical robustness claim.|',
'|2026-10-30 /Tier1 /747-validation|Every original physical encode/decode, every null composite replay, independent slow/BFS, full seed objects and empty2000-draw rebuild.|PASS:3072 corrected originals plus608 controls/96nulls;3,779,360 original characters and98,592 null replay characters;160 slow packets,480 regenerated objects, all corrected score objects and2000 whole-block draws identical.|']
for q in load(P/'UNBUILT_IDEAS.json')['rows']:
 block.append(f'|2026-10-30 /Tier1 /747-{q["id"]}|{q["idea"]}|UNBUILT/UNTESTED; estimate{q["estimated_minutes"]}min, subjective plausibility{q["subjective_plausibility"]}, cheapness×plausibility score{q["cheapness_times_plausibility"]:.3g};0 empirical coverage; rank{q["rank"]}.|')
block += ['', 'NEXT: Measure retained planted equality components separately from detector fringes and accidental edges in the frozen synthetic packets.','']
ledger.write_text(summary+'\n\n'+'\n'.join(block)+'\n'+text)
save('DELIVERY_LEDGER_FOLD.json',dict(status='PASS',files=fold,scientific_use='none; administrative bytes only, including any running-step handoffs',daily_summary_sentences=5,tier1_cells=48))
p=ROOT/'data/research-map.json';x=load(p);n=next(n for n in x['nodes'] if n['id']=='k0-source-side-lateness')
n['observed']+=' Step747: map-tied Gibbs sources,6 unchanged machines,48 cells×64 paired blocks. Corrected CONSTRUCTION_LIMITED: K0 bestS2=38.5<45; R63=33,IRREG=30; only report-onlyFRAME selects128. Exact detectorT0/128 despite true source ties; J0=114/107.5/108 in main machines. No pilot/main.'
n['limits']+=' Step747 is conditional on the exposed map being plaintext equality; finite feasibility-conditioned placement and letter Gibbs are not grammar or mixing-certified priors. One placement logic repair uses fresh747150000+ draws; all initial screen values excluded. No family/scoreboard or key-bit update.'
n['next']='Separate true planted equality-component retention from detector fringe and accidental edges on frozen synthetic packets.'
n['evidence'] += [dict(path='notes/EYE_MAP_SOURCE_20261030.md',label='Step747 map-tied source and binding construction limit'),dict(path='results/eye_map_source_20261030/VALIDATION.json',label='Step747 physical/slow/seed/2000-draw verification'),dict(path='results/eye_map_source_20261030/FINAL_CONTROL_AUDIT.json',label='Step747 actual sealed-ledger finalizer state')]
p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
(ROOT/'README.md').write_text('''# Noita Eye Messages

**Unsolved; no unknown text or key recovered.** [Step747](notes/EYE_MAP_SOURCE_20261030.md) tests synthetic messages tied to the published repeat map under six unchanged machines.

**CONSTRUCTION_LIMITED:** K0 reaches a best median S2 of38.5, below the required45; the two Context references reach33 and30. The frozen rule stops before pilot/main. The detector recovers exact planted map counts in0/128 K0 controls because accidental fringes change its graph.

All results are conditional on the map representing plaintext equality. No raw Eye read, fitted key, family exclusion, scoreboard change or recovery-gate credit. See the [ledger](notes/IDEAS.md), [research map](research-map.html) and unchanged [98% plus proven-equivalence gate](AGENTS.md).

Next: Separate true planted component retention from detector fringes on the frozen synthetic packets.
''')
clock('delivery_ledger_checkpoint',True)
