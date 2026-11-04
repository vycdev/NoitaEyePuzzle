"""Independent parsing and costing for the frozen puzzle solver packets."""
import sys
sys.dont_write_bytecode = True
from tq1011_common import *

def parse_input(p):
    z = iter(Path(p).read_text().split())
    N, A, B, base = [int(next(z)) for _ in range(4)]
    cap = float(next(z))
    limit, mode, fault, skip, e, orth = [int(next(z)) for _ in range(6)]
    domains = [[int(next(z)) for _ in range(int(next(z)))] for _ in range(4)]
    fixed = [int(next(z)) for _ in range(N)]
    ct, crib = [], []
    for _ in range(B):
        n, c = int(next(z)), int(next(z))
        ct.append([int(next(z)) for _ in range(n)])
        crib.append([int(next(z)) for _ in range(c)])
    assert not list(z)
    return dict(N=N,A=A,B=B,base=base,cap=cap,limit=limit,mode=mode,
                fault=fault,skip=skip,e=e,orth=orth,domains=domains,fixed=fixed,
                ct=ct,crib=crib)

def pcost(x,y,A,orth):
    alpha = ABC[A]
    groups = ['vw','ck'] + (['aäå','oö'] if A == 30 else [])
    return int(x != y and (not orth or not any(alpha[x] in g and alpha[y] in g for g in groups)))

def witnesses(path):
    return sorted([json.loads(s) for s in Path(path).read_text().splitlines()
                   if '"q"' in s],key=lambda h:(h['w'],h['q']))
