"""Prepare task-owned executable modes before frozen selector worker exports."""
from cs1356_stage1 import *

def prepare_exports():
    clock('worker_export_preparation_before',True);rows=[]
    for cfg in read(R/'FREEZE.json')['development_states']:
        root,cp=export(cfg);binary=root/'generated/cs1356/confidence';binary.chmod(binary.stat().st_mode|0o111)
        assert pin(binary)['sha256']==pin(G/'confidence')['sha256']
        # copyfile truncates an existing destination while retaining its mode;
        # the unchanged frozen export can therefore safely repeat this copy.
        shutil.copyfile(G/'confidence',binary);assert os.access(binary,os.X_OK)
        dest=root/'generated/cs1356/outputs/EXPORT_TOY_CHECK.json';assert timed([binary,G/'inputs/tiny_1356001.txt',dest],'export_check_'+cfg['tag'],15)==0
        d=read(dest);assert d['baseline_hits']==15 and d['status']=='EXHAUSTIVE'
        assert sum(x is not None for cr in read(root/'generated/cs1356/inputs/packet.json')['crib'] for x in cr)==449
        rows.append(dict(tag=cfg['tag'],binary_sha256=pin(binary)['sha256'],executable=True,toy_replay=True,no_answers_exported=not list(root.glob('**/answers'))))
    dump('EXPORT_CHECK',dict(status='PASS',initial_attempt='Two workers exited before launching any native research child because copyfile created a non-executable destination. Both were reaped; no development selection or grading happened.',correction='Precreate all eight input-only exports and set execute bits on task-owned confidence copies. Subsequent unchanged copyfile retains destination mode. Frozen source bytes, settings and selector objective unchanged.',rows=rows,source=pin(Path(__file__)),awake_seconds=clock('worker_export_preparation_after')))
    checkpoint('verify input-only worker exports and executable copies',extra=['scripts/cs1356_export_check.py'])
if __name__=='__main__':prepare_exports()
