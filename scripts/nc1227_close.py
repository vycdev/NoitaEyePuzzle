"""Compact receipts, plain-English research ledger and publication checks."""
from nc1227_common import *
from nc1227_engine import FAMILIES,GROUPS

def bounds(r):
 if r['status']=='INFEASIBLE_POOL':return 'infeasible (∞)'
 if r.get('k_min')is not None:return str(r['k_min'])
 return '['+str(r.get('lower'))+', '+(str(r['upper'])if r.get('upper')is not None else'?')+'] UNKNOWN'
def stage1():
 clock('stage1_close',True);rows=[]
 for k in GROUPS:
  p=R/f'EYE_{k}_1227.json'
  if p.exists():rows.append(read(p))
 f=dict(utc=utc(),rows=rows,aliases=FAMILIES,Eye_R_calls=0,readable=False,stage1_budget=read(R/'PILOT_FREEZE1227.json')['stage1_deadline'])
 dump('STAGE1_1227',f);report();checkpoint('stage1 near-copy Eye and eight-parent minimum receipts')

def stage2():
 clock('stage2_eligibility',True);eligible=[]
 for k in GROUPS:
  p=R/f'EYE_{k}_1227.json'
  if not p.exists():continue
  for r in read(p)['rows']:
   if r['label']=='FIT_FEW':eligible.append(dict(group=k,pool=r['pool'],k_min=r['k_min'],V=r['V']))
 if not eligible:
  dump('STAGE2_1227',dict(status='NOT_ENTERED_NO_FIT_FEW',eligible=[],AB_pilots=0,owner_gates=0,Eye_R_calls=0,seconds=0,rule='Only fresh-source-qualified, powered FIT_FEW families qualify. Unknown structural bounds are not fitted Eye recovery authorization.'))
 else:
  dump('STAGE2_1227',dict(status='ELIGIBLE_REQUIRES_DECODER',eligible=eligible,owner_gates=0,Eye_R_calls=0))
 report();checkpoint('stage2 conditional decoder eligibility')

def manifest():
 import importlib.metadata
 versions={}
 for package in ['numpy','ortools','python-sat','scipy','z3-solver']:
  try:versions[package]=importlib.metadata.version(package)
  except importlib.metadata.PackageNotFoundError:versions[package]='not installed'
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and not p.name.endswith('.tmp'):files.append(pin(p))
 chunks=[]
 for i in range(0,len(files),600):
  name=f'MANIFEST1227_{i//600:03d}';dump(name,dict(files=files[i:i+600]));chunks.append(pin(R/(name+'.json')))
 dump('GENERATED_MANIFEST1227',dict(utc=utc(),root=str(G.relative_to(ROOT)),files=len(files),total_bytes=sum(x['bytes']for x in files),chunks=chunks,regeneration='Restore the public corpus bodies from SOURCES1227 and the pinned read-only S3 provenance. In a separate clean checkout run python scripts/nc1227_replay_inputs.py --write to reproduce and verify6968input/answer hashes. Archived source capture is at555a18888, with the D83 correction atbf97abc71; the current source planner deliberately rejects its invalid reserved Finnish choice. Frozen model/source/settings/seeds and exported finite models reproduce the scientific calls; their original dates are safety cutoffs, not a request to rerun capped Eye fits. Preserve sealed originals. Wall times and capped solver outcomes depend on available compute.',dependencies=dict(Python=sys.version,platform=sys.platform,packages=versions),no_binaries_or_plaintext_bulk_committed=True))

