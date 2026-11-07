"""Timed synthetic replay followed by compact non-Eye closeout."""
from pc1166_common import *
if __name__=='__main__':
    clock('stage5_controller_before');assert (R/'EYE_VERDICTS1166.json').exists()
    c=child([sys.executable,'-B','scripts/pc1166_finish.py','replay'],min(120,12500-elapsed()),G/'outputs/replay.log')
    if c['outer_capped'] and elapsed()<11900:c=child([sys.executable,'-B','scripts/pc1166_finish.py','replay'],min(600,12500-elapsed()),G/'outputs/replay_rerun.log')
    write(R/'REPLAY_CALL1166.json',c);assert c['returncode']==0,c
    from pc1166_finish import close
    close()
