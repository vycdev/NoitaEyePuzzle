from pd1086_solver import *
_base_solve=solve
def solve(m,ct,label,**kw):return _base_solve(m,ct,label,binary='search_reach',**kw)
