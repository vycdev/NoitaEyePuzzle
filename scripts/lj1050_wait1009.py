"""Passive acceptance observation for the already written Noita1009 request."""
import sys
sys.dont_write_bytecode=True
import datetime
import time
from lj1050_common import OUT,read,write,utc
from lj1050_requests import observe

def main():
    path=OUT/'WATCH1050.json';saved=read(path)
    row=dict(start_utc=utc(),purpose='1009 acceptance',status_interval_seconds=600,
             blocked_sleep_seconds=0,numerical_workers=0,own_helper_process=True)
    saved['sessions'].append(row)
    stop=datetime.datetime.fromisoformat('2026-11-05T07:14:26+00:00')
    while True:
        slot=observe('1009_acceptance_watch')
        row.update(latest_status=slot,latest_check_utc=utc())
        accepted=next(x for x in read(OUT/'REQUEST1050.json')['requests']
                      if x['request']['name']=='finnish_r1_a27_1009')['accepted']
        if accepted:
            row.update(end_utc=utc(),reason='1009_ACCEPTED');break
        if datetime.datetime.now(datetime.timezone.utc)>=stop:
            row.update(end_utc=utc(),reason='1009_QUEUED_NOT_YET_ACCEPTED');break
        write(path,saved)
        remaining=600.0
        while remaining>0:
            duration=min(30,remaining,max(0,(stop-datetime.datetime.now(datetime.timezone.utc)).total_seconds()))
            if duration<=0:break
            begin=time.monotonic();time.sleep(duration);elapsed=time.monotonic()-begin
            row['blocked_sleep_seconds']+=elapsed;remaining-=elapsed
    write(path,saved)
    print(row['reason'],flush=True)

if __name__=='__main__':
    main()
