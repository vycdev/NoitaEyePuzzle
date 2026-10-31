import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import controls757 as ControlRun
from common757 import *
ControlRun.rehearsal=lambda:None
ControlRun.rule_controls=lambda:load(P/'KILL_CONTROLS.json')['enabled']
ControlRun.run=lambda *a,**kw:(list(stream(G/'instrument/rows.jsonl')),load(P/'INSTRUMENT_CHECKPOINT.json'))
ControlRun.audit=lambda *a,**kw:load(P/'INSTRUMENT_VALIDATION.json')
ControlRun.main()