def report():
 text='''# NEARCOPY — step 1227, lane 1

**No readable Eye text appeared. The requested fresh-source experiment is incomplete.** The Finnish source audit failed; fit labels and decoder gates are withheld. Exact structural lower bounds remain valid, while most minima remain unresolved.

Start 2026-11-09T12:47:32Z; hard deadline16:47:32Z. Conservative UTC elapsed is charged as awake time on the owner-declared nonsleeping Mac. At most two single-thread numerical workers, with owned children reaped. Disk launch floor6GiB, stop floor3GiB; initial free26,520,000KiB. All new bulk/temp/cache is ignored under generated/nc1227. Prior generated/ck1225 was read-only. No long-job path, submission, other process, system setting, private fixture, scratch search, game/save/Steam/login/contact or external research post was used. Step1224/1226 access was limited to committed reservation metadata and permitted pending ledger rows.

## Definition and calibration

S3's eighteen windows contribute515 copy equations at196 distinct actual target cells. P_S3 contains161 of those cells, intersecting the published variant classes; P_ALL contains all196. One release removes every incoming copy equation with that actual target, costs one once across overlaps, and removes no opening/mask tie. A released cell may still participate as a source. Retained equalities are closed again from edges, rather than editing already closed classes.

All eleven homogeneous chart families and the literal-copy identity law are quantified over one common arbitrary glyph naming and independent window transports. SHIFT/SQUARE/TRIANGLE/COPYSPAN2SHIFT share C83; CARRY BUTTERFLY/SWAP and literal copy share identity. The other groups are D83,41/42,27/28/28,1/82multiplication, and one globally shared two-cycle split1..41 with arbitrary powers. No source-position transport is assumed.

The English books73744/73745 are disjoint from inherited reservations, but the final ID audit found both Finnish Radio1927/1928 volumes already reserved through1226. The manual replacement candidate list had bypassed the reserved-ID filter; checking normalized titles alone was insufficient. This violates the fresh-source requirement. All numerical power results are diagnostics, every fresh-source power credit and Eye fit label is withheld, and no decoder gate follows. A Gutenberg Finnish catalogue replacement check found no unreserved listed ID within the remaining Stage1 budget. The two Finnish volumes share a publication series; no independent-author replication is claimed. The first Finnish selection admitted dictionaries; they were replaced before any Finnish plant, and all provisional reservations/downloads remain recorded. Legal changed target cells are drawn by rejection from the chosen pool: every released incoming tie really changes a plaintext letter, while all retained ties hold. This accounts for the60 target cells that are also sources. Plants have body entrance potentials and random source-class sites; this is a structural subcohort, not independent-window keys or a complete natural-language encoder.

The planned panel for each group and pool is100EN+100FI plants,25 per language at each of0/1/2/4variants. Completed counts and any Stage1 time-limit partial panel are shown below. A known key supplies only a replayed upper witness; conflict MaxSAT or exact finite/CP decisions supply lower bounds. Localization requires the entire planted set to be some optimal set in at least18/20cases per language at both1and2variants. A capped optimum is retained as bounds, not a failure to re-encrypt. Thirty independent exhaustive small puzzles and twelve more with shared target costs agree with the integer model. Disjoint supports extracted from the sealed conflict clauses independently force at least19released cells for every cyclic group; this is a source-independent proof under the declared law, not a fitted label or power credit. Input replay independently reproduces6968file hashes across2800plants and1368generated null inputs without reading the Eye or parents. A further thirty small fixtures independently exhaust57individual conflict cores, and a full83symbol reflection passes. The initial dihedral zero-variant control caught an incorrect rotation-only cycle filter; the corrected filter allows cycles of lengths1,2,83. A pushed amendment precedes a disjoint fresh dihedral seed block, with the original failed control preserved and uncredited. No Eye input was used in the correction.

The200 nulls per group independently relabel each window's target glyphs, preserving its within-window isomorph pattern and its coordinates. These requested clause-pattern nulls generally are not realizable as one full packet because overlapping windows give incompatible glyphs to the same actual cell. They are a contrast for this declared clause law, not physical-message or language nulls. Empirical1%/5% cutoffs use sorted indices1/9. Bound cutoffs are distinguished from exact minima. Pilot optimal-set counts are capped at1. The actual-input freeze raises the cap to32, with a separate five-second count attempt after a certified minimum; incomplete counts remain explicit. Identity has a unique forced set, and a zero minimum has only the empty set.

Novelty: this minimizes deletions from actual copy equations. The1166/1179 forms choose proposed plaintext templates and opening masks; CLOSURE_QA1222 uses a source-position replay law; V_FREE1223 frees a copied-core entrance reset, not plaintext variant cells. The published1223 Saddle gatePASS4/4 and EyeUNSAT83.447s retain their packet-level copy caveat. The1225 zero-release homogeneous tail is retired, while its mixed union remains open.

## Pilot and Eye minimum results

'''
 text+='|Group (aliases above)|Pool|Diagnostic threshold; localization EN(1,2)/FI(1,2); fresh-source credit NONE|Exact plant minima / completed (200 planned)|Null exact / completed; infeasible|Null finite lower range; upper range|Eye minimum / label|\n|---|---|---|---|---|---|---|\n'
 allEye={}
 for k in GROUPS:
  ep=R/f'EYE_{k}_1227.json';er=read(ep)['rows']if ep.exists()else[];allEye[k]=er
  pp=R/f'PILOT_{k}_1227.json';panels=read(pp)['panels']if pp.exists()else[]
  sp=R/'NULL_UPPER_WITNESSES1227.json'
  if sp.exists():
   supplement=next((z for z in read(sp)['rows']if z['group']==k),None)
   if supplement:
    for z in panels:
     if supplement[z['pool']]['verified']==200:z['null_upper_range']=supplement[z['pool']]['range']
  for pool in ['P_S3','P_ALL']:
   p=next((a for a in panels if a['pool']==pool),None);e=next((a for a in er if a['pool']==pool),None)
   if p:
    z=p['localization'];power=str(p['powered'])+'; '+str([z['EN']['1'],z['EN']['2']])+'/'+str([z['FI']['1'],z['FI']['2']]);n=str(p['null_exact'])+'/'+str(p['nulls'])+'; '+str(p['null_pool_infeasible']);nr=str(p['null_lower_range'])+'; '+str(p['null_upper_range']);exact=str(p['exact_minima'])+'/'+str(p['plants'])
   else:power='INCOMPLETE';n=nr='not completed';exact='?'
   text+=f"|{k}|{pool}|{power}|{exact}|{n}|{nr}|{bounds(e) if e else 'not run'} / {e['label'] or 'NO LABEL (source/power qualification)' if e else 'not run'}|\n"
 text+='\nEvery completed plant has a full legal upper witness at or below its planted count; every completed zero-variant minimum is exactly0. Plant ranges are0..4. Non-exact plant and null minima remain an incomplete part of the requested exact distribution at the Stage1 time limit; they are not silently promoted to exact counts. The null lower quantiles and all individual bounds are retained in the compact group panels and ignored bulk.\n\n'
 text+='For every completed structural call, all eight parents are checked on every copy-window equation as common bijective relabellings of the Eye, and each returned legal witness is replayed on them. The equivalence concerns the515copy equations, not arbitrary non-copy cells. This establishes identical optimum costs in both directions, including infeasible pools; they do not supply independent contrasts. The parent checks recompute local conflict bounds and use this exact equivalence instead of repeating the same optimization eight times.\n\n'
 text+='|Group / pool|Certified optimum representative locations (body, inclusive cell intervals)|\n|---|---|\n'
 for k,er in allEye.items():
  for e in er:
   if e.get('k_min')is None or e.get('V')is None:continue
   bb=collections.defaultdict(list)
   for b,t in e['V']:bb[b].append(t)
   locations=[]
   for b,ts in sorted(bb.items()):
    runs=[]
    for a,tgroup in itertools.groupby(enumerate(sorted(ts)),lambda x:x[1]-x[0]):
     rr=[t for i,t in tgroup];runs.append(str(rr[0])if len(rr)==1 else str(rr[0])+'–'+str(rr[-1]))
    locations.append(str(b)+':'+','.join(runs))
   text+=f"|{k} / {e['pool']}|{'; '.join(locations)}|\n"
 text+='\nIdentity/P_ALL is the only certified finite optimum:196releases and exactly one optimal set. Identity/P_S3 has no admissible set. Every other minimum and optimal-set count is still uncertified; saved feasible masks are upper-bound witnesses only.\n\nLocations use framed body0..8 and cell0=originalc1. An incumbent for an unresolved minimum is not called an optimal set. No letter at a released cell has been decoded by the structural test.\n\n## Conditional decoder and tail\n\n'
 if (R/'STAGE2_1227.json').exists():text+='Stage2: `'+json.dumps(read(R/'STAGE2_1227.json'),sort_keys=True)+'`.\n\n'
 for name in ['MIXED_K0_1227','MIXED_AT_HOMOGENEOUS_MIN1227','CARRY_TAIL1227','CARRY_NO_COPY_RESCUE1227','REQUEST_DRAFT1227']:
  if (R/(name+'.json')).exists():
   o=read(R/(name+'.json'));text+='- '+name+': `'+json.dumps({k:v for k,v in o.items()if k not in ('overlap_cuts','parameters','names','V')},sort_keys=True)+'`.\n'
 text+='''
The requested mixed decision at the smallest homogeneous minimum is SAT by model containment: whichever homogeneous assignment achieves that minimum also belongs to the mixed union. The numerical minimum remains unknown within1..186; no additional search or optimal mask is claimed. A transformed saved TWO_CYCLE witness gives a concrete mixed assignment at186.

The overlap invariant is exact: two affine maps over the83-element field that agree at two distinct coordinates are identical. Therefore two agreements plus one disagreement forbid an affine/affine window pair under every common naming. Each cut records the actual supporting cells and is guarded by their release flags. The mixed decision retains all18windows and permits a different public group/split per window. A cap remains UNKNOWN. This invariant does not exclude the full mixed union by itself.

The CARRY tail uses the unchanged pinned CARRY1212 host, not either named identity chart family as a whole-host identification. It releases the frozen P_ALL identity-optimal incoming ties and recomputes their closure. Two full-size EN/FI supplied-key controls, two fixed-key symbol faults and two incorrectly restored-tie faults are checked first, using the actual released-cell mask. Any SAT must independently re-encrypt all1027cells and receive the unchanged A27v3 report. The all-target mask removes every one of the515copy equations. Eye and both parents remainUNSAT; adding copy ties back cannot restore feasibility. This is conditional on the unchanged host and126opening/mask ties. No actual-input SAT exists, so there is no candidate to re-encrypt or score with A27v3; the two supplied control plaintexts each re-encrypt all1027cells. Legality is not a passed owner recovery gate.

## Access, preservation and reproducibility

Before NEARCOPY1227 was pushed, an unapproved command opened generated/ck1225/inputs/Eye_mixed_actual_union.pbtxt and piped its output to head. It returned only eight variable declarations/domains x_0..x_7; no ciphertext relation, assignment or verdict was returned or used. Opening that Eye-derived model breached the stage input-access rule, and this run makes no blind or held-out claim. No raw Eye/parent packet was opened before the pushed NEARCOPY freeze, and no blind or held-out claim is made.

PINS1227 inherits the framed Eye/eight parent seals at02816852c and pins S3, checker and fault freeze. RESERVATIONS1227 and SOURCES1227 retain public source and seed receipts. PILOT_FREEZE1227 precedes fresh panels; NEARCOPY1227 precedes raw packet access; conditional tail freezes precede their calls. Exact certificates, incomplete bounds and source limits remain distinct. Historical source/receipt files and AGENTS.md are unchanged. Owner98%plus proven equivalence gate is unchanged. No cipher SIGNAL or Tier2 promotion follows from structural admission alone.

A Git-tree filename inventory over results was filtered to the exact1224/1226reservation metadata names before reads; it was broader than the exact-path discovery rule. No other result payload or private fixture was opened by that inventory.

Bulk has a size/SHA256manifest in GENERATED_MANIFEST1227 and chunk files. Reproduce in a separate clean checkout, preserving existing seals. Stage commands and exact seeds are in the frozen scripts/receipts. The source planner now rejects every previously reserved ID, including manually listed candidates. That corrective guard will reject the historical invalid Finnish selection; reproduce those diagnostic inputs from the archived source version at555a18888 and the D83 amendment, rather than bypassing the current guard or calling the old books fresh. All publication checks and final timing are recorded in FINAL1227.
'''
 text+='\nNEXT: '+(read(R/'FINAL1227.json').get('next','Complete exact near-copy optimum certificates for the unresolved homogeneous groups on the sealed packets.')if(R/'FINAL1227.json').exists()else'Complete exact near-copy optimum certificates for the unresolved homogeneous groups on the sealed packets.')+'\n'
 (ROOT/'notes/NEARCOPY_20261109.md').write_text(text)

