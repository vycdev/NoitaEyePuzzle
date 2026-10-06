import importlib.util,json,hashlib,time
from pathlib import Path
IND=Path('results/hold_length_group_actual_independent_v1/attempt_05/actual_result.json')
PROD=Path('results/hold_length_group_actual_v1/result.json')
SRC=Path('scripts/hold_length_group_screen.py')
DEP=Path('results/hold_length_group_actual_independent_v1/attempt_05/independent_full.py')
EXPECTED_IND='ad8bf5c7cab0040ef7c4591468daf0972e5c9a5b5c256b981bf33f70b2922707'

def main():
 t=time.monotonic();ib=IND.read_bytes();pb=PROD.read_bytes();sb=SRC.read_bytes();db=DEP.read_bytes()
 ih=hashlib.sha256(ib).hexdigest();ph=hashlib.sha256(pb).hexdigest();sh=hashlib.sha256(sb).hexdigest()
 if ih!=EXPECTED_IND:raise ValueError('frozen independent result changed')
 ind=json.loads(ib.decode('utf-8-sig'));prod=json.loads(pb.decode('utf-8-sig'));bound=prod['bound']
 itimes={int(x):sorted(v) for x,v in ind['frame_time_sets'].items()};ptimes={int(x):sorted(v) for x,v in prod['time_sets'].items()}
 times_equal=itimes==ptimes
 spec=importlib.util.spec_from_file_location('own_fullscale',DEP);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 times={x:set(v) for x,v in itimes.items()};individual,groups,heavy,light=m.make_tables(times,8)
 pi=bound['individual_tables'];pg=bound['group_tables'];ind_equal=0;ind_valid=0;ind_total=0;group_equal=0;group_valid=0;group_total=0;group_valid_ind=0;group_valid_prod=0;diffs=[]
 for L in range(1,len(times)+1):
  for mask in range(1<<len(heavy)):
   a=individual[L][mask];b=pi[L][mask];ind_total+=1
   if a is not None:ind_valid+=1
   if a==b:ind_equal+=1
   else:
    if len(diffs)<20:diffs.append({'type':'individual','L':L,'mask':mask,'independent':a,'producer':b})
  for r in range(1,len(times)//L+1):
   for mask in range(1<<len(heavy)):
    a=groups[L][r][mask];b=pg[L][r][mask];group_total+=1
    if a is not None:group_valid_ind+=1
    if b is not None:group_valid_prod+=1
    if a is not None and b is not None:group_valid+=1
    if a==b:group_equal+=1
    elif len(diffs)<20:diffs.append({'type':'group','L':L,'copies':r,'mask':mask,'independent':a,'producer':b})
 # Canonicalize paths: independent group path stores label list; producer encodes subset masks.
 ihidx={x:i for i,x in enumerate(heavy)}
 def mask_labels(mask):return [heavy[i] for i in range(len(heavy)) if mask>>i&1]
 ind_group=[(x['length'],x['copies'],x['designated_labels'],x['floor']) for x in ind['group_path']]
 prod_group=[(x[0],x[1],mask_labels(x[2]),x[3]) for x in bound['group_path']]
 group_path_equal=ind_group==prod_group
 group_path_cover={'no_duplicate_lengths':len({x[0] for x in prod_group})==len(prod_group),'positions':sum(L*r for L,r,_,_ in prod_group),'designated_once':sorted(x for _,_,hs,_ in prod_group for x in hs)==sorted(heavy),'cost_sum':sum(x[3] for x in prod_group),'bound':bound['grouped_bound']}
 # Per-body frame sequences and baseline path were not retained independently; do not reconstruct from the input.
 baseline_path_saved=any(k in ind for k in ('baseline_path','individual_path'))
 producer_baseline_path=bound['individual_path']
 baseline_path_summary={'independent_path_retained':baseline_path_saved,'producer_path_entries':len(producer_baseline_path),'producer_path_cost_sum':sum(x[2] for x in producer_baseline_path),'producer_baseline_bound':bound['individual_bound'],'producer_path_sum_valid':sum(x[2] for x in producer_baseline_path)==bound['individual_bound']}
 frames_saved=any(k in ind for k in ('frames','body_details','extracted_positions'))
 return {'status':'PASS' if times_equal and ind_equal==ind_total and group_equal==group_total and ind['baseline_bound']==bound['individual_bound'] and ind['grouped_bound']==bound['grouped_bound'] and heavy==bound['designated'] and group_path_equal else 'MISMATCH','independent_result_sha256':ih,'producer_result_sha256':ph,'producer_source_sha256':sh,'independent_implementation_sha256':hashlib.sha256(db).hexdigest(),'comparisons':{'frame_time_sets_match':times_equal,'frame_time_labels':len(itimes),'individual_table_cells_equal':ind_equal,'individual_table_cells_compared':ind_total,'individual_valid_cells':ind_valid,'group_table_cells_equal':group_equal,'group_table_cells_compared':group_total,'group_valid_cells_independent':group_valid_ind,'group_valid_cells_producer':group_valid_prod,'designated_order_equal':heavy==bound['designated'],'nondesignated_order_equal':light==bound['rest'],'baseline_bound_equal':ind['baseline_bound']==bound['individual_bound'],'grouped_bound_equal':ind['grouped_bound']==bound['grouped_bound'],'group_path_equal':group_path_equal,'canonical_group_path_independent':ind_group,'canonical_group_path_producer':prod_group,'group_path_cover_checks':group_path_cover,'baseline_path':baseline_path_summary,'per_body_frame_sequences_independently_retained':frames_saved,'per_body_frame_sequences_producer_count':len(prod['frames']),'per_body_frame_sequences_comparison':'NOT_AVAILABLE: independent frozen result retained pooled time sets and per-body sequences were not saved; no input reread per instruction.'},'first_mismatches':diffs,'scope':'Artifact comparison from frozen independent time sets and producer artifact. No actual input reread and no solver invocation beyond deterministic table recomputation from saved time sets; no actual run repeated. Baseline path/per-body sequence limitation disclosed.', 'elapsed_seconds':time.monotonic()-t}
if __name__=='__main__':
 r=main();Path(__file__).resolve().parent.joinpath('comparison.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8');print(json.dumps({'status':r['status'],'comparisons':r['comparisons'],'hashes':{k:r[k] for k in ('independent_result_sha256','producer_result_sha256','producer_source_sha256')},'elapsed':r['elapsed_seconds']}))
