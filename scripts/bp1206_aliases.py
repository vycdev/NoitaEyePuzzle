"""Expand every proved outer-tuple alias of a returned puzzle key.

For e=1 there are exactly two: (u,c) and (-u,c+28u) mod83.
The source transport is a->26-a, tau'[26-a]=tau[a], sigma unchanged.
Every other bijective exponent has a singleton class. No tuple is discarded
on an empirical hash collision: support fingerprints only prove separation.
"""
from bp1206_models import *
def expand(o,cfg,ct):
 valid(o,cfg,ct);out=[o]
 if o['key']['power']==1:
  k=resultkey(o);kk=k|dict(multiplier=(-k['multiplier'])%83,shift=(k['shift']+28*k['multiplier'])%83,tau=k['tau'][::-1])
  q=o|dict(key={a:b for a,b in kk.items()if a!='tau'},tau=kk['tau'],plaintext=[[26-a for a in row]for row in o['plaintext']]);valid(q,cfg,ct);out.append(q)
 return out
if __name__=='__main__':
 o=read(sys.argv[1]);cfg=next(c for c in designs()if c['name']==sys.argv[2]);ct=read(sys.argv[3])['ct'];write(sys.argv[4],dict(aliases=expand(o,cfg,ct),all_reencrypted=True))
