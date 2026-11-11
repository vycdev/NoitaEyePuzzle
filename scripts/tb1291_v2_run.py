"""Corrected TCBEAM storage revision; first revision is uncredited preflight.

The original short move index cannot represent the 68,356 legal actions for
letter14 at p29. This revision changes that index to int and checks every p29
domain index, then reruns the original finite checks and required FI50 control.
Model, LM, budget, readers, beam policy and synthetic inputs are unchanged.
"""
import ast
from pathlib import Path
_base=Path(__file__).with_name('tb1291_run.py')
_tree=ast.parse(_base.read_text())
_paths={
    'generated/tb1291':'generated/tb1291/v2',
    'results/tcbeam_1291_20261111':'results/tcbeam_1291_20261111/v2',
    'scripts/tb1291_run.py':'scripts/tb1291_v2_run.py',
    'scripts/tb1291_beam.cpp':'scripts/tb1291_v2_beam.cpp',
}
for _node in ast.walk(_tree):
    if isinstance(_node,ast.Constant) and isinstance(_node.value,str) and _node.value in _paths:
        _node.value=_paths[_node.value]
_tree.body=[_node for _node in _tree.body if not (isinstance(_node,ast.If) and isinstance(_node.test,ast.Compare) and isinstance(_node.test.left,ast.Name) and _node.test.left.id=='__name__')]
exec(compile(_tree,str(_base)+':v2_paths','exec'),globals())
_original_child=child
_original_dump=dump
def child(args,tag,timeout):
    row=_original_child(args,tag,timeout)
    if tag=='compile' and row['returncode']==0:
        check=_original_child([G/'beam','--domaincheck'],'domain_indices',30)
        assert check['returncode']==0,('P29_MOVE_DOMAIN_INDEX_CHECK_FAILED',check)
        _original_dump('DOMAIN_INDICES',read(G/'tmp/domain_indices.log'))
    return row
def dump(name,obj):
    if name=='PROTOCOL':
        obj['pins'].append(pin(_base))
        obj['revision']='v2: int move index; every p29 candidate index independently round-tripped before toy/full-key checks. v1 uncredited implementation preflight, not a recovery result.'
        obj['domain_indices']=pin(R/'DOMAIN_INDICES.json')
    return _original_dump(name,obj)
if __name__=='__main__':
    if sys.argv[1]=='stage0':stage0()
    elif sys.argv[1]=='solve':solve(sys.argv[2],float(sys.argv[3]))
