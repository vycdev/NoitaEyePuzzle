"""Replay exposed frozen inputs in a new owned directory, without editing source pins."""
import argparse,datetime,json,sys
from pathlib import Path
import experiment as e
import pipeline as p

CORE={'experiment.py','pipeline.py','cnf.py','physical.py','encoding308.py','controls.py','stages.py','PROTOCOL_DEVELOPMENT.md','budget_rehearsal.py'}

def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--freeze',type=Path,default=e.H/'FREEZE.json');ap.add_argument('--label',default='main_replay');ap.add_argument('--run',action='store_true');ap.add_argument('--check-only',action='store_true');args=ap.parse_args()
 f=json.loads(args.freeze.read_text())
 if set(f['code'])!=CORE:raise ValueError('unexpected frozen source allowlist')
 mismatch=[name for name,pin in f['code'].items() if e.digest(e.H/name)!=pin]
 if mismatch:raise ValueError('code pin mismatch: '+','.join(mismatch))
 import pysat
 if pysat.__version__!=f['pysat_version']:raise ValueError('python-sat version differs from frozen package')
 print(json.dumps({'code_pins_match':True,'settings':f['settings'],'caps':f['case_caps_s'],'seeds':f['seeds'],'mode':'exposed-seed computational replay, never a fresh blind main'}))
 if args.check_only or not args.run:return
 if not args.label.replace('_','').isalnum():raise ValueError('label must be letters/numbers/underscores')
 if list(e.G.glob(args.label+'_*')) or (e.H/(args.label.upper()+'_SEAL.json')).exists():raise ValueError('replay label already exists; preserve prior outputs')
 # Only the deadline origin changes in memory. Every source byte and model/cap pin remains unchanged.
 now=datetime.datetime.now(datetime.timezone.utc);e.START=now;p.START=now;e.enc.START=now
 s=f['settings'];rows,receipt=p.execute_cohort(args.label,f['seeds'],s['n'],s['A'],s['l'],f['case_caps_s'],pins=f['code'])
 e.dump(e.H/(args.label.upper()+'_REPLAY_VALIDATION.json'),{'complete':True,'source_freeze':e.digest(args.freeze),'code_pins_match':True,'cohort':receipt,'interpretation':'Previously exposed seeds; computational validation only. Timing/order/censoring can differ with machine load.'})
 e.dump(e.H/(args.label.upper()+'_GENERATED_MANIFEST.json'),{'files':[{'path':str(x.relative_to(e.H)),**e.digest(x)} for x in sorted(e.G.glob(args.label+'_*')) if x.is_file()]})

if __name__=='__main__':main()
