"""Frozen solver core with an owned-leaf stop for an agent-confirmed passage."""
import pc1166_common as common
from pc1166_common import *
from pc1166_solver import solve
STOP=G/'eye/TIER2_STOP1166.json'
prior=signal.getsignal(signal.SIGALRM)
def review_guard(*args):
    if callable(prior):prior(*args)
    if not STOP.exists():return
    # Do not kill the controller before it reaps its leaf. The standard
    # child supervisor observes this leaf exit and performs wait4 itself.
    if common._ACTIVE:
        for pid in common._ACTIVE[:]:
            try:os.killpg(pid,signal.SIGKILL)
            except ProcessLookupError:pass
    else:raise KeyboardInterrupt
signal.signal(signal.SIGALRM,review_guard);signal.setitimer(signal.ITIMER_REAL,1,1)
if __name__=='__main__':
    x=read(sys.argv[1])
    try:o=solve(x['design'],x['ciphertext'],x['tag'],x['seconds'],x.get('crib'),x.get('dials'),x.get('support',False))
    except KeyboardInterrupt:
        if not STOP.exists():raise
        o=dict(status='CAPPED',reason='TIER2_STOP_AFTER_AGENT_CONFIRMED_READABLE_WITNESS')
    if STOP.exists() and o['status']!='SAT':o.update(status='CAPPED',reason='TIER2_STOP_AFTER_AGENT_CONFIRMED_READABLE_WITNESS')
    signal.setitimer(signal.ITIMER_REAL,0);write(sys.argv[2],o)
