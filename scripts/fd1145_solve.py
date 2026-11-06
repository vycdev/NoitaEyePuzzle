"""Ciphertext/model-only exact puzzle consumer; no corpus or answer access."""
from fd1145_models import *
if __name__=='__main__':
 model,ip,op=sys.argv[1:];write(op,dispatch_solve(model,read(ip)['ciphertext']))
