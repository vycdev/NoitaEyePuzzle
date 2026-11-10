"""One timed minimum-puncture child for synthetic puzzle windows."""
from ed1286_common import *
if __name__=='__main__':
    inp,out,cap=sys.argv[1:];x=read(inp)
    z=Instance(x['ciphertext'],x['windows'],x['base']).solve(cap=float(cap),enumerate_cap=1,save=out)
    write(out,z)
