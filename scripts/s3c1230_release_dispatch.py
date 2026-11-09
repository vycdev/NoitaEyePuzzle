from s3c1230_release import *
from s3c1230_release_pruned import solve_pruned
if __name__=='__main__':
 spec=read(sys.argv[1]);out=(solve_pruned if spec.get('oracle_one')else solve_release)(spec,float(sys.argv[3]));write(sys.argv[2],out)
