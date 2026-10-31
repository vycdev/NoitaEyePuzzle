print('773_STOP_RULE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
from consumers773 import instrument
clock('instrument_stop_checkpoint')
g=read('INSTRUMENT_GATE.json');assert g['pass_all'] is False
save('STAGE3_STATUS.json',dict(status='NOT_RUN',blocker='Frozen Stage2 rule: instrument failure is INSTRUMENT_WEAK; stop the search, retain Stage1 and do Stage4.',packets=[dict(tag=t,status='NOT_RUN',first_class_cpu=None,evaluations=None,best_DL=None) for t in list(range(753500000,753500006))+[749200100,749200101,749200000,749200001,749200200,749200201,744400002]+list(range(753100300,753100304))],successes=None,started=0,scheduled=17))
save('R50.json',dict(status='NOT_RUN',R50=None,blocker='Instrument stop forbids further annealing. Proximity report was sequenced after the instrument; no dose-start search or input export began.',planned_starts=512,planned_budget_per_start_cpu=.25,posthoc_choice=False))
save('STAGE3_FORECAST.json',dict(status='NOT_RUN_INSTRUMENT_WEAK',components=dict(search_max_cpu=17*240,source_check_included_in_packet_cap=True,packet_count=17,per_packet_cap=240),nominal_search_seconds=4080,doubled_search_seconds=8160,not_a_time_blocker=True))
