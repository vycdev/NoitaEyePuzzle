"""Produce permitted crib inputs separately from full planted answers."""
from lp1180_model import *
if __name__=='__main__':
 x=read(sys.argv[1]);a=read(ROOT/x['answer']['path']);ct=a['ciphertext'];out={}
 for rung in ('C24','C12','M24','R'):
  p=G/f'inputs/{x["tag"]}_{rung}_packet.json';write(p,dict(config=a['config'],ct=ct,crib=crib_for(rung,a)));out[rung]=pin(p)
 write(sys.argv[2],dict(rungs=out,answer=x['answer']))
