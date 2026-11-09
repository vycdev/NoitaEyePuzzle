"""Final read-only replay/recount; no decoder or additional Eye call."""
from cs1213_common import *
def main():
 clock('stage5_readonly_verification');ad=read(R/'ADMISSION1213.json')['retained'];missing=[n for n in ad if not(R/f'SEAL_Eye_{n}.json').exists()];assert not missing,('Admitteddesignstillneedsitsauthorizedcall',missing)
 children=[json.loads(s)for s in(R/'CHILDREN1213.jsonl').read_text().splitlines()];actual={n:[x for x in children if x['tag']=='Eye_'+n and x.get('launched',True)]for n in ad};assert all(len(v)==1 for v in actual.values())
 dump('ACTUAL_CALL_AUDIT1213',dict(utc=utc(),status='PASS',actual_R_calls={n:len(v)for n,v in actual.items()},native_resources=actual,admitted_without_R=[],stage5_legality_calls_needed=0,no_extra_actual_calls=True))
 import cs1213_replay as physical
 physical.main()
 import cs1213_input_replay as stream
 stream.main()
 import cs1213_recount as profile
 profile.main()
 import cs1213_disk_summary as space
 space.main()
 import cs1213_request as request
 request.main()
 clock('stage5_readonly_verification_complete')
if __name__=='__main__':main()
