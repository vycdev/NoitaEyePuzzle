"""Report-only accounting and empty reconstruction of saved tables."""
from common748 import *
import numpy as np
def mechanical():
 z=load(P/'LEGALITY.json');out={}
 for a in CELLS:
  shape,sigma=a.rsplit('_',1);sigma=int(sigma)/100;out[a]={}
  for A in (27,30):
   m=math.floor(sigma*(41 if shape=='SHUFFLE_LEAK' else A)+.5)
   additions=math.log2(math.comb(41,m)*math.comb(42,m)*math.factorial(m)) if shape=='SHUFFLE_LEAK' else math.log2(math.comb(A,m)*math.factorial(42)//math.factorial(42-m)) if shape=='READER_SPREAD' else 0.
   removed=8*A*math.log2(3403/1722) if shape=='SWAP_CROSS' and sigma==1 else 0.
   out[a][str(A)]=dict(nominal_sigma=sigma,changed_count=m if shape!='SWAP_CROSS' else None,formal_description_bits_added=additions,formal_tape_support_bits_removed=removed,pre_rejection_net_formal_description_bits=additions-removed)
  r=z['rejections'][a];out[a]['rejection']=dict(accepted_letter_tapes=r['accepted'],proposals=r['attempts'],rejected_fraction=1-r['accepted']/r['attempts'],estimated_conditioning_cost_bits_per_letter=math.log2(r['attempts']/r['accepted']),max_attempts_one_letter=r['max'])
 base=z['rejections']['K0'];save('MECHANICAL_BITS.json',dict(status='PASS',arms=out,K0_rejection=dict(**base,rejected_fraction=1-base['accepted']/base['attempts']),no_independent_secret_seed_added=True,formal_choices_not_effective_entropy=True,common_factor_duplicates_not_counted=True,no_Eye_bits_removed=True))
def saved_rebuild():
 import saved748 as S
 clock('saved_descriptive_empty_rebuild_before');empty=G/'saved_empty_rebuild';empty.mkdir(exist_ok=False);(empty/'generated').mkdir();S.P=empty;S.G=empty/'generated';S.save=lambda n,x,base=None:I.save(n,x,empty if base is None else base);S.run()
 for n in ('CORNER_LINEAGE.json','SAVED_ORDER.json'):assert load(empty/n)==load(P/n),n
 a=load(empty/'SAVED_GAPS.json');b=load(P/'SAVED_GAPS.json');a.pop('seconds');b.pop('seconds');assert a==b
 save('SAVED_REBUILD.json',dict(status='PASS',all_archived_rows_restreamed=True,all_selected_packets_recounted=True,corner_lineage_all_scopes_equal=True,all_gap_tables_equal=True,canonical_JSON=True,timing_only_excluded=True));clock('saved_descriptive_empty_rebuild_checkpoint')
def law_rebuild():
 from law748 import prediction
 clock('law_descriptive_empty_rebuild_before');empty=G/'law_empty_rebuild';empty.mkdir(exist_ok=False);pred=list(stream(G/'law_predictions.jsonl'));z=load(P/'KEY_LAW_LEVEL.json');new=copy.deepcopy(z)
 for lang in ('en','fi'):
  xs=[r['total'] for r in pred if r['language']==lang];k=sum(x<150 for x in xs);ci=I.cp(k,len(xs));new['results'][lang]=dict(n=len(xs),fraction_below150=event(k,len(xs)),bits=-math.log2(k/len(xs)) if k else 'INF_POINT_ESTIMATE',bits95=[-math.log2(ci[1]),-math.log2(ci[0]) if ci[0] else 'INF'],predicted_total=dict(**dist(xs),mean=statistics.mean(xs)))
 opp=np.array([sum(max(0,n-g) for n in L) for g in range(2,65)]);pmean=np.mean([r['p'] for r in pred],axis=0);new['results']['pooled']['predicted_gap_means']=(pmean*opp).tolist();new['results']['pooled']['predicted_total']=float(pmean[:11]@opp[:11]);assert new==z;save('KEY_LAW_LEVEL.json',new,empty)
 frequency=load(P/'FREQUENCIES.json');by=collections.defaultdict(list)
 for q in stream(G/'dose_prediction_keys.jsonl'):
  lang='en' if q['A']==27 else 'fi';pi=np.array(frequency[lang]['pi']);p=prediction(q['key'],pi);by[q['id'],lang].append(float(np.array(p[:11])@opp[:11]))
 zz=load(P/'PREDICTIONS.json');out=copy.deepcopy(zz);out['level']={a:{lang:dict(**dist(by[a,lang]),mean=statistics.mean(by[a,lang])) for lang in ('en','fi')} for a in ['K0',*CELLS]};assert zz==out;save('PREDICTIONS.json',out,empty)
 byid={r['trial']:r for r in pred};checked=0;hashes=set()
 for q in stream(G/'law_keys.jsonl'):
  lang='en' if q['A']==27 else 'fi';p=prediction(q['key'],np.asarray(frequency[lang]['pi']));assert p==byid[q['trial']]['p'];checked+=1;hashes.add(q['key_hash'])
 save('LAW_REBUILD.json',dict(status='PASS',canonical_key_law_and_prediction_tables=True,all8192_fixed_key_matrix_powers_recomputed=checked==8192,keys=checked,distinct_key_hashes=len(hashes),empty_directory=str(empty.relative_to(ROOT))));clock('law_descriptive_empty_rebuild_checkpoint')
def control_final_audit():
 from final748 import state
 z=state();missing=[i for i in z['items'] if i['class']=='VERDICT' and i['status']!='DONE'];assert not missing
 for item in z['items']:
  if item['class']=='VERDICT':assert sha(P/item['receipt'])==item['sha256'],item['name']
 save('FINAL_CONTROL_AUDIT.json',dict(status='PASS',unfinished_verdict_entries=0,verdict_entries=sum(i['class']=='VERDICT' for i in z['items']),repair_counts={k:len(v) for k,v in z['repairs'].items()},ledger=pin(P/'CONTROL_LEDGER.json'),finalizer_reads_sealed_ledger=True))
def run():
 mechanical();saved_rebuild();law_rebuild();control_final_audit()
 save('UNBUILT_IDEAS.json',dict(ranked_by='cheapness times plausibility',ideas=[dict(rank=1,idea='Isolate shuffle leakage with the original accepted K0 swap tapes held fixed; reject only unsafe shuffle/bank changes and measure its rejection cost before source blocks.'),dict(rank=2,idea='Attribute predicted short/long returns to per-key invariant components and nonstationary modes using saved key matrices; no source change or Eye fit.'),dict(rank=3,idea='Compare probability-mass-balanced reader spread to the count-balanced dose using the same pinned frequency table, exact rejection, and no new source.')]))
 import scipy
 save('ENVIRONMENT.json',dict(python=sys.version,numpy=np.__version__,scipy=scipy.__version__,platform=sys.platform,threads={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE')},python_executable=sys.executable,own_nice=os.getpriority(os.PRIO_PROCESS,0)))
 clock('all_descriptive_rebuilds_checkpoint')
if __name__=='__main__':run()
