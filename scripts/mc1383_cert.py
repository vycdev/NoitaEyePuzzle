"""Independent bounded physical replay of selected synthetic puzzle witnesses."""
import sys,resource,json,time
sys.dont_write_bytecode=True
import mc1383_run as m
# Keep inherited limits; the parent samples RSS and this child checks peak RSS.
inherited_data_limits=resource.getrlimit(resource.RLIMIT_DATA)
start=m.awake();jobs=m.read(sys.argv[1]);messages=characters=0
for job in jobs:
 m.verify(job['witness'],job['packet'],job.get('law','L1249'))
 messages+=len(job['witness']['plaintext']);characters+=sum(map(len,job['witness']['plaintext']))
 assert m.awake()-start<110,'CERTIFIER_CAP'
peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;assert peak<3*1024**3
m.write(sys.argv[2],dict(status='PASS',witnesses=len(jobs),messages=messages,characters=characters,seconds=m.awake()-start,peak_rss_bytes=peak,legal_pull_and_push_reencryption=True,inherited_data_limits=inherited_data_limits))
