"""Preserve the frozen replay helper; check reflections within each test domain.

A reflection of the full M1-3 host is legal, but fixed-u/c reduced controls
exclude that alternative from their deliberately restricted key menus.
The scalar physical algorithm and every actual returned-key check are retained.
"""
from hv1201_common import *
source_path=ROOT/'scripts/hv1201_replay.py'
source=source_path.read_text()
old="if k['power']==1:"
new="if k['power']==1 and (-k['multiplier'])%83 in c['multipliers'] and (k['shift']+(c['alphabet']+1)*k['multiplier'])%83 in c['shifts']:"
assert source.count(old)==1
source=source.replace(old,new)
nodes=[n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef)and n.name in('physical','main')]
assert len(nodes)==2
exec(compile(ast.Module(body=nodes,type_ignores=[]),str(__file__),'exec'),globals())
if __name__=='__main__':
 main()
 p=R/'REPLAY1201.json';out=read(p);out.update(implementation=pin(__file__),preserved_frozen_helper=pin(source_path),reflection_scope='Only reflections inside the input control key domains are tested; all actual returned keys and every full-host S1199reflection are checked.');write(p,out)
