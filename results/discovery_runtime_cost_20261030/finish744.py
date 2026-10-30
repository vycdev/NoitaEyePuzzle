"""Delivery preparation after all own research workers have exited."""
from runtime744 import *
import compact744,report744,validate744

def main():
    clock('delivery_preparation_before');compact744.main();report744.main()
    checks=read('CONTROL_CHECKLIST.json');receipts={'scale_fit':'SCALE_FORECAST.json','table_rebuild':'TABLE_REBUILD.json','report_consumer':'REPORT_DATA.json'}
    for r in checks['descriptive']:
        assert (ROOT/receipts[r['name']]).exists()
        r.update(status='DONE',timing='LATE_DESCRIPTIVE',receipt=receipts[r['name']])
    save('CONTROL_CHECKLIST.json',checks)
    # Preserve the first verified rebuild, then rebuild again from final statuses.
    source=ROOT/'generated/table_rebuild';index=0
    while (ROOT/f'generated/table_rebuild_archive{index}').exists():index+=1
    source.rename(ROOT/f'generated/table_rebuild_archive{index}')
    report744.main();validate744.main()
    save('DELIVERY_READY.json',dict(status='READY_FOR_STAGED_ARTIFACT_CHECK_AND_GIT',validation='FINAL_VALIDATION.json',tables='TABLE_REBUILD.json',source_pins_preserved=True,own_helpers='Research controller exited before this entrypoint; all child waits are serial.',checkpoint=clock('delivery_preparation_checkpoint')))
if __name__=='__main__':main()
