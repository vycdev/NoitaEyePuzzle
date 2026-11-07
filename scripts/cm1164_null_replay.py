"""Parent null and exact seed replay inside the sole authorized Eye stage."""
from cm1164_inputs import *
if __name__=='__main__':
    ct=read(sys.argv[1])['ciphertext'];seed=int(sys.argv[3]);a=parent_null(ct,seed);b=parent_null(ct,seed);assert a==b
    if a['status']=='PASS':a['certificate']['seed_replay_equal']=True
    else:a['seed_replay_equal']=True
    write(sys.argv[2],a)
