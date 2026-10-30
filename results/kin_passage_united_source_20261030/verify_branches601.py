import run601 as R
import literal601 as V
import subprocess
R.clock('before_final_branch_controls');p=R.G/'actual_branch_export.json'
subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(R.P/'branch601.cjs'),str(p)],check=True)
x=R.load(p);assert x['sampler']['status']=='UNKNOWN' and 'certificate' not in x['sampler'];bad=x['impossible'];assert bad['status']=='CONSTRAINT_INFEASIBLE' and V.certificate(bad['c'],bad['certificate'])
R.export([],'BRANCH_',impossible=[{'arm':'KINP-U-E','status':bad['status'],'certificate':bad['certificate']}]);saved=R.load(R.P/'BRANCH_TABLES.json');assert saved['missing_main'] and saved['families']['K0']['KINP-U-E']['n']==0;assert R.canon(saved)==R.canon(R.table(R.reload_rows('BRANCH_'),saved['impossible']))
R.save(R.P/'BRANCH_CONTROLS.json',{'status':'PASS','sampler_cap_UNKNOWN_not_proof':True,'impossible_certificate_literal_pass':True,'actual_export_parsed_json_equal':True,'missing_main_n_zero':True})
R.clock('final_branch_controls_pass')
