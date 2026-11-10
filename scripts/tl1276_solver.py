"""Budget-only adapter for the pinned 1266 synthetic puzzle solver."""
from tl1276_common import *
if __name__ == '__main__':
    p=read(sys.argv[1]); cap=p['cap']; assert cap in (600,3600)
    h=setup_modules(cap/600)
    out=h.solve(p,sys.argv[2])
    print(out['status'], out['seconds'], flush=True)
