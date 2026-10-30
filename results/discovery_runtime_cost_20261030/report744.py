"""Render all tables from saved rows; validate and rebuild in an empty directory."""
import math,shutil,statistics
from runtime744 import *

def fmt(x,d=3):return '—' if x is None else (f'{x:.3g}' if abs(x)>=1e6 else f'{x:.{d}f}')
def table(rows):
    h='|Packet|First legal s|First G≥98% s|Plant class s|Exhaustion s|Classes|After useful|Status|\n|---|---:|---:|---:|---:|---:|---:|---|\n'
    for r in rows:
        if r.get('status')=='NOT_RUN':h+=f"|{r['tag']}|—|—|—|—|—|—|NOT_RUN|\n";continue
        h+=f"|{r['tag']}|{fmt(r.get('first_class'))}|{fmt(r.get('first_useful'))}|{fmt(r.get('plant_class'))}|{fmt(r.get('exhaustion'))}|{r['classes']}|{fmt(100*r['after_useful_share'],1)+'%' if r.get('after_useful_share') is not None else '—'}|{'COMPLETE' if r['complete'] else 'UNKNOWN; cap '+fmt(r['cap'])+' s'}|\n"
    return h

def load_data():
    return dict(stage1=read('STAGE1_RESULT.json'),stage2=read('STAGE2_RESULT.json'),n9pilot=read('N9_PILOT_ROWS.json') if (ROOT/'N9_PILOT_ROWS.json').exists() else [],n9saved=read('N9_SAVED_ROWS.json') if (ROOT/'N9_SAVED_ROWS.json').exists() else [],n11=read('N11_ROWS.json') if (ROOT/'N11_ROWS.json').exists() else [],stage3={k:v for k,v in read('STAGE3.json').items() if k not in ['rows','pilot','saved']},stage4={k:v for k,v in read('STAGE4.json').items() if k!='rows'},scale=read('SCALE_FORECAST.json'),controls=read('CONTROL_CHECKLIST.json'),repairs=read('REPAIR_LOG.json'))

def tables(data):
    n9=data['n9pilot']+data['n9saved'];n11=data['n11'];matched=[r for r in read('FACTORIAL_ROWS.json') if not r.get('identity_only')]
    layers=[]
    for code in ['555','738']:
        for instr in [False,True]:
            rs=[r for r in matched if r['code']==code and r['instrumentation']==instr]
            layers.append(dict(code=code,instrumentation=instr,n=len(rs),wall=statistics.median(r['wall'] for r in rs),cpu=statistics.median(r['cpu'] for r in rs),peak_memory=max(r['peak_memory_bytes'] for r in rs),layers={k:dict(cpu=statistics.median(r['layers'].get(k,{}).get('cpu',0) for r in rs),wall=statistics.median(r['layers'].get(k,{}).get('wall',0) for r in rs)) for k in sorted({k for r in rs for k in r['layers']})}))
    body='## N9\n\n'+table(n9)+'\n## N11\n\n'+(table(n11) if n11 else 'NOT_RUN.\n')
    body+='\n## Matched CPU layers\n\n|Code|Instrumentation|n|CPU s|Wall s|CNF CPU s|Solve CPU s|Peak MiB|\n|---|---|---:|---:|---:|---:|---:|---:|\n'
    for r in layers:body+=f"|{r['code']}|{r['instrumentation']}|{r['n']}|{fmt(r['cpu'])}|{fmt(r['wall'])}|{fmt(r['layers']['cnf_translation']['cpu'])}|{fmt(r['layers']['solving']['cpu'])}|{fmt(r['peak_memory']/2**20,1)}|\n"
    body+='\n## N9/N11 CPU by layer\n\n|Packet|Whole CPU|Imports|Model|CNF|Solve|Block|Replay/source|Control/I/O|Unresolved CPU upper|\n|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|\n'
    costrows=[]
    for r in n9+n11:
        if 'output' not in r:continue
        L=r['layers'];get=lambda k:L.get(k,{}).get('cpu',0)
        row=dict(tag=r['tag'],whole=r['cpu'],imports=get('interpreter_imports'),model=get('direct_model_construction')+get('ortools_construction'),cnf=get('cnf_translation'),solve=get('solving'),block=get('class_blocks'),replay=get('replay'),control=get('control_serialization'),unresolved=(r.get('unattributed_cpu_bound') or [0,0])[1],complete=r['complete'])
        costrows.append(row);body+='|'+str(row['tag'])+'|'+ '|'.join(fmt(row[k]) for k in ['whole','imports','model','cnf','solve','block','replay','control','unresolved'])+'|\n'
    return dict(n9=n9,n11=n11,matched_layers=layers,cost_by_case=costrows),body

