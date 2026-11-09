"""Prepare an unsubmitted cap-continuation draft; never touch a job queue."""
from cs1213_common import *
def main():
 clock('request_draft');capped=[]
 for p in sorted(R.glob('SEAL_*.json')):
  s=read(p);o=read(ROOT/s['output']['path'])if s.get('output')else dict(status='NO_OUTPUT')
  if o['status']in('CAPPED','NO_OUTPUT','CHILD_ERROR'):capped.append(dict(tag=p.stem,status=o['status'],cap=s['cap'],seal=pin(p)))
 sub=read(R/'SUBLOCK1213.json');filter_pending=[dict(packet=x['packet'],variant=x['variant'],tested_AF=x['tuples_tested'],surviving_AF_interval=x['surviving_AF_interval'],death_interval=x['death_interval'],source=x['source'])for x in sub['rows']if not x['complete_AF_count']]
 dump('REQUEST_DRAFT_1213',dict(filter_count_requests=filter_pending,utc=utc(),status='DRAFT_UNSUBMITTED',submitted=False,new_job=False,capped_calls=capped,purpose='Continue only capped synthetic prerequisite or admitted exact-legality packets under unchanged frozen mechanics, with fresh gate required before anynewEyeRrun. Completed actual-input calls are not rerun.',prerequisites=['Verify all pins and repeat only synthetic finite/physical controls.','Honor existing sealed output exposure, reservations and the owner98%pluscertifiedequivalence rule.','Atmost2singlethreadnumericalworkers; disk>=5GiBbeforelaunch, stopownedchildrenbelow3GiB; checklongjobstatusbeforeeachwave.'],stage1_request='Complete remainingAFcounts/deathcells withbatchedtupleevaluation. A separategloballycoupled one-change detent-pathfilter wouldtestwhetherthisper-glyphpassingrelaxationhasanysharedpathsupport. Preserveoldreceipts;newfilterdefinitionsrequirefreshcontrols/protocolandcannotberetroactivelycombinedwitholdcounts. Stage1capsareUNKNOWN, notexclusions.',scope='Unsubmitted draft only. No changes to long-job paths, settings or other processes. AnyadditionalactualEyeRcallrequiresnewowner/orchestratordirection; completedfrozenactualcallsareexhausted, neverautomaticallyrerun.'))
if __name__=='__main__':main()
