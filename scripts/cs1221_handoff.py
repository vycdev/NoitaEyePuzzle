"""Explicit no-result reservation pauses only the owned batch driver."""
from cs1221_common import *
TAG='pilot_COPYSPAN_CSHIFT_2_SWAP_EN'
def prepare():
 p=G/'outputs'/(TAG+'.json');assert not p.exists()and not(R/('SEAL_'+TAG+'.json')).exists()
 write(p,dict(status='ENGINEERING_RESERVATION_NO_SOLVER_RESULT',purpose='The existing-output guard stops the owned driver before launching this pilot. This file is not a scientific result and must never be graded.',utc=utc()))
 dump('TAIL_HANDOFF_PLAN1221',dict(utc=utc(),reservation=pin(p),tag=TAG,reason='Interleave the requested chart types and apply the owner hard deadline during late calls while keeping native maximum caps.',method='Use only the owned driver existing-output guard. No process metadata, signal, other process or setting access. Archive the marker after the guard stops the driver; resume the frozen unstarted pilot without repeating any completed call.',scientific_result=False))
 print('ENGINEERING_RESERVATION_READY',TAG,flush=True)
def consume():
 p=G/'outputs'/(TAG+'.json');assert read(p)['status']=='ENGINEERING_RESERVATION_NO_SOLVER_RESULT';assert not(R/('SEAL_'+TAG+'.json')).exists();assert(R/'PILOT_INPUT1221_COPYSPAN_CSHIFT_2_SWAP.json').exists()
 for s in('FI','null'):assert not(G/'outputs'/('pilot_COPYSPAN_CSHIFT_2_SWAP_'+s+'.json')).exists()
 q=G/'engineering'/(TAG+'_reservation.json');p.rename(q)
 dump('TAIL_HANDOFF1221',dict(utc=utc(),archived_marker=pin(q),no_native_pilot_calls_launched=True,completed_first_design=pin(R/'TAIL_DESIGN1221_COPYSPAN_CSHIFT_2_BUTTERFLY.json'),unstarted_pilot=pin(R/'PILOT_INPUT1221_COPYSPAN_CSHIFT_2_SWAP.json'),reason='Planned existing-output guard handoff; all scientific calls and files preserved. No process-inspection workaround or signal was used.'))
 print('ENGINEERING_HANDOFF_CONSUMED',flush=True)
if __name__=='__main__':{'prepare':prepare,'consume':consume}[sys.argv[1]]()
