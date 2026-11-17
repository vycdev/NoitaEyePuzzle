"""Reproduce one frozen synthetic restart in new ignored storage, no answers."""
import time
REPLAY_STARTED_MONO=time.monotonic()
import pf1360_common as c
from pf1360_common import *

def main():
    import argparse, signal
    from scipy.optimize import linear_sum_assignment
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case',choices=['fresh0_en','fresh1_en','fresh2_fi','fresh3_fi','fresh_null_en'])
    parser.add_argument('restart',type=int)
    parser.add_argument('--output',help='New directory under generated/pf1360/reproductions; never overwrites a saved run')
    args=parser.parse_args();assert 1<=args.restart<=30
    frozen=read(R/'FREEZE.json')
    for p in frozen['pins']+[frozen['accept_rule_source'],frozen['driver_source'],frozen['portfolio_source']]:assert pin(ROOT/p['path'])==p
    spec=next(r for r in frozen['cases'] if r['tag']==args.case)
    assert pin(ROOT/spec['input']['path'])==spec['input']
    parent=G/'reproductions';dest=Path(args.output).resolve() if args.output else parent/(args.case+f'_r{args.restart:02d}')
    assert dest.resolve().is_relative_to(parent.resolve()) and not dest.exists()
    for folder in ('tmp','cache','inputs','outputs','receipts'): (dest/folder).mkdir(parents=True,exist_ok=True)
    (dest/'.gitignore').write_text('*\n')
    for name in ('search','lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
        shutil.copyfile(G/name,dest/name)
    (dest/'search').chmod(0o755)
    inp=dest/'inputs'/Path(spec['input']['path']).name;shutil.copyfile(ROOT/spec['input']['path'],inp)
    c.G=dest;c.R=dest/'receipts'
    os.environ.update(TMPDIR=str(dest/'tmp'),TMP=str(dest/'tmp'),TEMP=str(dest/'tmp'),XDG_CACHE_HOME=str(dest/'cache'),CLANG_MODULE_CACHE_PATH=str(dest/'cache/clang'))
    c.dump('START',dict(start_utc=utc(),start_monotonic=time.monotonic(),reproduction_only=True,original_freeze=pin(R/'FREEZE.json')))
    c.signal=signal;c.linear_sum_assignment=linear_sum_assignment
    for filename,names in [('rx1254_soft.py',{'sinkhorn','evidence','initialise'}),('nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'}),('tt1298_child.py',{'prepare','solve'})]:c.defs(ROOT/'scripts'/filename,names)
    seed=frozen['seeds'][args.case][args.restart-1];out=dest/'outputs/result.json'
    os.environ['TT1298_STARTED_MONO']=str(REPLAY_STARTED_MONO)
    c.solve(inp,out,1200,seed)
    assessment=c.assess(read(inp),read(out),frozen['threshold'])
    c.dump('REPLAY',dict(case=args.case,restart=args.restart,seed=seed,cap=1200,output=pin(out),assessment=assessment,answers_opened=False,limit='Fresh rerun of the unchanged wall-budgeted method;proposal count and output hash may differ with scheduling. Never new gate credit.'))
    print(json.dumps(dict(output=pin(out),assessment=assessment)))

if __name__=='__main__':main()
