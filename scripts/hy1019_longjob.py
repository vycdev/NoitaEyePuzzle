import sys;sys.dont_write_bytecode=True
"""Unsubmitted request executor. The authorization flag is for a future owner job.

Only accounting time/allocation resets; frozen search, inputs, seeds and verdict
rules do not change. Completed/failed gates and called menu entries never retry.
"""
import argparse
p=argparse.ArgumentParser();p.add_argument('--authorized-long-job',action='store_true',required=True);p.add_argument('--alphabet',type=int,choices=[27,30],required=True);p.add_argument('--eye-seconds',type=int,default=2100);args=p.parse_args()
import hy1019_common as common
common.START=common.datetime.datetime.now(common.datetime.timezone.utc)
from hy1019_common import *
from hy1019_gate import run as gate_run
from hy1019_eye import run as eye_run
request=read(R/'REQUEST_DRAFT_1019.json');entry=next(r for r in request['alphabets']if r['A']==args.alphabet);assert entry['status']!='NO_GATE_RETRY';gate=R/f'GATE_A{args.alphabet}.json'
if not gate.exists()or read(gate)['verdict']=='NOT_STARTED_TIME':gate_run(args.alphabet,190)
if read(gate)['verdict']=='PASS':eye_run(args.alphabet,additional_seconds=args.eye_seconds)
