"""Task-owned strict parent-null construction from the frozen public law."""
from cb1183_common import *
from cb1183_geometry import lcp
import copy,ctypes,numpy as np

def pattern(row):
 seen={};return [seen.setdefault(x,len(seen))for x in row]
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
if __name__=='__main__':
 x=read(sys.argv[1]);a,c=make_null(None,x['parent'],x['seed'],truth=None);b,d=make_null(None,x['parent'],x['seed'],truth=None);assert a==b and c==d
 write(sys.argv[2],dict(status='PASS',ciphertext=a,certificate=c,seed_replayed=True))