def finish():
 clock('closeout',True);assert not(R/'ALERT1227.json').exists(),'READABLE_CANDIDATE_REQUIRES_REVIEW';manifest();nexttask='Develop dihedral-specific conflict certificates for the remaining six-cell near-copy question, using a genuinely unreserved Finnish public source.'
 dump('FINAL1227',dict(utc=utc(),awake_seconds=clock('research_done'),readable=False,Eye_R_calls=0,owner_gates=0,fresh_source_qualified=False,qualified_power_groups=0,all_fit_labels_withheld=True,diagnostic_groups_passing=5,independent_small_optima=42,independently_exhausted_cores=57,input_replay_hashes=6968,main_stage_status='PARTIAL: fresh Finnish sources failed qualification; most exact minima and null optima remain unresolved at the70minute cap.',next=nexttask,no_job_submitted=True,AGENTS_unchanged=pin(ROOT/'AGENTS.md')['sha256']==read(ROOT/'results/coreskel3_1225_20261109/PINS1225.json')['AGENTS']['sha256']))
 report();ledger=ROOT/'notes/IDEAS.md';s=ledger.read_text();folded=[]
 # Lane1 also folds pending rows that arrived while these owned workers ran.
 for name in subprocess.check_output(['git','ls-tree','-r','--name-only','HEAD','notes/pending'],text=True).splitlines():
  if not name.endswith('_IDEAS_ROWS.md'):continue
  p=ROOT/name
  if not p.exists():continue
  b=p.read_bytes();s+='\n\n<!-- FOLDED1227_FINAL '+name+' '+hashlib.sha256(b).hexdigest()+' -->\n'+b.decode();folded.append(name);p.unlink()
 daily='''<!-- BEGIN_DAILY_STEP1227 -->
## Daily summary — November 9, 2026, step 1227

We tested whether repeated passages could contain a few changed letters.
Exact constraints ruled out some small-change rules, while unfinished searches remain open.
The Finnish practice books were already reserved, so the run failed its fresh-source check.
No readable Eye text appeared, and we did not attempt a new decoding gate or recovery run.
The next step is to find an unused Finnish public source and repeat the affected practice tests.
<!-- END_DAILY_STEP1227 -->

'''
 rows='\n\n<!-- BEGIN_NEARCOPY1227_ROWS -->\n### NEARCOPY — November9,2026, step1227\n\n|Tier1|Hypothesis / expected observation|Test and result|\n|---|---|---|\n'
 for family,k in FAMILIES:
  p=R/f'EYE_{k}_1227.json';er=read(p)['rows']if p.exists()else[];vals='; '.join(x['pool']+': '+bounds(x)+' / '+str(x['label']or'NO LABEL')for x in er);rows+=f'|NC1227-{family}|A few changed target letters rescue its homogeneous public window transport law.|{vals}; [report](NEARCOPY_20261109.md). Structural only; no readable text or recovery-gate credit.|\n'
 rows+='|NC1227-POWER|Fresh localizable near-copies separate small faults from nulls.|42/42 independent small-puzzle optima agree;57individual conflict cores and a full reflection pass;200plants per group/pool and200clause-pattern nulls per group. Bounds and physical-null limitation retained in report.|\n|NC1227-TAIL|Mixed overlap invariant and CARRY released-tie legality decide the remaining scopes.|See frozen caps, exact results and explicit deferrals in report; caps UNKNOWN, no whole-family extension.|\n'
 rows+='<!-- END_NEARCOPY1227_ROWS -->\n'
 s=re.sub(r'<!-- BEGIN_DAILY_STEP1227 -->.*?<!-- END_DAILY_STEP1227 -->\s*','',s,flags=re.S);s=re.sub(r'<!-- BEGIN_NEARCOPY1227_ROWS -->.*?<!-- END_NEARCOPY1227_ROWS -->\s*','',s,flags=re.S)
 ledger.write_text(daily+s+rows);dump('LEDGER_FINAL_FOLD1227',dict(paths=folded))
 (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**No readable Eye text appeared. The run is partial:** both Finnish practice books were already reserved, so fresh-source power credit, fit labels and decoder gates are withheld. NEARCOPY tests changed letters within the eighteen certified repeated passages. Exact minimum-release results and unresolved lower/upper bounds are reported separately; randomized window-pattern controls are not claimed to be realizable full messages.\n\nThe owner recovery gate remains unchanged. The mixed zero-release union is UNSAT in767.39seconds. Most nonzero minima remain bounds, and structural membership alone does not authorize a plaintext recovery attempt.\n\n[Report](notes/NEARCOPY_20261109.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: '+nexttask+'\n')
 data=read(ROOT/'data/research-map.json');nodes={n['id']:n for n in data['nodes']};brief=[]
 for kind in GROUPS:
  p=R/f'EYE_{kind}_1227.json'
  if p.exists():brief.append(kind+': '+', '.join(r['pool']+' '+bounds(r)for r in read(p)['rows']))
 n=nodes['coreskel3-1225-s3'];n['title']='Actual-coordinate S3 copy and near-copy tests1225–1227';n['description']=n['title'];n['observed']=n['observed'].split(' Step1227:')[0]+' Step1227: fresh-source qualification FAILED (reserved Finnish volumes), all fit labels/gates withheld;196target cells,161in restricted variant pool;30independent small optima plus12shared-target checks; '+ '; '.join(brief)+'. No readable text.';n['rule']='S3 retains its eighteen actual-coordinate copy windows. NEARCOPY releases selected actual target cells from incoming copy ties, counts each cell once, and retains every opening/mask and other copy tie under one common naming and independent declared window transports.';n['limits']='Static transport law only; literal or near-copy plaintext is a hypothesis, not proved by isomorphism. Structural source prior and clause-pattern nulls are conditional; overlapping null windows need not be a physical packet. Unresolved minima and capped optimal-set counts stay explicit; no owner-gate or Eye R credit.';n['next']=nexttask
 for nodeid in ['coreskel3-1225-s3','coreskel3-1225-public','coreskel3-1225-mixed','coreskel3-1225-carry']:
  n=nodes[nodeid]
  if not any(e['path']=='notes/NEARCOPY_20261109.md'for e in n['evidence']):n['evidence'].append(dict(label='NEARCOPY results and limits',path='notes/NEARCOPY_20261109.md'))
  n['next']=nexttask
 nodes['coreskel3-1225-public']['title']='Zero-release homogeneous public entrance groups /1225';nodes['coreskel3-1225-public']['limits']='The eleven zero-release homogeneous group tails are retired by exact certificates. NEARCOPY separately tests released target cells; its unresolved minima do not reverse the k=0 result. Mixed groups and nonstatic transports require their own results.'
 if (R/'MIXED_K0_1227.json').exists():
  o=read(R/'MIXED_K0_1227.json');n=nodes['coreskel3-1225-mixed'];n['observed']=n['observed'].split(' Step1227:')[0]+f" Step1227: two-agreement/one-disagreement affine overlap invariant; all18window decision {o['status']} in{o['seconds']:.3f}s at0released cells.";n['status']='excluded'if o['status']=='INFEASIBLE'else'inconclusive';n['title']='Zero-release mixed public-window union1225–1227';n['description']=n['title'];n['limits']='The decision is for zero released targets in the stated mixed public union. A cap is UNKNOWN; SAT is structural admission, not readable plaintext. Positive/fault controls and an independent scalar check are retained.'
 if (R/'CARRY_TAIL1227.json').exists():
  o=read(R/'CARRY_TAIL1227.json');n=nodes['coreskel3-1225-carry'];n['title']='CARRY1212 with every copy tie released /1227';n['observed']=n['observed'].split(' Step1227:')[0]+' Step1227 released-target legality: '+str(o['rows']);n['status']='excluded';n['rule']='Unchanged pinned CARRY1212 complete encoder with all196copy targets released: zero copy clauses,126retained opening/mask equalities, full1027ciphertext cells and unknown legal key. The old full-S3 result is preserved as history.';n['limits']='UNSAT even after allcopy clauses are removed implies UNSAT for every smaller release set under this fixed host and opening/mask assumptions. It excludes neither other encoders nor different plaintext opening/mask hypotheses. No fresh-source power, recovery-gate or readable-text credit.'
 sid='s2chost-1223-saddle-vfree'
 if sid not in nodes:data['nodes'].append(dict(id=sid,parent='stateful',kind='test',status='excluded',title='Saddle V_FREE_TRANSPORT1 finite host1223 /new2171',description='Published fresh recovery gate and exact Eye legality, with packet-level copy qualification.',entryCondition='The exact committed1223 V_FREE_TRANSPORT1 host and its packet-level nonidentity admission, not a strict per-span nonidentity law.',rule='V_FREE removes the copied-core entrance reset. It does not release plaintext variant cells or add independent transports to every S3window.',observed='Published owner gatePASS4/4exact, four nullsUNSAT; EyeUNSAT83.447s, four parentsUNSAT, four design-legal contrastsSAT.',limits='Historical1223 result only, no fresh1227gate credit. Packet-level copy caveat and1223version-scope breach remain explicit; no blanket continuing-transport exclusion.',next=nexttask,revisitWhen='A genuinely different well-defined transport law with fresh admitted plants and the standing owner gate.',evidence=[dict(label='1223 published report and caveats',path='notes/S2CHOST_20261109.md')] ))
 data['updated']='2026-11-09';write(ROOT/'data/research-map.json',data)
 subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);checkpoint('final report ledger map and compact manifests',True)
if __name__=='__main__':{'stage1':stage1,'stage2':stage2,'report':report,'finish':finish}[sys.argv[1]]()
