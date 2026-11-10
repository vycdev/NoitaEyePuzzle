"""Exact1254soft function bytes, evaluated with owned1256bookkeeping globals."""
from rd1256_common import *
import numpy as np
_source=ROOT/'scripts/rx1254_soft.py'
_tree=ast.parse(_source.read_text());exec(compile(ast.Module(body=[x for x in _tree.body if isinstance(x,ast.FunctionDef)],type_ignores=[]),str(_source),'exec'),globals())
