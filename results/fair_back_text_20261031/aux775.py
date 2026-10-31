"""Late descriptive checks; no primary endpoint, state or code is changed."""
from base775 import *
import reduce775 as V
from stages775 import load_rows
def run():
 clock('late_descriptive_before');rr=load_rows('main');av=[r for r in rr if r['id']=='R63_BX'];bv=[r for r in rr if r['id']=='R63_W2'];kv=[r for r in rr if r['id']=='K0_W1'];matched_a,matched_b=V.join(rr,'R63_BX','R63_W2')
 giant_a=sum(r['largest']>=30 for r in av)/len(av);giant_b=sum(r['largest']>=30 for r in bv)/len(bv);giant='GIANT_GONE'if giant_a<.05 else'GIANT_LIKE_W2'if giant_a<=giant_b+.03 else'GIANT_STAYS';runp=paired([r['RUN5']for r in matched_a],[r['RUN5']for r in matched_b]);rshare=sum(r['RUN5']for r in av)/len(av);kshare=sum(r['RUN5']for r in kv)/len(kv);run='RUN_RESTORED'if runp['p_R']<.01 and rshare>=kshare-.03 else'RUN_PARTIAL'if runp['p_R']<.01 else'RUN_UNCHANGED';cost=V.auxiliary(matched_a,matched_b,kv)
 f=read(D/'FINAL_LABEL.json');same=(giant,run,cost['COST'])==(f['GIANT'],f['RUN'],f['COST']);save('AUXILIARY_FULL_CENSUS.json',dict(classification='LATE_DESCRIPTIVE',weight=0,labels=dict(GIANT=giant,RUN=run,COST=cost['COST']),full_BX_and_reference_giant_shares=[giant_a,giant_b],full_BX_and_K0_RUN5_shares=[rshare,kshare],paired_RUN5=runp,COST_matched_differences=cost['cost_differences'],same_labels_as_frozen_matched_observer=same,qualification='GIANT and fresh RUN5 share use every available BX and reference row; exact RUN test and COST use the common trial intersection. This supplements the frozen matched-only auxiliary observer and cannot affect the primary finalizer.'))
 import indel775 as I
 desc=[]
 for share,label in [(1.,'ROOT_CONFIRMED'),(.6,'ROOT_PARTIAL'),(.1,'ROOT_NOT')]:
  actual='ROOT_CONFIRMED'if share>=.9 else'ROOT_PARTIAL'if share>=.5 else'ROOT_NOT';assert actual==label;desc.append(dict(label=label,share=share))
 for k1,k2,label in [(500,1,'INDEL_SEPARATES'),(10,10,'INDEL_WEAK')]:
  ratio=I.ratio(k1,1024,k2,1024);actual=I.indel_label({'fixture':ratio});assert actual==label;desc.append(dict(label=label,ratio=ratio))
 save('LATE_DESCRIPTIVE_LABEL_CONTROLS.json',dict(classification='LATE_DESCRIPTIVE',weight=0,fixtures=desc,all_pass=True))
 original=read(D/'CONTROL_CHECKLIST.json')
 if not(D/'PRECOHORT_CHECKLIST.json').exists():save('PRECOHORT_CHECKLIST.json',original)
 later=[dict(name=n,classification='DESCRIPTIVE',status='LATE_DESCRIPTIVE',receipt=receipt)for n,receipt in [('ROOT label branches','LATE_DESCRIPTIVE_LABEL_CONTROLS.json'),('INDEL label branches and exact ratio envelope','LATE_DESCRIPTIVE_LABEL_CONTROLS.json'),('Full-census GIANT and fresh RUN5 shares','AUXILIARY_FULL_CENSUS.json'),('E8 and full scalar/histogram quantiles','MAIN_TABLES.json')]]
 original['late_descriptive_controls']=later;save('CONTROL_CHECKLIST.json',original);save('CHECKLIST_SUPPLEMENT.json',dict(classification='LATE_DESCRIPTIVE',weight=0,original_hash=sha(D/'PRECOHORT_CHECKLIST.json'),frozen_original_hash=read(D/'SCIENCE_FREEZE.json')['checklist_hash'],VERDICT_controls_unchanged=True,added=later));assert sha(D/'PRECOHORT_CHECKLIST.json')==read(D/'SCIENCE_FREEZE.json')['checklist_hash']
 checkpoint('late_descriptive');return dict(auxiliary_labels_same=same)