def render(data,tablemd):
    s1=data['stage1'];s2=data['stage2'];s4=data['stage4'];overall='DISCOVERY_CAPPED_AT_N9' if data['stage3']['label']=='DISCOVERY_CAPPED_AT_N9' else s4['label'];scale=data['scale'];fits=scale['fits'];n9=data['n9pilot']+[r for r in data['n9saved'] if 'grades' in r]
    text=f'''# Discovery runtime and cost — step744, lane2

**No readable unknown text appeared. Cause: {s1['cause']}. Discovery: {overall}.**
All packets contain anonymous synthetic symbols. This is a solver audit with
zero evidence weight: no Eye data was read, hashed or fitted; no key bits are
removed from the eyes, no owner recovery-gate credit is claimed, and no actual
input run is authorized. The 98% plus proven-equivalence gate is unchanged.

Conservative UTC start **2026-10-30T19:27:08Z**. Four-hour monotonic awake cap;
1,500 seconds reserved for delivery. Absolute venv Python, one numerical worker,
all native thread pools1, and no priority or affinity change. Other clones were
read only at the named555/738 inputs; every copy has a SHA256 pin. All writes,
cache and temporary files belong to this task. Shared ledgers, maps, AGENTS,
README, other pending files and running742/743 notes/results were untouched.

## What the slowdown establishes

The matched median738/555 process-CPU ratio is **{s1['pooled_median_ratio']:.6f}**.
Instrumentation-off and instrumentation-on matched ratios are respectively
{s1['matched_cpu_ratios']['False']['median']:.6f} and {s1['matched_cpu_ratios']['True']['median']:.6f}.
All cells use the same exclusive measurement wrappers; instrumentation-off
means738's extra cost counters/progress writes are absent, with the pinned
source file unchanged. Unmodified555 now takes median **{s1['unmodified555_wall_median']:.3f}s wall**,
compared with its recorded12.8s tiny median. The frozen branch yields
**{s1['cause']}**, rather than inferring a historical CPU residency.

CODE_DIFF.patch enumerates every SAT-copy change: cost counters, timestamps,
progress saves, refinement/block timing and extra result fields. Constraint
translation and SAT decisions are otherwise unchanged. Both dependency encoder
files are byte-identical. STATIC_AUDIT.json lists adapter differences: physics
shim versus historical imports, cached history, scipy import, atomic output,
and unused seed arguments. The555 post-SAT validator hardcodes F size floor(N/2);
738 allows packet-specific sizes. Before production, the owned validator was
parameterized to require exactly packet.params.f, including saved732's F=A=3.
A saved legal key passes independent physical replay and the wrong-size mutant
is rejected. This corrects an acceptance adapter; the finite CNF already admits
that key, and no production value or legal encoder assignment changed. ENVIRONMENT files agree on Python/OR-Tools and one
worker.555 reports a denied nice request;738 records nice10. Neither records
per-core execution or affinity, so neither establishes555's core class. No
historical load or core assignment is claimed as an identified cause.

Before factorial ratios were consumed, faulty real code added redundant CNF
builds and redundant native solves. DETECTION_CONTROL.json records layer CPU
ratios **3.027× for CNF** and **2.187× for solving**, and identifies both intended
layers; catalogue identity is retained.
Calibration uses a frozen integer loop and native SHA256 workload before and
after every matched run. Its values and CPU/wall seconds are in FACTORIAL_ROWS.
The initial two-packet plan was amended before any factorial ratio/run to six
distinct matched packet blocks, based on the single current smoke cost; this
post hoc scheduling choice preserves all label definitions. Remaining full12
identities finish before production and are recorded separately. The loop restart
lost its tool session after18 completed rows; its computational controller
continued to21 rows, then stopped at its conservative42.4-minute cutoff. The
remaining three repetitions and remaining identities were finished as delayed
preproduction controls. STAGE_TIMING.json retains the windows without claiming
that all Stage1 work met its45-minute limit.

## Equivalent direct encoder

Stage2 is **{s2['status']}**. The candidate is post hoc. It bypasses OR-Tools
construction and protobuf access through a finite Python record builder and
the exact one-hot CNF emitter. THEORY.md proves equality of legal keys and
canonical positive-source classes, retaining restricted growth, unused-reader
ordering, the same read horizon and lazy refinements. Exact catalogue identity
includes completion and reduced exact Fraction source likelihoods. Saved732
source likelihoods are reconstructed as A_weight/class_mass, not compared with
prior-weighted posterior masses. Empty complete tiny controls remain empty;
a time cap never counts as an empty catalogue.

Encoding CPU gains for the two matched fixtures are
{', '.join(str(r['tag'])+': '+fmt(r['gain'])+'×' for r in s2['speed'])}.
Initial finite-relation identity, all12 tiny catalogues, all relied-on legacy
code/instrumentation paths, seed replay and physical replay are checked before
production. Direct P2 remains an incremental Glucose discovery enumerator;
UNSAT after blocks is not an independently verified proof certificate.

## Discovery and certification costs

Worker timestamps follow legal witness construction, independent moving-card
replay, historical replay/decode, and exact positive-source scoring. They include
imports; external inclusive wall times additionally include interpreter launch
and teardown, which differ by a small startup/exit residual. Output hashes are sealed before planted grading;
N11 grading starts only after all eight workers end. G uses one global best
alphabet alignment and the exact integer98% boundary. Source-positive legal
classes are discovery outputs, not readable named plaintext recovery.

'''+tablemd+'''
Complete cases have exact measured layer costs. Capped cases retain the last
progress snapshot, active layer and unresolved wall/CPU intervals. No missing
elapsed time is silently assigned to search or certification. No first useful
class means no after-useful share; UNKNOWN catalogues cannot establish absence.
The saved732 sample uses four SHARED and four TAIL125-character packets. The
saved records have no per-packet language field; a language balance is therefore
not available, and no language-stratified result is inferred.

The N11 label uses738's frozen precedence and cutoffs unchanged. Six of eight
useful discoveries are required for FIRST_CLASS_USEFUL, or COST_IN_CERTIFICATION
when the median complete-N9 after-useful wall share exceeds one half. At most
two gives DISCOVERY_CAPPED. A G≥98% class in this audit supplies no owner-gate
pass or Eye authorization. All label branches, including N9 stop and NOT_RUN,
were rehearsed through the real serialized finalizer, renderer and adapter.

## Scale, with censoring

'''
    for event,f in fits.items():text+=f"For {event}, {f['exact']} exact and {f['censored']} censored packet times enter a report-only log-CPU versus N scenario. N13 conditional lognormal-median forecast: **{fmt(f['N13_parametric_median'])} CPU s**, whole-case bootstrap95% **{f['bootstrap95']}** ({f['bootstrap_nonconverged_or_boundary']} numerical-boundary/nonconverged bootstrap fits). Cap-aware upper: **{f['cap_aware_upper']}**.\n\n"
    text+='''The bootstrap resamples whole packets within N, with fixed seed744500000.
Censored packets enter the lognormal likelihood as survival probabilities at
their observed CPU lower bounds. The finite forecast is conditional on that
parametric extrapolation; it supplies no distribution-free finite upper bound.
Length and swap multiplicity vary with N, so these fits are descriptive,
confounded extrapolations rather than isolated scaling laws. Complete empty
controls have no first-class event and are excluded from that event's fit.
N83 is72 sites beyond N11 and has A27/30 rather than A3. No N83 runtime is a
finding of this study.

'''
    cc=scale['cheap_check_count'];text+=f"The unpruned N9/A3/m1 upper enumeration menu is {cc['N9_A3_m1_containing_first_reader']:,} key checks (2^{cc['log2']:.3f}), below2^40: choose(8,2)×9!×choose(9,2)^3. Each full check still has physical/source work. This was already a small finite toy menu, not a new N13/N83 reduction or a bound on SAT conflicts.\n\n"
    text+='''## Controls, repairs and preservation

CONTROL_CHECKLIST.json marks every verdict consumer DONE before Stage3, with
receipt hashes. Faulty consumers cover double-counted layer time, pre-replay
class timestamps, unaligned grading, cap-as-empty and the exact98% boundary
(1007/1027 passes;1006 fails, with49/50 and48/50 toy checks). One generic
coherence auditor rejects inconsistent serialized finalizer fixtures. Every
accepted class physically re-encrypts through the separate moving-card routine.
Eight seed replays and all original input pins are checked; any additional
N11 regeneration is in N11_SEED_REPLAY.json.

REPAIR_LOG.json lists all changes to wiring, control strength and formatting.
No missing class may be repaired into success: any legal key exclusion is an
immediate FAILED_CONTROL. TABLE_REBUILD.json rebuilds all tables from serialized
rows in an initially empty owned directory and compares canonical JSON and
Markdown bytes. DESCRIPTIVE entries completed after first production are
explicitly marked LATE_DESCRIPTIVE. Generated bulk and copied source snapshots
remain ignored and pinned in GENERATED_MANIFEST.json. REPRODUCE.md gives entry
points. No global install, game, private fixture, historical Eye answer, login,
external research posting/contact, other-process intervention, settings or
power/event-log access occurred. No helper remains at final closeout.

'''
    label=s4['label'];nexttask='Change the discovery method before another larger-budget run.' if label in ['DISCOVERY_CAPPED','NOT_RUN'] or data['stage3']['label']=='DISCOVERY_CAPPED_AT_N9' else 'Run first-class-only P2 at N13, dropping exhaustion as a precondition.'
    return text+'NEXT: '+nexttask+'\n'

