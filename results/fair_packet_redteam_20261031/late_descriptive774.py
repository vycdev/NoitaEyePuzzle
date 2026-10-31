print('774_LATE_DESCRIPTIVE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common774 import *
from collections import defaultdict,Counter
import statistics
clock('late_descriptive_before')
# Complete the DESCRIPTIVE historical ledger using lane1 streams, without copying bulk.
# Step425 bulk exists in lane1 but was absent locally at the Stage0 checkpoint.
old=read('SHAPE_LEDGER.json');by={r['tag']:r for r in old};lane1=Path('/Users/vycdev/code/NoitaEyePuzzle/results/ciphertext_only_n11_v4_20261030');added=[]
for path in sorted((lane1/'generated/solver').glob('packet*.input.json')):
 pk=json.loads(path.read_text());tag=str(pk.get('tag',pk.get('id',path.name.split('.')[0].replace('packet',''))));sh=shape(pk)
 if tag not in by:by[tag]=dict(tag=tag,**sh,origins=[str(path)],outcomes=[]);added.append(tag)
# Recount only the requested prior studies' committed row files.
roots=[REPO/'results/ciphertext_only_n11_v4_20261030',REPO/'results/discovery_runtime_cost_20261030',REPO/'results/first_class_ladder_20261030',OLD,REPO/'results/solver_portfolio_eye_20261031',REPO/'results/lazy_deck_search_20261031']
extra=[];parse_errors=[]
def walk(x,path):
 if isinstance(x,dict):
  tag=x.get('tag',x.get('id',x.get('packet')))
  if tag is not None and str(tag) in by and any(k in x for k in ['first_class','first_class_cpu','first_cpu','status','complete','classes','return_status','pipeline_complete','distance','G','plant_equivalent','DL_classes','DL_full']):
   keep={k:v for k,v in x.items() if not isinstance(v,(list,dict)) and k in ['tag','id','status','return_status','complete','first_class','first_class_cpu','first_cpu','found_cpu','found_seconds','cpu','cap','method','backend','classes','distance','pipeline_complete','cell','miss','seconds','G','G_r','changed','plant_equivalent','plant','physical','source_positive','evaluations','DL_draws','DL_classes','DL_full','DL_unique_classes','stage','phase','kind','seed']}
   if 'classes' in keep:keep['classes_kind']='EXACT' if keep.get('complete') is True else 'LOWER_BOUND'
   if 'DL_classes' in keep:keep['DL_classes_kind']='EXACT_OBSERVED_COUNT'
   extra.append(dict(packet=str(tag),receipt=path,**keep))
  else:
   for k,v in x.items():walk(v,path+'#'+str(k))
 elif isinstance(x,list):
  for i,v in enumerate(x):walk(v,path+'#'+str(i))
scientific_names=[
 ['PILOT.json','DEVELOPMENT.json'],
 ['N11_ROWS.json','N9_PILOT_ROWS.json','N9_SAVED_ROWS.json','STAGE2_ROWS.json'],
 ['EYE_ROWS.json','D1_ROWS.json','D2_ROWS.json','A4S4_ROWS.json','M3S4_ROWS.json','D3_ROWS.json','N13_ROWS.json','PILOT_ROWS.json'],
 ['STAGE1_ROWS.json','FRESH_ROWS.json','REFERENCE_SCREEN_ROWS.json','SCREEN_ROWS.json','ORACLE_ROWS.json','BENCH.json','BENCH_COMPLETION.json'],
 ['EYE_ROWS.json','LADDER_ROWS.json','DETECTION_ROWS.json','DOSES_ROWS.json','M6_EYE_ROWS.json','M6_LADDER_ROWS.json'],
 ['RANDOM_FRESH.json','GRADE_ROWS.json','STAGE3_STATUS.json','INSTRUMENT_SUMMARY.json','INSTRUMENT_GATE.json']]
for root,names in zip(roots,scientific_names):
 for path in [root/name for name in names if (root/name).exists()]:
  if path.stat().st_size>2000000:continue
  try:walk(json.loads(path.read_text()),str(path.relative_to(REPO)))
  except (ValueError,TypeError) as exc:parse_errors.append(dict(path=str(path),error=repr(exc)))
assert not parse_errors,parse_errors
for tag,r in by.items():
 merged={objsha(o):o for o in extra if o['packet']==tag};r['outcomes']=list(merged.values())
ledger=sorted(by.values(),key=lambda r:r['tag']);save('SHAPE_LEDGER_LATE_DESCRIPTIVE.json',ledger)
# Flatness is descriptive, and makes no numerical read of the eyes.
k0=read('K0_AUDIT.json');fresh=read('COHORT.json');summary={}
for name,rs in [('historical_open',[r for r in ledger if r['shape']=='OPEN']),('K0_W1_64',[r['shape'] for r in k0]),('fresh_open',[r for r in fresh if r['fresh'] and r['shape']=='OPEN'])]:
 summary[name]=dict(n=len(rs),labels_min=min(r['labels'] for r in rs),labels_median=statistics.median(r['labels'] for r in rs),labels_max=max(r['labels'] for r in rs),largest_share_median=statistics.median(r['largest_share'] for r in rs),smallest_observed_share_median=statistics.median(r['smallest_observed_share'] for r in rs),largest_vs_uniform_median=statistics.median(r['n']*r['largest_share'] for r in rs),smallest_observed_vs_uniform_median=statistics.median(r['n']*r['smallest_observed_share'] for r in rs),label_coverage_fraction_median=statistics.median(r['labels']/r['n'] for r in rs))
save('FLATNESS_LATE_DESCRIPTIVE.json',dict(groups=summary,eyes='owner-stated near-flat, all83 labels; no raw Eye statistic computed',qualification='OPEN only requires >f labels; slow rare crossings can still make highly non-flat packets'))
# Mechanical recipe counts and observed-label bindings, not recovered entropy.
model=load('arithmetic_model774',OLD/'generated/code/model518.py');arith=[]
for cell in ['CLOSED_A4','OPEN_A4']:
 r=next(r for r in fresh if r['fresh'] and r['cell']==cell);pk=packet(r['tag']);p=pk['params'];n,A,m,f=(p[k] for k in ['n','a','m','f']);labels=r['labels'];base=math.log2(math.perm(n,A))+math.log2(math.factorial(n))+A*math.log2(model.transposition_domain(n,m));unrestricted_binding=math.log2(math.perm(n,labels));bank_binding=math.log2(math.perm(f,labels)) if labels<=f else None
 arith.append(dict(cell=cell,tag=r['tag'],observed_labels=labels,without_labelling_support_upper_bits=base,with_observed_labelling_upper_bits=base+unrestricted_binding,with_closed_bank_labelling_upper_bits=base+bank_binding if bank_binding is not None else None,observed_binding_bits=unrestricted_binding,closed_bank_binding_bits=bank_binding,all_initial_deck_bits=math.log2(math.factorial(n)),qualification='Closed-bank explanation conditioned on its bank:5! bindings,6.9069bits. For all legal open-key explanations to closed ciphertext use (11)_5; CLOSED does not certify F is closed. Neither count is an entropy or Eye key-bit reduction.'))
save('BITS_LATE_DESCRIPTIVE.json',dict(packet_arithmetic=arith,K0_recipe_bits_per_letter_8=8*math.log2(83*82//2),K0_scoreboard_12m_actual=96,K0_scoreboard_12m_nominal=192,N83_m16_without_labelling_bits=math.log2(math.perm(83,27))+math.log2(math.factorial(83))+27*math.log2(model.transposition_domain(83,16)),scope='773 reach arithmetic stands; nothing near N83 was searched'))
census_rows=read('CENSUS_UNGRADED.json');assert len(census_rows)==32 and all(r['status']=='COMPLETE' for r in census_rows)
for r in census_rows:assert sha(D/r['output'])==r['output_sha']
forecast=read('STAGE3_FORECAST.json');actual=sum(r['cpu'] for r in census_rows)
save('CENSUS_COST_LATE_DESCRIPTIVE.json',dict(original_first_binding_draw_estimate_cpu=forecast['census_estimate_cpu'],all_binding_component_separately_forecast=False,all_binding_runs=32*64,actual_census_cpu=actual,actual_doubled_cpu=2*actual,primary_doubled_fit_was_already_false=not forecast['worst_case_doubled_fit'],all32_output_hashes_unchanged=True))
repairs=read('REPAIRS.json');repairs.append(dict(stage='post-cohort descriptive accounting',kind='bookkeeping',counted=False,issue='The pre-Stage3 census forecast included320000 first-binding draws but did not separately price2048 all-binding calls and their allocation overhead.',fix='Preserve the original forecast and add actual whole-process census CPU as LATE_DESCRIPTIVE. The doubled primary forecast already failed fit, all32 census output hashes are unchanged, and no budget, class count or verdict threshold changed.',values_changed=False,proof='CENSUS_COST_LATE_DESCRIPTIVE.json'));save('REPAIRS.json',repairs)
save('LATE_DESCRIPTIVE_STATUS.json',dict(added_step425_packets=added,rows=len(ledger),parse_errors=parse_errors,status='LATE_DESCRIPTIVE',weight=0,checkpoint=clock('late_descriptive_checkpoint')))
