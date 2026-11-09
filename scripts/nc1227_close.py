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
 from nc1227_publish_report import render
 render()

def finish():
 clock('closeout',True);assert not(R/'ALERT1227.json').exists(),'READABLE_CANDIDATE_REQUIRES_REVIEW';manifest();nexttask='Develop dihedral-specific conflict certificates for the remaining six-cell near-copy question, using a unreserved Finnish public source.'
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
 rows+='|NC1227-POWER|Fresh localizable near-copies separate small faults from nulls.|42/42 independent small-puzzle optima agree;57individual conflict cores and a full reflection pass;200plants per group/pool and200clause-pattern nulls per group. Bounds and physical-null limitation retained in report.|\n|NC1227-TAIL|Mixed-window overlap and released-copy CARRY legality.|Mixed zero-release INFEASIBLE 767.393s. CARRY with all196targets/515copyclauses released: EyeUNSAT924.583s, parentsUNSAT883.813/380.943s;126opening/maskties remain. Mixed at unknown best homogeneous cost1..186 is SAT by containment;0extra search calls.|\n'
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
