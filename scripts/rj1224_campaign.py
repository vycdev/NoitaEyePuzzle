"""Pre-generation schedule supplement; model/seeds/caps remain frozen."""
import rj1224_pilot as pilot
from rj1224_common import *
def freeze_schedule():
    dump('PILOT_SCHEDULE1224',dict(utc=utc(),script=pin(Path(__file__)),original=pin(R/'PILOT_FREEZE1224.json'),schedule=['joint_null','joint_0','baseline_0','joint_2','joint_1','joint_3','baseline_2','baseline_1','baseline_3'],reason='Before any pilot generation: prioritize all four B cases and one A comparison, with EN/FI interleaving, under the one-worker hard deadline. No model/source/key/seed/null/cap/selection/success change. The original schedule receipt is preserved.',no_pilot_generated_yet=not (G/'inputs/pilot0.json').exists()))
    checkpoint('stage3 balanced pilot scheduling before plant generation')
def execute(mode):
    pushed('PILOT_SCHEDULE1224');s=read(R/'PILOT_SCHEDULE1224.json');assert pin(Path(__file__))==s['script'];assert pin(R/'PILOT_FREEZE1224.json')==s['original']
    original=pilot.read
    def scheduled_read(p):
        v=original(p)
        if Path(p)==R/'PILOT_FREEZE1224.json':v['schedule']=s['schedule']
        return v
    pilot.read=scheduled_read
    getattr(pilot,mode)()
if __name__=='__main__':
    if sys.argv[1]=='freeze_schedule':freeze_schedule()
    else:execute(sys.argv[1])
