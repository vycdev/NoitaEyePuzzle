from osf999_common import *
from osf999_free_exact import exact
if __name__=='__main__':
 path,A,tag,cap,out=sys.argv[1:];z=exact(read(path)['ciphertext'],int(A),tag,float(cap));write(out,z)
