"""Unsubmitted future continuation; resumes sealed packet and exact entry caps."""
import argparse
import fg1179_common as common
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--hours',type=float,required=True);a=p.parse_args()
 assert 0<a.hours<=44
 common.START=common.dt.datetime.now(common.dt.timezone.utc);common.DEADLINE=common.START+common.dt.timedelta(hours=a.hours)
 from fg1179_pole import *
 assert (G/'inputs/eye_once.json').exists(),'NO_ORIGINAL_REIMPORT_AUTHORIZED'
 for frozen in read(R/'FREEZE1179.json')['code']:assert pin(ROOT/frozen['path'])==frozen,('FROZEN_CODE_DRIFT',frozen['path'])
 # Resuming uses frozen caches, entries and returned-key receipts. Long-job
 # dispatch is external and requires a free job slot; this script submits none.
 run_pole(int(a.hours*3600)-300,True)
 checkpoint('future frozen POLEFIX17 continuation')
