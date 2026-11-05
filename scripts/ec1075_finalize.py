"""Finish reviewed prose and metadata without replaying any consumed census."""
from ec1075_common import *
def main():
 clock('final_review_start');r=read(R/'RECOUNT1075.json');assert len(r['unique_eye_parents'])==12;assert set(r['unique_eye_parents'])==set(r['all_eye_attempts_including_caps']);assert len(r['caps'])==1
 for m in r['unique_eye_parents']:
  e=read(R/f'{m}_EYE1075.json');assert e['legal_keys']==0 and e['verdict']=='EYE_EMPTY';assert e['call']['lo']==0 and e['call']['hi']==DOMAINS[m];assert read(R/f'{m}_GATE1075.json')['passed'];assert read(R/f'{m}_EYE_ACCESS1075.json')['runs']==1
 assert not(R/'W13C5_EYE_ACCESS1075.json').exists();condition=read(R/'W13C5_CONDITION_EXACT1075.json');assert condition['native']['double_free_nominal_keys']==0 and condition['independent_vector_formula_agrees'];r['separate_source_condition_proof']=pin(R/'W13C5_CONDITION_EXACT1075.json');write(R/'RECOUNT1075.json',r)
 manifest=read(R/'GENERATED_MANIFEST1075.json');manifest['reproduction']=manifest['reproduction'].replace('ec1075_campaign.py1,2,3; ec1075_close.py.','ec1075_campaign.py1,2,3; ec1075_condition.py on unchanged W13C5 source failure; ec1075_delivery.py; ec1075_close.py; ec1075_finalize.py.');write(R/'GENERATED_MANIFEST1075.json',manifest)
 from ec1075_report import render
 render()
 for p in (ROOT/'scripts').glob('ec1075*.py'):ast.parse(p.read_text())
 subprocess.run(['git','diff','--check'],check=True)
 clock('final_review_complete',complete_eye_censuses=12,empty_nulls=104,source_conditioned_empty=1)
 checkpoint('review W13C5 exact source blocker, final scope, null census and next task')
 print(subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),flush=True)
if __name__=='__main__':main()
