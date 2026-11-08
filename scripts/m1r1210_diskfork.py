"""Preserve foreground disk receipts without colliding with the accepted job."""
from m1r1210_common import *
def main():
 # Call only after the initial pilot controller exits: it imported the earlier
 # monitor before the foreground/job receipt namespaces were separated.
 shared=R/'DISK1210.json';own=R/'DISK_X1210.json';x=read(shared);before=pin(shared);y=read(own)if own.exists()else dict(rows=[])
 keys={json.dumps(r,sort_keys=True)for r in x['rows']};x['rows']+= [r for r in y['rows']if json.dumps(r,sort_keys=True)not in keys];write(own,x)
 base=Path('/Users/vycdev/eyeloop/longjob/commit').read_text().strip();relative=str(shared.relative_to(ROOT));data=subprocess.check_output(['git','show',base+':'+relative]);shared.write_bytes(data)
 dump('DISK_FORK1210',dict(utc=utc(),status='PASS',foreground_before=before,foreground_complete=pin(own),accepted_job_base_commit=base,shared_log_restored_to_accepted_base=pin(shared),reason='Accepted copy uses the initial shared log namespace. Restoring its base prevents unrelated foreground and job JSON-array append conflicts during mandated rebase/push. No job copy was written.',future_foreground='DISK_X1210.json',future_restarted_job='DISK_JOB1210.json'))
 checkpoint('separate foreground and accepted-job disk receipts')
if __name__=='__main__':main()
