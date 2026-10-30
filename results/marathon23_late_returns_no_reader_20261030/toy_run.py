from common import *
clock('Stage1 before exactness freeze')
save('PRETOY_AMENDMENT.json',dict(reason='Before any synthetic draw: fix catalogue accounting by treating LX12 as extension; add state-independent action cache for toy runtime. Initial files preserved ignored. No observed outcomes existed.',initial=[pin(GEN/('pretoy_initial_'+p)) for p in ['CATALOG.json','IDEA_SEAL.json','catalog.py','encoders.cjs']],current_idea_seal=pin(OUT/'IDEA_SEAL.json')))
save('TOY_PROTOCOL.json',dict(N=[5,6,7],A=[2,3],keys_per_cell=2,word_length=10,roundtrip=True,no_doubles=True,covariance='Every N! permutation x all histories length0..2; every history length8 x adjacent-transposition generating set, every next input. Face symmetry proves all decks and remaining permutations; no claim to all toy keys.',before_draw=True,pins=[pin(OUT/p) for p in ['encoders.cjs','toy.cjs']]))
node('toy.cjs',[OUT/'TOY.json'],GEN/'toy.log')
z=read('TOY.json');assert z['status']=='PASS' and all(v['survives'] for v in z['arms'].values())
save('STAGE1_CHECKPOINT.json',dict(status='COMPLETE',charged_seconds=clock('Stage1 exactness checkpoint'),catalogue_new=read('CATALOG.json')['new'],catalogue_extensions=read('CATALOG.json')['extensions'],selected=CANDIDATES,toy=pin(OUT/'TOY.json')))
