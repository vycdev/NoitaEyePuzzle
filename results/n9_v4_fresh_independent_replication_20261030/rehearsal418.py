"""Pre-pilot full route using a fresh artificial N9 packet, never main tags."""
import json,time
from pathlib import Path
from pipeline418 import R,clock,generate,packet_path,answer_path,read,save,seals,verify_seal,null,run,catalogue_paths,grade,grade_null,regenerate,canonical

def main():
 tag=418000100; nt=418000101;stem='rehearsal418';ns='rehearsal_null418'
 clock('rehearsal_before');generate(tag)
 pp=read(packet_path(tag),'rehearsal_null_export');save(packet_path(nt),null(pp,nt))
 seals('rehearsal_inputs',[R/packet_path(tag),R/answer_path(tag),R/packet_path(nt)])
 run(tag,418000200,stem);run(nt,418000201,ns)
 seals('rehearsal_outputs',catalogue_paths(stem)+catalogue_paths(ns))
 verify_seal('rehearsal_inputs');verify_seal('rehearsal_outputs')
 row=grade(tag,stem);nr=grade_null(nt,ns,tag)
 regenerate(tag)
 copyrow=grade(tag,stem,False);copynr=grade_null(nt,ns,tag)
 assert canonical(row)==canonical(copyrow) and canonical(nr)==canonical(copynr)
 assert row['status']=='COMPLETE' and nr['status']=='COMPLETE'
 save('REHEARSAL.json',dict(status='PASS',plant=row,null=nr,regeneration=True,physical=True,pooled_catalogue_reconstruction=True,procedural_separation=True,technical_isolation=False,checkpoint=clock('rehearsal_after')))
 print(json.dumps({'status':'PASS','plant_accuracy':row['accuracy'],'null_accepted':nr['accepted']}),flush=True)
if __name__=='__main__':main()
