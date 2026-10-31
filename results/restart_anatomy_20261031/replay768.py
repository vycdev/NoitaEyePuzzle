print('768_REPLAY_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib,datetime
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
import io768 as I
I.START=datetime.datetime.now(datetime.timezone.utc)
import cohort768 as W
import validate768 as V
def main():
 expected=I.read(I.D/'PILOT_TABLES.json');power=I.read(I.D/'PILOT_POWER.json');assert not (I.G/'pilot').exists(),'Use a disposable copy with fresh generated storage.'
 W.controls();rs,table=W.run('pilot',128,768040000);assert I.canon(table)==I.canon(expected);W.pilot_gate(rs);assert I.canon(power)==I.canon(I.read(I.D/'PILOT_POWER.json'));V.validate('pilot');V.frozen();print('768_REPLAY_ALL_PASS',flush=True)
if __name__=='__main__':main()
