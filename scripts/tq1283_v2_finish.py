"""Shared-ledger closeout reports only the source-disjoint primary series."""
from tq1283_v2_common import *
tree=ast.parse((ROOT/'scripts/tq1283_finish.py').read_text())
nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ('fnum','finish')]
for node in nodes:
    for v in ast.walk(node):
        if isinstance(v,ast.ImportFrom) and v.module=='tq1283_replay':v.module='tq1283_v2_replay'
exec(compile(ast.Module(body=nodes,type_ignores=[]),'tq1283_finish.py:path_adapter','exec'),globals())
if __name__=='__main__':finish()
