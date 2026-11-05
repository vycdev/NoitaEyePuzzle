from rt1065_common import *
# Entire secondary-controller lifetimes are charged, including I/O and gaps.
# These conservative envelopes cover all substantial overlap with the primary
# removal/shift worker. Small tool/compiler overhead and early Git's advertised
# default compression pool receive a separate120-second allowance.
ENVELOPES=[
('initial_controls','10:48:15.471937','10:57:00'),
('sat_followup','10:57:06.829002','10:59:21.767652'),
('bounded_controls','10:59:48.709978','11:00:10.310123'),
('detector_rate','11:01:58.871786','11:02:02.062986'),
('powered_and_matched_controls','11:03:04.648628','11:03:19.355236'),
('cover_followup','11:05:07.161607','11:08:09.856460'),
('horn_followup','11:08:33.933617','11:08:37.522204'),
('exact_cover_diagnostic','11:10:50.298027','11:13:54'),
('v1_decoder_prechecks_controls_price','11:15:01.282264','11:16:13.684147'),
('v1_pilot','11:18:22.795380','11:24:53'),
('v1_pilot_finish','11:26:17.263499','11:26:40.799127'),
('v2_controls_and_pair_price','11:27:08.890114','11:27:42.568333'),
('v2_pilot','11:28:25.888882','11:34:08'),
('v2_pilot_finish','11:36:19.573198','11:36:33.074503'),
('v3_controls','11:38:43.006746','11:38:49.741658'),
('v3_pilot_gate','11:39:35.265527','11:40:20.014430'),
('eye_nulls_and_parent','11:42:13.765553','11:42:31.550076'),
('verification_including_failed_pin_check','11:46:22.046615','11:47:41.381686'),
('relative_shift_diagnostic','11:52:15.916817','11:52:16.5')]
def budget(extra_seconds=0):
    now=dt.datetime.now(dt.timezone.utc);wall=(now-START).total_seconds();additional=[]
    for name,left,right in ENVELOPES:
        a=dt.datetime.fromisoformat('2026-11-05T'+left+'+00:00');b=dt.datetime.fromisoformat('2026-11-05T'+right+'+00:00');additional.append(dict(name=name,start_utc=a.isoformat(),end_utc=b.isoformat(),charged_seconds=(b-a).total_seconds()))
    amount=wall+sum(x['charged_seconds'] for x in additional)+120+extra_seconds
    row=dict(start_utc=START.isoformat(),snapshot_utc=now.isoformat(),elapsed_awake_seconds_conservatively_charged=wall,extra_worker_envelopes=additional,extra_worker_seconds=sum(x['charged_seconds'] for x in additional),overhead_and_early_git_pool_allowance_seconds=120,additional_future_checks_seconds=extra_seconds,total_charged_seconds=amount,total_charged_minutes=amount/60,hard_machine_minutes=200,reserved_closeout_minutes=20,science_ceiling_minutes=180,numerical_workers_max=2,library_threads=1,raw_clock_scope='CLOCK1065 charged_seconds is the wall/awake component. This final budget adds conservatively bounded secondary-worker time. Mac is specified never to sleep; no power/event logs read.',early_git_exception='Early default Git compression advertised up to12 threads. All later Git uses pack.threads=1; numerical libraries and searches stayed at1thread per worker. Extra allowance is charged; no claim that early Git obeyed the thread setting.')
    write(R/'BUDGET1065.json',row);assert amount<200*60,'hard combined machine cap';return row
if __name__=='__main__':print(json.dumps(budget(extra_seconds=120),sort_keys=True))
