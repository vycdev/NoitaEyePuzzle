"""Read only the two explicitly authorized running-job status files."""
from alph971_common import *
import statistics
LOG=Path('/Users/vycdev/eyeloop/longjob/job.log')
PROGRESS=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-joint_long_964_20261103/results/joint_long_964_20261103/generated/PROGRESS.json')
def main():
 clock('stage5_job_before');preregister=read(R/'JOB_PROJECTION.json');assert 'partial search' in preregister['collector_rule']
 rawlog=LOG.read_bytes();rawprogress=PROGRESS.read_bytes();p=json.loads(rawprogress);events=[]
 for line in rawlog.decode().splitlines():
  if line.startswith('{'):events.append(json.loads(line))
 (G/'cache/JOB_LOG_SNAPSHOT.txt').write_bytes(rawlog);(G/'cache/JOB_PROGRESS_SNAPSHOT.json').write_bytes(rawprogress)
 now=datetime.datetime.now(datetime.timezone.utc);deadline=datetime.datetime.fromisoformat('2026-11-05T04:15:00+00:00');remaining=max(0,(deadline-now).total_seconds());workers=p['workers'];rates={}
 for arm in p['arms']:
  calls=[e for e in events if e['arm']==arm];seconds=[e['seconds']for e in calls];assert seconds
  rates[arm]=statistics.mean(seconds)
 round_seconds=sum(rates.values());future_balanced_calls=workers*remaining/round_seconds;rows=[]
 for arm,r in p['arms'].items():
  es=[e for e in events if e['arm']==arm];origin_events=[e for e in es if e['depth']==0];assert len(origin_events)==len(es),'Revisit depth0 projection if descendants already scheduled'
  processed_point=min(83,r['cubes_done']+future_balanced_calls);proved=sum(e['status']=='UNSAT'for e in origin_events);unknown=sum(e['status']=='UNKNOWN'for e in origin_events);all_unsat=all(e['status']=='UNSAT'for e in origin_events);all_unknown=all(e['status']=='UNKNOWN'for e in origin_events)
  closed_point=min(83,proved+future_balanced_calls)if all_unsat else float(proved)if all_unknown else None
  rows.append(dict(arm=arm,current=r,current_log_origin_calls=len(origin_events),current_log_UNSAT_origin_cubes=proved,current_log_UNKNOWN_origin_calls=unknown,observed_mean_seconds_per_call=rates[arm],origin_cubes_approx=83,projected_origin_calls_processed_at_cap=processed_point,projected_processed_range=[max(0,math.floor(processed_point)-1),min(83,math.ceil(processed_point)+1)],projected_unvisited_origins_at_cap=max(0,83-processed_point),projected_proved_closed_origins_at_same_status_mix=closed_point,meaning='cubes_done includes UNKNOWN nodes that are split, so it is not a count of fully proved origins. Both unvisited roots and unfinished children prevent exhaustion.'))
 out=dict(status='RUNNING_READ_ONLY_PROJECTION',snapshot_utc=now.isoformat(),progress_utc=p['utc'],job_started_utc=p['started_utc'],owner_approx_deadline_utc=deadline.isoformat(),workers=workers,remaining_seconds=remaining,cubes_done=p['cubes_done'],cubes_open=p['cubes_open'],machine_seconds=p['machine_seconds'],split_depth=p['split_depth'],rows=rows,log_sha256=hashlib.sha256(rawlog).hexdigest(),progress_sha256=hashlib.sha256(rawprogress).hexdigest(),projection=dict(assumption='Continue observed balanced per-arm dispatch with2workers; mean per-arm call times held fixed, including fastNULL_K. Current completed counts include two cached pre-job20min K0/KL0 calls. Existing running calls/round phase add approximately1-2calls uncertainty. No descendant calls are allowed to replace origin calls in the forecast unless origins are already drained.',future_balanced_calls_per_arm=future_balanced_calls,total_seconds_per_eight_arm_round=round_seconds,formula='future calls per arm =2 * remaining wall seconds / sum(eight arm mean call seconds); add current cubes_done. At this projected range each arm is still below83root visits, so breadth-first origins remain unfinished.',status_mix='All observed slow-arm origin calls are UNKNOWN and split; NULL_K origins are UNSAT. Processed UNKNOWN origins are not proved closed.'),collector_rule=preregister['collector_rule'],interpretation_pre_registered_utc=preregister['utc'],job_touched=False,collection_performed=False,reads_only=[str(LOG),str(PROGRESS)])
 write(R/'JOB_PROJECTION.json',out);clock('stage5_job_checkpoint',done=p['cubes_done'],open=p['cubes_open'],projected_origin_calls=[round(r['projected_origin_calls_processed_at_cap'],1)for r in rows])
if __name__=='__main__':stage('job_projection_read_only',main)
