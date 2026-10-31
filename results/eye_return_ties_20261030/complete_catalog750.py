from common750 import *
from analysis750 import seal_state
x=load(P/'CONTROL_CHECKLIST.json');oldhash=sha(P/'CONTROL_CHECKLIST.json');save('pre_catalog_correction_CHECKLIST.json',x,G)
names=['retention_strict_class_recall','retention_loose_class_recall','retention_position_recall363','retention_precision_R','retention_fringe_accidental_edges','retention_J_true_fringe_accidental','retention_merge_split_counts','RETENTION_TRUE','RETENTION_PARTIAL','E1W1_exact_first49_mask','per_pair_sameclock_return_counts','realized_per_pair_lag_bin_counts']
for n in names:
 x['items'][n]=dict(**{'class':'VERDICT' if n in ('retention_strict_class_recall','RETENTION_TRUE','RETENTION_PARTIAL') else 'DESCRIPTIVE'},status='DONE',receipt='RETENTION_EXPECTED.json;RETENTION.json;R0_SOURCE_IDENTITY.json;CONTROL_EXPECTED.json;PLACEMENTS.json;FAULTY_CONSUMERS.json')
x['bookkeeping_catalog_correction']=dict(original_pre_screen_sha256=oldhash,after_stage2=True,existing_controls_only=True,scientific_values_unchanged=True);save('CONTROL_CHECKLIST.json',x)
r=load(P/'REPAIRS.json');r['bookkeeping'].append(dict(reason='Checklist catalog omitted explicit Stage0 retention counter/label names and exact-mask/per-pair descriptors although the controls and receipts were complete before Stage2. Added names pointing to those existing receipts; no counter, threshold, stage label, choice or measurement changed.',pre_screen_catalog_sha256=oldhash,retention_table_sha256=sha(P/'RETENTION.json'),screen_nonlabel_measurement_hash=load(P/'DESCRIPTIVE_HEADER_REPAIR.json')['canonical_nonlabel_hash']));save('REPAIRS.json',r)
ledger=load(P/'CONTROL_LEDGER.json');ledger['items']=x['items'];save('CONTROL_LEDGER.json',ledger);seal_state()
save('CATALOG_CORRECTION.json',dict(status='PASS',type='BOOKKEEPING',all_named_controls_preexisted_stage2=True,original_catalog=pin(G/'pre_catalog_correction_CHECKLIST.json'),added_names=names,measurements_unchanged=True))
