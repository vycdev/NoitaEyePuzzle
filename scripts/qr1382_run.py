"""Serial reproduction of the static QRORB analysis; never executes game code.

Use --replay for a new three-hour reproduction clock after the owner run date.
The original run's clock cannot be reset without explicitly selecting that flag.
"""
import argparse,datetime,os,subprocess,sys
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--replay',action='store_true');args=p.parse_args()
root=Path(__file__).resolve().parents[1]
if args.replay:
    now=datetime.datetime.now(datetime.timezone.utc)
    os.environ['QR1382_REPLAY_START']=now.isoformat()
    replay=root/'generated/qr1382'/('replay_'+now.strftime('%Y%m%dT%H%M%S%fZ'))
    os.environ['QR1382_BULK']=str(replay/'bulk')
    os.environ['QR1382_OUT']=str(replay/'receipts')
    print('Reproduction output:',replay,flush=True)
os.environ['PYTHONDONTWRITEBYTECODE']='1'
for key in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[key]='1'
commands=[['extract'],['modules'],['trace','--initial'],['trace_receipt'],['noise'],['comment'],['noise_controls'],['generators'],['noise_model'],['generator_rows'],['noise_conditional'],['control_alignment'],['copy_qr'],['noise_diag'],['finalize']]
for command in commands:
    subprocess.run([sys.executable,str(root/'scripts'/('qr1382_'+command[0]+'.py')),*command[1:]],cwd=root,env=os.environ,check=True)
