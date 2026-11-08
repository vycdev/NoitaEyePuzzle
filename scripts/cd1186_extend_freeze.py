"""Seal supplementary original-draw pair bands before any Eye byte is read."""
from cd1186_common import *
def main():
 clock('pair_supplement_before');assert not(G/'inputs/eye_cached.json').exists()
 from cd1186_pairs import main as pairs
 pairs()
 structure={}
 for family in('T0','M1-2','M1-3','M1-6','DK-1','DK-3','DK-10','RK'):
  structure[family]={}
  for lang in('EN','FI'):
   rows=read(G/f'outputs/profile_{family}_{lang}.json')['structure'];structure[family][lang]=dict(main_n=200,main_mask_pass=sum(x['mask']for x in rows[:200]),main_all_forks_pass=sum(x['forks']==36 for x in rows[:200]),power_n=20,power_mask_pass=sum(x['mask']for x in rows[200:]))
 write(R/'STRUCTURE1186.json',dict(families=structure,scope='Known ciphertext opening/mask diagnostics on the already sealed synthetic draws. The main bands are unconditioned on ciphertext mask acceptance; profile compatibility is marginal, not full evidence acceptance.'))
 f=read(R/'FREEZE1186.json');write(G/'pinned/FREEZE1186_before_pair_supplement.json',f)
 from cd1186_model import config
 exports=[];pp=read(R/'PILOT_INPUT_SEAL1186.json')['packets']
 for r in(2,3,6):
  for i,item in enumerate(pp[str(r)]):
   a=read(ROOT/item['answer']['path']);af={k:v for k,v in a['key'].items()if k!='tau'};base=dict(config=config(r),ct=a['ciphertext'])
   specs={'H':base|dict(tau=a['key']['tau']),'G_H':base|dict(supplied=af,tau=a['key']['tau']),'G_N':base|dict(supplied=af,sigma=a['sigma'])}
   for kind,spec in specs.items():
    path=G/f'inputs/diagnostic_packet_{kind}_r{r}_{i}.json';write(path,spec);exports.append(dict(kind=kind,r=r,plant=i,input=pin(path)))
 write(R/'DIAGNOSTIC_INPUT_SEAL1186.json',dict(inputs=exports,exposed_pilot_cases_only=True,before_Eye_bytes=True))
 f['diagnostic_inputs']=exports
 deps=['scripts/sd1151_common.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/m101_1175_decoder.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py','results/letterphase_1180_20261107/DECODER_FREEZE1180.json','results/letterphase_1180_20261107/AF_ALIAS_COMPLETE1180.json','results/free_select_1076_20261105/SCORER1076.json','results/marathon84_1073_20261105/SCORER1073.json']
 f['inherited_pins']=[pin(ROOT/x)for x in deps];f['sources']=pin(R/'SOURCES1186.json');f['readability']=pin(R/'READABILITY1186.json');f['source_files']=[x[k]for x in read(R/'SOURCES1186.json')['books']for k in('raw','body')];f['readability_files']=[read(R/'READABILITY1186.json')['table'],*read(R/'READABILITY1186.json')['training']]
 f['framing']=dict(lengths=L,names=NAMES,order='933/959,c0dropped',body_reset=True,pre49_shared_clock=True,post49_public_body_charts=True,previous_letter_carries_at49=True)
 f['H']='If any selected V1 R pilot lacks exact output, H supplies tau with naming/AF hidden on both exposedplants at600s. Capped H gets G_H with AF+tau supplied/naming hidden at120s; G_N supplies AF+naming/hides tau at120s. All are exposed diagnostics with no gate credit; reserve checks may leave UNRUN_TIME_LIMIT.'
 f['structure']=pin(R/'STRUCTURE1186.json')
 f.update(pair_bands=pin(R/'PAIR_BANDS1186.json'),pair_scope='Supplementary marginal bands on the original200main draws per family/language, regenerated with exact aggregate equality. No classifier, r-selection, model, solver, budget, gate or null rule changes.',code=[pin(p)for p in sorted((ROOT/'scripts').glob('cd1186_*'))])
 write(R/'FREEZE1186.json',f);write(R/'PAIR_SUPPLEMENT1186.json',dict(before_Eye_bytes=True,controller='Original closing controller started before the descriptive pair helper was added. Pair helper is therefore a separate sequential extension, preserving original source/controller/results.',original_controller_commit='7a030da36',pair_bands=pin(R/'PAIR_BANDS1186.json'),new_draws=0,primary_scientific_rule_changes=False,descriptive_statistics_added='36per-pair marginal bands and pooledT0deficit allocations'))
 clock('pair_supplement_complete');checkpoint('FREEZE1186 supplementary original draw pair bands before Eye access')
if __name__=='__main__':main()
