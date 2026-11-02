"""Build compact report, own pending rows and own bulk manifest from saved rows."""
import run908 as R
from run908 import D,G,ROOT,BASE,NEW,Path,json,datetime,math,time

def fmt(v):
 if v is None:return'not measured'
 if isinstance(v,list):return f'{v[0]:.6f}'if abs(v[0]-v[1])<1e-10 else f'[{v[0]:.6f}, {v[1]:.6f}]'
 return str(v)
def run():
 R.clock('delivery_before');control=R.read(D/'CONTROLS.json');pilot=R.read(D/'PILOT.json');main=R.read(D/'MAIN.json');recount=R.read(D/'RECOUNT.json');eye=R.read(D/'EYE_STATUS.json');props=R.read(D/'PROPOSALS.json')
 assert control['passed']and recount['passed'];assert R.read(D/'PILOT_RECOUNT.json')['passed'];step=main['step_label'];cpus=R.read(D/'CPU.json')
 inputs=R.read(D/'INPUT_PINS.json');plans=R.read(D/'PLAN_PINS.json');preserved=[]
 for name,h in {**inputs,**plans}.items():
  p=Path(name)if name.startswith('/')else ROOT/name;assert R.sha(p)==h,name;preserved.append(name)
 for original,own in [('run905.py','base905_908.py'),('counter905.py','counter905_908.py'),('count905.cpp','count905_908.cpp')]:assert R.sha(ROOT/'results/key_filter_20261102'/original)==R.sha(D/own)
 R.write(D/'PRESERVATION.json',dict(passed=True,historical_and_public_input_pins_unchanged=len(preserved),copied905_files_byte_identical=True,Eye_reads=0,Eye_hashes=0,concurrent906907_result_reads=0,shared_ledger_edits=0,scope='Only exact named input paths rehashed; no private/raw/answer search'))
 header=f'''# Marathon55 — sound constraints beyond shared openings

No readable unknown text appeared. **{step}**. All work is synthetic; no Eye ciphertext was read, hashed, fitted, decoded, ranked or scored. No cipher SIGNAL, family weight, Tier2 or recovery-gate status changes. The standing98% plus proven-equivalence recovery rule is unchanged and unused.

Start **2026-11-02T13:48:49Z**, hard awake end17:18:49Z. Stage1 finished13:56:54.918870Z at485.919seconds, under45minutes. All UTC elapsed is charged as awake on this never-sleeping Mac. One serial worker, all numerical pools1, no agents or other-process actions. [CLOCK.jsonl](../results/marathon55_20261102/CLOCK.jsonl) and [CPU.json](../results/marathon55_20261102/CPU.json) retain checkpoints and inclusive worker accounting; conservative machine charge is max(worker CPU,worker wall)+300administrative seconds, below3600. Stage6 passed; delivery remains under the same12600-second cap.

Twelve proposals from four unused fictional reasoning roles (reliability engineer, optical instrument designer, railway interlocking engineer, polymer physicist): **seven scoped NEW, five extensions**. These are one author's roles, not independent experts. All twelve state their key parts, read positions, proof sketch and incremental-bit forecast. Feasibility was binary: an implementable proved finite count/bound was required before multiplying by the forecast. C1,C2,C3,C4 were admitted; eight others remain UNSTARTED. No new-family or worldwide novelty claim. [PROPOSALS.md](../results/marathon55_20261102/PROPOSALS.md), [NOVELTY_REVIEW.json](../results/marathon55_20261102/NOVELTY_REVIEW.json), [ADMISSION.md](../results/marathon55_20261102/ADMISSION.md).

## What the constraints read and count

All positions are zero-based after c0 is excluded: t25 is the26th emitted character. The bank/label/origin menu and the full REAL Eye framing are905's, with no action bits counted. A surviving tuple is a necessary-relaxation survivor, **not a complete key witness**. Exact integer counts or certified integer intervals precede every bit value; there are no sampled model-count estimates.

|ID|Constraint|Positions read|Count/proof|
|---|---|---|---|
|C1|I_ARC sixth-emission complement; K_N1 identity|Every body's0..5|At t5, L(c5)-4 is outside R. Exact signed positive/negative label matching over905's exact five-bit bank histogram.|
|C2|One post-opening clean-tail aperture|Inspects all nine t25; selected face absent from all early/signed faces; later-time eligibility is saved|If initial q>=H+t, q-t is a reader; H=57/51 for I_ARC A27/A30 and56 for K_N1. Exact integer lower/upper bounds by unused-label union bound.|
|C3|A second late face's aperture intersection|Eligible positions25..31, with at least two occurrences; only t25 for IA27,25..31 for IA30,25..26 for K|Every selected occurrence must satisfy the same clean-tail rule. The face differs from C2 and all fixed faces. It extends C2 and receives no new novelty credit.|
|C4|Cross-fork bank exclusion; K_N1 identity|For each pair's fork f=2/5/9/20/24, clocks f..f+4, up to28|Shared delayed states and disjoint successive bank images forbid every cross-body adjacent-clock collision. Passing leaves tuple counts unchanged; a contradiction is exact zero.|

The guaranteed high tail follows from the sorted support law, not an assumed lack of action. C2/C3 bounds include every unknown support/region/action and K's guard; the spare0/1 lies below the corridor. C1 does not extend through the long24-character opening; C2/C3 explicitly inspect later positions but have small information ceilings. C4 reaches28 but is ciphertext-only and removes no tuples from positive plants. [DERIVATION.md](../results/marathon55_20261102/DERIVATION.md), [exact position menu](../results/marathon55_20261102/POSITIONS.json).

## Controls

'''
 s=header
 for m,v in control['positive_control'].items():s+=f"Unchanged905 positive control, {m} A27:32 fresh plants, median{v['median']:.6f}bits versus{v['target']:.6f}, difference{v['absolute_difference']:.9f}<1. "
 s+='\n\nAll four admitted constraints and their conjunction retain **64/64 true keys in all four full-size cells**,256packets/262,912characters total, each independently decoded and physically re-encrypted. There are279 exhaustive signed-count/late-bound toy cases:243one-face signed masks,12multiface cases,24late-bound cases, covering N7/A2 and N9/A3 with every label permutation, independent bank and cyclic origin. The separate N5/A2 region-law oracle checks **10,321,920 cross-fork word pairs**, every bank/origin/row pair, zero failures. The C4 count is a0/1 factor on the exhaustively tested prefix counter; no N9 all-action enumeration is claimed. **Eight of eight injected faults** reach FAILED_CONTROL through the production final-label wrapper. No scientific construction repair or discarded numerical cohort was required. Pre-count syntax formatting was corrected before any scientific execution; a later position-receipt syntax retry changed no scientific settings or data. See ADMIN_REPAIRS.json. [CONTROLS.json](../results/marathon55_20261102/CONTROLS.json).\n\n'
 s+='## Pilot:32 fresh Eye-framed plants per cell\n\nEach entry is the certified median increment in label-plus-bank bits **over905**, rather than the total loss. Origins remain unrestricted.\n\n|Machine|A|C1|C2|C3|C4|All-four conjunction|\n|---|---:|---:|---:|---:|---:|---:|\n'
 for cell,v in pilot['plants'].items():
  m,a=cell.split('__');s+='|'+m+'|'+a+'|'+'|'.join(fmt(v[c]['median_increment_bits'])for c in ['C1','C2','C3','C4','ALL'])+'|\n'
 s+='\nPilot decisions: '+', '.join(f'{c} {v}'for c,v in pilot['stops'].items())+'. Main constraints: '+(', '.join(pilot['continuing_constraints'])or'none')+'. A small lower bound alone is not a payment claim; a certified upper median<=1 causes the declared stop. [PILOT.json](../results/marathon55_20261102/PILOT.json).\n\n'
 s+='The64 matched nulls preserve no doubles, opening/fork relations, and all18 map passages at their original lengths and nonzero offsets. They are sequential83-colorings of the537-class REAL quotient. This preserves **literal** copied blocks, a stronger conditioning than general block isomorphism, plus the REAL extra equality ties; it is not a uniform sample over all admissible isomorphic strings. Extra isomorphic extensions can occur; exact maximal-block geometry is not claimed. The identical saved null packet is paired across machines/alphabets. No language/readability selection, histogram fit or threshold repair is used.\n\n|Machine|A|Pilot C1 zeros/64|C2|C3|C4|All-four|\n|---|---:|---:|---:|---:|---:|---:|\n'
 for cell,v in pilot['nulls'].items():
  m,a=cell.split('__');s+='|'+m+'|'+a+'|'+'|'.join(f"{v[c]['zero']}/64 ({100*v[c]['zero_fraction']:.4f}%)"for c in ['C1','C2','C3','C4','ALL'])+'|\n'
 s+='\n## Main and actual-input rule\n\n'
 if main['status']=='COMPLETE':
  s+='256 fresh plants per machine/alphabet and256 paired nulls, using only the individually continuing constraints.\n\n|Machine|A|Main certified median increment|True keys|Null zeros/256|Label|\n|---|---:|---:|---:|---:|---|\n'
  for cell,v in main['plants'].items():
   m,a=cell.split('__');n=main['nulls'][cell];s+=f"|{m}|{a}|{fmt(v['median_increment_bits'])}|256/256|{n['zero']}/256 ({100*n['zero_fraction']:.4f}%)|{main['labels'][cell]}|\n"
 else:s+='Main NOT_RUN_RULE_STOP: '+main['reason']+' No unrun sample is described as a measured failure.\n'
 s+='\n'+f"Stage5: **{eye['status']}**, {eye['reason']}. Eye reads0, hashes0, decoded characters0; no EYE_COUNT was run. No EYE_EXCLUDES label is reachable or asserted. A pilot null zero rate>=5% is necessary for exclusion but cannot substitute for the stage4 CONSTRAINT_PAYS requirement. A heuristic cap is never counted as zero. [MAIN.json](../results/marathon55_20261102/MAIN.json), [NULLS.json](../results/marathon55_20261102/NULLS.json), [EYE_STATUS.json](../results/marathon55_20261102/EYE_STATUS.json).\n\n"
 s+='## Separate recount and interpretation\n\nThe separate positive site-type subset DP reconstructs every mask from saved rows and audits **16 plants per cell**,64plants/65,728characters. It does not use production signed partition inclusion/exclusion; it shares905\'s validated bank histogram and the same author/serialization, so no blind independent authorship is claimed. Every integer count/bound matches. A supplementary independent recount of16 pilot plants/cell also matches all320 integer intervals across the four constraints and their conjunction. Every saved pilot row rebuilds the admission/stop decisions, and every saved main row rebuilds the main labels. [RECOUNT.json](../results/marathon55_20261102/RECOUNT.json), [PILOT_RECOUNT.json](../results/marathon55_20261102/PILOT_RECOUNT.json).\n\n'
 s+='|Cell|C2 selected/64|C3 selected/64|Actual true-label high-tail hits C2/C3|Selected t range|\n|---|---:|---:|---:|---|\n'
 for cell,v in recount['position_audit'].items():s+=f"|{cell}|{v['C2_selected']}/64|{v['C3_selected']}/64|{v['actual_corridor_hits_C2']}/{v['actual_corridor_hits_C3']}|{v['minimum_selected_t']}..{v['maximum_selected_t']}|\n"
 s+='\nThese position/hit diagnostics were computed only after the frozen pilot/main, with no tuning. Reading a later position is not evidence of large key shrinkage. The signed sixth-emission condition is exact but early; the sound late-tail bounds demonstrate why the two small apertures cannot support a20-bit claim. The broader support-shadow, transport-cut, parity, context-conjugacy, joint-row and marked-gap proposals remain unstarted.\n\nNo private fixture/historical answer, game/saves, Steam/login, download/install, external research post/contact, unrelated-process intervention, system/power setting or event-log access occurred. No906/907 result directory was read. Historical input pins and the three byte-identical905 source copies are verified unchanged. All task/temp/cache/bulk writes are in the owned task directory; only this report and step908 pending rows are written outside it. Shared IDEAS, README, AGENTS and research-map files are untouched; lane1 owns integration and no map build is run. Bulk remains ignored with SHA256/size manifest and exact commands. [REPRODUCE.md](../results/marathon55_20261102/REPRODUCE.md).\n\n'
 nxt='Build an exact marked-gap/support-shadow counter for all clean-tail emissions, with shared label collisions retained, on fresh synthetic Eye-framed I_ARC/K_N1 plants.'
 s+='NEXT: '+nxt+'\n'
 for bad,good in [('standing98%','standing 98%'),('Stage1 finished13:','Stage 1 finished 13:'),('at485.919seconds','at 485.919 seconds'),('under45minutes','under 45 minutes'),('pools1','pools 1'),('300administrative seconds','300 administrative seconds'),('below3600','below 3,600'),('Stage6 passed','Stage 6 passed'),('same12600-second','same 12,600-second'),('there are279','there are 279'),('There are279','There are 279'),('243one-face','243 one-face'),('12multiface','12 multiface'),('24late-bound','24 late-bound'),('256packets/262,912characters','256 packets / 262,912 characters'),('a0/1 factor','a 0/1 factor'),('Pilot:32','Pilot: 32'),('The64 matched','The 64 matched'),('all18 map','all 18 map'),('sequential83-colorings','sequential 83-colorings'),('the537-class','the 537-class'),('and256 paired','and 256 paired'),('stage4 CONSTRAINT','stage 4 CONSTRAINT'),('64plants/65,728characters','64 plants / 65,728 characters'),('of16 pilot','of 16 pilot'),('all320 integer','all 320 integer'),('a20-bit','a 20-bit'),('No906/907','No 906/907')]:s=s.replace(bad,good)
 (ROOT/'notes/MARATHON55_20261102.md').write_text(s)
 p='The new sixth-emission rule and the later untouched-tail rules were checked against exhaustive small cases and fresh full-size synthetic messages. '+('The main found only weak early key shrinkage, while the rules that inspect beyond the long shared opening stop below one bit; no unknown readable text appeared.'if step=='CONSTRAINT_WEAK'else'The admitted rules did not justify a strong key-shrinkage claim; no unknown readable text appeared.')+'\n\n'
 p+='|ID / Tier|Hypothesis / positions|Test and numerical result|Outcome|\n|---|---|---|---|\n'
 for prop in props:
  c=prop['id']
  if not prop['feasible_certificate']:p+=f"|908-{c} /1|{prop['title']}; {prop['positions']}|UNSTARTED: not admitted by frozen forecast-times-feasibility rule; no count/negative coverage.|UNSTARTED|\n";continue
  med='; '.join(cell+':'+fmt(pilot['plants'][cell][c]['median_increment_bits'])for cell in pilot['plants'])
  outcome='CONSTRAINT_WEAK'if c in pilot['continuing_constraints']and step=='CONSTRAINT_WEAK'else'NOTHING_PAYS'if c in pilot['stops']else step
  p+=f"|908-{c} /1|{prop['title']}; {prop['positions']}|64/64 controls/cell; pilot32/cell increments {med}. {pilot['stops'].get(c,'Main256/cell; see report for exact cell values.')}|{outcome}|\n"
 p+='\nMain: '+('; '.join(cell+' '+fmt(v['median_increment_bits'])+' '+main['labels'][cell]for cell,v in main.get('plants',{}).items())or'NOT_RUN_RULE_STOP')+'. '+f"Step label {step}; Eye count NOT_RUN,0reads;64recountedplants; no weight/recovery credit.\n\nReport: [MARATHON55_20261102](../MARATHON55_20261102.md). Receipts: results/marathon55_20261102/.\n\nNEXT: {nxt}\n"
 (ROOT/'notes/pending/step908_IDEAS_ROWS.md').write_text(p)
 manifest=[]
 for path in sorted(G.rglob('*')):
  if path.is_file() and path.name!='checkpoint.json':manifest.append(dict(path=str(path.relative_to(ROOT)),bytes=path.stat().st_size,sha256=R.sha(path)))
 R.write(D/'GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(v['bytes']for v in manifest),excluded_mutable=['generated/checkpoint.json (latest stage copy; CLOCK.jsonl and DELIVERY.json retain authoritative contents)'],regenerate='Commands and seed formula in REPRODUCE.md; never writes another clone'))
 R.clock('delivery_complete',step_label=step,generated_bytes=sum(v['bytes']for v in manifest))
 R.write(D/'DELIVERY.json',dict(step_label=step,report='notes/MARATHON55_20261102.md',pending='notes/pending/step908_IDEAS_ROWS.md',clock=R.read(G/'checkpoint.json'),numerical_before_delivery=cpus,main_status=main['status'],Eye_reads=0,readable_unknown=False))
if __name__=='__main__':
 R.WALL_START=time.monotonic();status='PASS'
 try:run()
 except BaseException as e:status=type(e).__name__+': '+str(e);raise
 finally:R.finish_cpu('delivery',status)
