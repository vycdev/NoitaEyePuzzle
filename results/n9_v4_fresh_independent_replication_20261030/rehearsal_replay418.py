"""Complete the final pre-freeze replay of the timed rehearsal catalogues."""
from pipeline418 import (R,clock,packet_path,output_path,read,save,verify_seal,
    rebuild_native,grade,grade_null,regenerate,canonical,replay_certificate,answer_path)

def main():
    tag=418000100; nt=418000101; stems=['rehearsal418','rehearsal_null418']
    verify_seal('rehearsal_inputs');verify_seal('rehearsal_outputs')
    (R/'generated/rebuild_rehearsal_final').mkdir(parents=True,exist_ok=False)
    regenerate(tag,'rebuild_rehearsal_final')
    for t,stem in zip([tag,nt],stems):
        packet=read(packet_path(t),'rehearsal_replay_input')
        result=read(output_path(stem),'rehearsal_replay_output')
        for rep in result.get('replicate_stems',[]):rebuild_native(packet,rep)
    row=grade(tag,stems[0]);nullrow=grade_null(nt,stems[1],tag)
    assert row['status']=='COMPLETE' and nullrow['status']=='COMPLETE'
    if row['certified']:
        cert=read(f'generated/certificates/{stems[0]}.json','rehearsal_certificate')
        assert replay_certificate(cert,read(packet_path(tag),'rehearsal_certificate_input'),read(answer_path(tag),'rehearsal_certificate_answer'),read(output_path(stems[0]),'rehearsal_certificate_output'))==row['certificate_sha256']
    assert canonical(row)==canonical(grade(tag,stems[0],False))
    assert canonical(nullrow)==canonical(grade_null(nt,stems[1],tag))
    save('REHEARSAL.json',{'status':'PASS','plant':row,'null':nullrow,'regeneration':True,'native_class_and_pool_reconstruction':True,'physical_and_certificate_replay':True,'procedural_separation':True,'technical_isolation':False,'checkpoint':clock('rehearsal_final_replay')})
    print('rehearsal final replay PASS',flush=True)
if __name__=='__main__':main()
