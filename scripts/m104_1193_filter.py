"""Post-freeze public-puzzle prefilter; no parameter fitting."""
from m104_1193_prefilter import *
if __name__=='__main__':
 x=read(sys.argv[1]);out={}
 for name,rows in x['banks'].items():
  out[name]=[prefilter(x['ct'],[[ABC.index(c)for c in s[:12]]for s in e.get('letters',e.get('prefixes'))])for e in rows]
 write(sys.argv[2],out)
