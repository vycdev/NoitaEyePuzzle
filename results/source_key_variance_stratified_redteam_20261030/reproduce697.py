"""Fresh owned empty-storage end-to-end replay, retaining all historical outputs."""
import os
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import argparse,datetime,pathlib,shutil,json
import base697 as B
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--output',default='reproduction',help='New directory name inside this task generated/, must not exist')
args=parser.parse_args()
assert pathlib.Path(args.output).name==args.output and args.output not in ('','.','..')
original=B.D;dest=B.G/args.output;dest.mkdir(exist_ok=False)
# Only runtime output root/clock change. All original code/scientific pins remain frozen.
B.D=dest;B.G=dest/'generated';B.F=B.G/'factory';B.G.mkdir();B.START=datetime.datetime.now(datetime.timezone.utc)
for name in ['PROTOCOL.json','FREEZE.json']:shutil.copyfile(original/name,dest/name)
B.save(dest/'REPLAY_RUNTIME.json',{'start_utc':B.START.isoformat(),'source_code':str(original),'fresh_output':str(dest),'changed':'runtime output root and start only; no scientific seed/rule change'})
B.authenticate();B.audit()
from controls697 import controls
controls()
from supplement697 import supplemental
supplemental()
from study697 import pilot,census,validate
pilot();census();validate()
B.save(dest/'REPLAY_STATUS.json',{'status':'AGREES_FINITE','original_report':str(original),'full_output':str(dest)})
print('AGREES_FINITE: fresh full512 controls/pilot/census/discovery/seed/report replay complete')