def main():
    clock('report_before');data=load_data();value,md=tables(data);save('REPORT_DATA.json',data);save('TABLES.json',value);(ROOT/'TABLES.md').write_text(md)
    dest=ROOT/'generated/table_rebuild';assert not dest.exists() or not any(dest.iterdir()),'rebuild directory must start empty';dest.mkdir(parents=True,exist_ok=True)
    disk=read('REPORT_DATA.json');v2,m2=tables(disk);(dest/'TABLES.json').write_text(json.dumps(v2,sort_keys=True,indent=2)+'\n');(dest/'TABLES.md').write_text(m2)
    assert json.loads((dest/'TABLES.json').read_text())==value and (dest/'TABLES.md').read_bytes()==(ROOT/'TABLES.md').read_bytes()
    report=render(disk,m2);note=ROOT.parents[1]/'notes/DISCOVERY_RUNTIME_COST_20261030.md';note.write_text(report);(dest/'report.md').write_text(render(read('REPORT_DATA.json'),tables(read('REPORT_DATA.json'))[1]));assert note.read_bytes()==(dest/'report.md').read_bytes()
    save('TABLE_REBUILD.json',dict(status='PASS',initially_empty=True,canonical_json=True,markdown_bytes=True,report_bytes=True,checkpoint=clock('report_checkpoint')))
    pending=ROOT.parents[1]/'notes/pending/step744_IDEAS_ROWS.md';pending.write_text(f"|Step|Tier|Idea|Outcome|Evidence weight|Report|\n|---|---|---|---|---|---|\n|744|1|Locate P2 discovery slowdown and separate first-class from exhaustion cost|{data['stage1']['cause']}; direct encoder {data['stage2']['status']}; N11 {data['stage4']['label']}|0; synthetic solver audit|[Report](../DISCOVERY_RUNTIME_COST_20261030.md)|\n\nThe matched P2 paths were timed by layer, and an equivalent direct CNF encoder was checked on the saved tiny catalogues before synthetic scale trials. No readable unknown text appeared and no Eye data or recovery gate was used.\n")
if __name__=='__main__':main()
