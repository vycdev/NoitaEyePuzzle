"""Actual early-exit finalizer. Later branches retain the frozen owner ordering."""
from common869 import *
def decide(state):
 if not state['control_pass']:return 'FAILED_CONTROL'
 if not state['complete']:return 'INCOMPLETE'
 if state.get('pilot_required')and not state.get('power_pass'):return 'UNPOWERED'
 if not state['kernel_pass']:return 'KERNEL_WRONG'
 if state['global_impossibility']:return 'NO_LAWFUL_BANK'
 if not state['bank_found']:return 'NO_BANK_FOUND'
 if state['inside_mean_region']and state['late_cost_p']<.01:return 'BANK_COSTS_LATE'
 if state['inside_mean_region']and state['region_arc_p']<.01 and state['region_null_p']<.01 and state['late_cost_p']>=.01 and state['omega_placement']>.02:return 'BANK_JOINS'
 return 'BANK_PARTIAL'

def table(state):
 label=decide(state)
 return dict(label=label,state=state,ranking_change=dict(Context=0,Unknown=0,Letter_dependent=0,Heavy_repetition=0),scope='Only planner may apply score changes after review; NO_BANK_FOUND changes nothing.')
