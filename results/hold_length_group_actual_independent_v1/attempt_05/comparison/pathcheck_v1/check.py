import json,hashlib,importlib.util
from pathlib import Path
IND=Path('results/hold_length_group_actual_independent_v1/attempt_05/actual_result.json')
PROD=Path('results/hold_length_group_actual_v1/result.json')
DEP=Path('results/hold_length_group_actual_independent_v1/attempt_05/independent_full.py')
ib=IND.read_bytes();pb=PROD.read_bytes();db=DEP.read_bytes();ind=json.loads(ib.decode('utf-8-sig'));prod=json.loads(pb.decode('utf-8-sig'));b=prod['bound']
times={int(x):set(v) for x,v in ind['frame_time_sets'].items()}
spec=importlib.util.spec_from_file_location('own',DEP);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
individual,groups,heavy,light=m.make_tables(times,8)
path=b['individual_path'];mask_union=0;length_total=0;cost_total=0;rows=[]
for L,mask,cost in path:
 if not 1<=L<len(individual):raise AssertionError(('bad length',L))
 if mask_union&mask:raise AssertionError(('designated repeated',mask))
 mask_union|=mask;length_total+=L;cost_total+=cost
 cell=individual[L][mask]
 if cell!=cost:raise AssertionError(('table cell mismatch',L,mask,cell,cost))
 rows.append({'length':L,'mask':mask,'designated_labels':[heavy[i] for i in range(len(heavy)) if mask>>i&1],'cost':cost,'independent_table_cell':cell})
full=(1<<len(heavy))-1
if length_total!=len(times) or mask_union!=full or cost_total!=b['individual_bound']:raise AssertionError(('path coverage/sum mismatch',length_total,mask_union,cost_total))
r={'status':'PASS_PATH_VALIDITY_ONLY','independent_result_sha256':hashlib.sha256(ib).hexdigest(),'producer_result_sha256':hashlib.sha256(pb).hexdigest(),'independent_dependency_sha256':hashlib.sha256(db).hexdigest(),'path':rows,'checks':{'table_cells_match':len(rows),'cycle_positions_covered':length_total,'nondesignated_positions':len(times)-len(heavy),'designated_labels_covered_once':mask_union==full,'cost_sum':cost_total,'baseline_bound':b['individual_bound']},'scope':'Each producer baseline path entry is valid against the independently rebuilt individual table; the independent frozen actual result did not retain a baseline path, so this is not path equality or an independently recomputed minimum.'}
Path('results/hold_length_group_actual_independent_v1/attempt_05/comparison/pathcheck_v1/result.json').write_text(json.dumps(r,indent=2)+'\n',encoding='utf-8')
print(json.dumps(r,indent=2))
