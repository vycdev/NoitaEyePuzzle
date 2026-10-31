print('784_EMPTY_REBUILD_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from tables784 import *
import controls784 as CTRL
def main():
    checkpoint('validation_empty_before');empty=G/'empty_rebuild';empty.mkdir(exist_ok=False);recs=[];a=read(D/'MAIN_ALLOCATION.json')
    expected={'main':{**{q:a['n'] for q in QS+REFS},**{q+'_NULL':a['nulln'] for q in QS}},'pilot':{**{q:256 for q in QS+REFS+['K0_W1','R63_W2']},**{q+'_NULL':64 for q in QS}},'forms':{'Q6_FORMS':a['reportn'],'K0_FORMS':a['reportn'],'Q6_FORMS_NULL':a['forms_nulln']}}
    for stage in ['pilot','main','forms']:
        rs=readrows(stage);validate(rs,expected[stage],stage) # Assert frozen quotas FIRST.
        z=build(stage,False);old=read(G/'tables'/(stage+'_tables.json'));assert canonical(z)==canonical(old),(stage,'canonical table mismatch')
        write(empty/(stage+'_tables.json'),z);recs.append({'stage':stage,'input_counts':expected[stage],'canonical_hash':digest(z)})
    live=state();fs=[]
    try:
        for item in read(D/'FINALIZER_REHEARSAL.json')['fixtures']:
            part=item['part'];lab=item['label'];rs=read(G/'fixtures'/(part+'_'+lab+'.json'));assert digest(rs)==item['row_hash'];s=copy.deepcopy(CTRL.base_state)
            if lab=='FAILED_CONTROL':s['failed_control']=True
            if lab=='INCOMPLETE':s['complete']=False
            if lab=='REBUILD_FAULT':s['rebuild_fault']=True
            if lab=='INSTRUMENT_WEAK':s['instrument']=False
            if lab=='UNPOWERED':s['power_'+part]=False
            seal(s);actual=finalizer(rs,item['counts'],'fixture');assert actual==item['actual'],(part,lab,actual,item['actual']);text=renderer(primitive(rs),actual)
            path=empty/('fixture_'+part+'_'+lab+'.json');path.write_text(text);fs.append({'part':part,'label':lab,'same_input_hash':True,'same_labels':True,'render_hash':filehash(path)})
    finally:seal(live)
    rs=readrows('main');lab=read(D/'FINAL_LABEL.json');assert finalizer(rs,expected['main'],'main')==lab['labels']
    write(D/'EMPTY_REBUILD.json',{'utc':utc(),'passed':True,'tables':recs,'fixtures':fs,'input_row_counts_asserted_first':True,'canonical_json_comparison':True,'formal_labels':lab['labels']})
    checkpoint('validation_empty_complete')
if __name__=='__main__':main()
