"""Finish read-only checks after repairing a postprocessing path expression."""
from cs1213_common import *
def main():
 assert read(R/'REPLAY1213.json')['status']=='PASS';assert read(R/'ACTUAL_CALL_AUDIT1213.json')['status']=='PASS'
 dump('VERIFICATION_METADATA_REPAIR1213',dict(utc=utc(),cause='InputauditorusedROOT[path]inonefinalcode-pinhashcheck; PosixPathrequiresROOT/path. Thiswasareportingexceptionafterphysicalreplay,notadecodermodel/testmismatch.',fixed_script=pin(ROOT/'scripts/cs1213_input_replay.py'),failed_log=pin(G/'logs/post.supervised.log'),no_scientific_output_change=True,no_decoder_change=True,no_actual_input_rerun=True))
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
