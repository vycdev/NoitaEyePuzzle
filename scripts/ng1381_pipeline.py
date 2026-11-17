"""Continue only after mandatory Stage0 and stage-wide seals."""
from ng1381_run import *
def run():
 checkpoint('ROOT_STATS_BEGIN')
 x=calls([dict(tag='ROOT_CHARACTER_STATS',input=ROOT/'scripts/ng1381_rootstats.py',cap=60,binary=Path(sys.executable))])[0]
 checkpoint('ROOT_CHARACTER_STATS',**read(x['op']))
 stage2()
 stage3()
if __name__=='__main__':run()
