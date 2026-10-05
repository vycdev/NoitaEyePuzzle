import importlib.util,json,hashlib,time
from pathlib import Path
HERE=Path(__file__).resolve().parent
IND=Path('results/hold_normalized_independent_v1/actual_result.json')
PROD=Path('results/hold_normalized_actual_v1/result.json')
SRC=Path('scripts/hold_normalized_screen.py')
EXPECTED_SRC='139767b09eb7d75feeda505eebaedb87478c2bba052834acd669d3df5a0cfadf'

def main():
  t=time.monotonic(); iraw=IND.read_bytes(); praw=PROD.read_bytes(); sraw=SRC.read_bytes()
  ih=hashlib.sha256(iraw).hexdigest();ph=hashlib.sha256(praw).hexdigest();sh=hashlib.sha256(sraw).hexdigest()
  if sh!=EXPECTED_SRC: raise ValueError('producer source hash mismatch')
  ind=json.loads(iraw.decode('utf-8-sig')); prod=json.loads(praw.decode('utf-8-sig'))
  itimes={int(k):sorted(v) for k,v in ind['normalized_times'].items()}
  ptimes={int(k):sorted(v) for k,v in prod['time_sets'].items()}
  time_equal=itimes==ptimes
  frame_equal=[b['extracted_positions']==row[1] for b,row in zip(ind['body_details'],prod['frames'])] and [b['name']==row[0] for b,row in zip(ind['body_details'],prod['frames'])]
  spec=importlib.util.spec_from_file_location('independent_moment',Path('results/hold_normalized_independent_v1/attempt_03/independent.py'))
  mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
  old,new,heavy,light=mod.cycle_floors(itimes,8)
  bound=prod['bound']
  old_eq=old==bound['baseline_cycle_table'];new_eq=new==bound['enhanced_cycle_table']
  ibase,bpath=mod.partition(old,len(heavy));inenh,epath=mod.partition(new,len(heavy))
  def path_encode(path): return [[L,mask,cost] for L,mask,cost in path]
  path0=path_encode(bpath);path1=path_encode(epath)
  result={'status':'PASS' if all([time_equal,frame_equal,old_eq,new_eq,ibase==bound['baseline'],inenh==bound['enhanced'],path0==bound['baseline_path'],path1==bound['enhanced_path'],ind['common_prefix_card']==prod['hold'],ind['first_cards']==prod['first_cards'],ind['baseline_floor']==bound['baseline'],ind['all_occupant_floor']==bound['enhanced'],heavy==bound['designated'],light==bound['rest']]) else 'MISMATCH',
   'independent_result_sha256':ih,'producer_result_sha256':ph,'producer_source_sha256':sh,
   'comparisons':{'all_82_time_sets_equal':time_equal,'per_body_extracted_frame_positions_equal':frame_equal,'baseline_cycle_table_cells_equal':old_eq,'enhanced_cycle_table_cells_equal':new_eq,'baseline_cycle_cells_compared':sum(len(row) for row in old),'enhanced_cycle_cells_compared':sum(len(row) for row in new),'baseline_floor':{'independent':ibase,'producer':bound['baseline'],'equal':ibase==bound['baseline']},'enhanced_floor':{'independent':inenh,'producer':bound['enhanced'],'equal':inenh==bound['enhanced']},'baseline_path_equal':path0==bound['baseline_path'],'enhanced_path_equal':path1==bound['enhanced_path'],'designated_labels_equal':heavy==bound['designated'],'nondesignated_labels_equal':light==bound['rest'],'common_prefix_hold_equal':ind['common_prefix_card']==prod['hold'],'first_cards_equal':ind['first_cards']==prod['first_cards']},
   'scope':'Artifact comparison only after independent actual result was frozen. No input reread, producer rerun, or model/solution claim.', 'elapsed_seconds':time.monotonic()-t}
  (HERE/'comparison.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
  print(json.dumps(result,indent=2))
  if result['status']!='PASS': raise SystemExit(1)
if __name__=='__main__': main()
