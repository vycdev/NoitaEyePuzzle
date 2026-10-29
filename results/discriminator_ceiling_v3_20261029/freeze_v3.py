from common import *

def run():
 clock('Stage0 before PROTOCOL_V3 freeze')
 P=O.with_name('discriminator_ceiling_v2_20261029')
 for q in load('INPUT_PIN.json')['files']:assert pin(q['path'])==q
 v2=json.loads((P/'PROTOCOL_V2.json').read_text())
 save('PROTOCOL_V3.json',dict(
  utc=dt.datetime.now(dt.timezone.utc).isoformat(),base_protocol=pin(P/'PROTOCOL_V2.json'),
  unchanged_scientific_protocol=v2,
  sole_numerical_change=dict(optimizer='solver_v3: standardized Newton/IRLS, exact Hessian for binary, preconditioned CG Hessian products for multinomial, Armijo line search',max_iterations=5000,max_gradient=1e-6,implementation_target=1e-8,zero_mean_multinomial_intercept_gauge=True,objective='Same SUM cross-entropy plus penalty/2 times squared slopes; intercept unpenalized',files=[pin(O/'solver_v3.py')]),
  equivalence=dict(cells=237,relative_coefficient_L2_tolerance=.001,relative_definition='norm(new-old)/max(norm(old),1e-30), standardized coefficients including intercept; same selected penalty; kNN exact model/prediction equality',heldout_AUC_tolerance=1e-6,every_cell_required=True,failed_cells=27,multinomial_required=True),
  stage1_runtime=dict(pilot_replicates=2,pilot_namespace=346000000,main_null_namespace=346100000,replicate_spacing=1000,test_offset=500,max_count=127,min_count=120,reserve_seconds=2400,forecast='max pilot replicate elapsed times * N; choose largest N<=127 fitting remaining minus2400 before main draws',pilot_excluded_from_main=True),
  namespaces=dict(training_reused=326100000,equivalence_old_test=326200000,fresh_test=346250000,rehearsal_train=346270000,rehearsal_test=346271000,bootstrap=346260000),
  stage4_LF_pooling='If LF4/LF3 not SEPARABLE, sum LF4 and LF3 probabilities as LF for the ratio and top arm; retain all seven raw probabilities. LF typicality=max(LF4,LF3) for the preexisting >=.05 compatibility check; no fitted pooling parameters.',
  controls='Fresh heldout K0/K0-independent all/logistic AUC <= size-matched all/logistic null95; K0/FA16 all/logistic AUC>=.90; also report out companion controls.',
  final_seal_requires='All Stage1 criteria, >=120 fresh null replicates, full grid, rehearsal through serialized real finalizer for all4 branches, fresh controls pass; otherwise no Eye read and discrimination line closes.',
  workers=1,clock_cap=12600,input_pin=pin(O/'INPUT_PIN.json'),eye_reads_before_freeze=0))
 save('STAGE0.json',dict(status='SEALED',protocol=pin(O/'PROTOCOL_V3.json'),pinned_training_groups=128,pinned_old_test_groups=64,eye_reads=0))
 clock('Stage0 complete checkpoint')

if __name__=='__main__':run()
