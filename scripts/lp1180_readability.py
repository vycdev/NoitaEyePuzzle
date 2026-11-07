"""Inherited frozen A27v3, report-only and never used by the puzzle solver."""
from lp1180_common import *
import numpy as np
_MODEL=None
defs(ROOT/'scripts/fs1076_readability.py',{'model'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def prepare():
 old=read(ROOT/'results/marathon101_1175_20261107/READABILITY1175.json')
 for p in [old['table']]+[x['normalized'] for x in old['training']]:
  assert pin(p['path'])==p
  dst=G/('lm27.npy' if p==old['table'] else 'books/'+Path(p['path']).name);dst.write_bytes((ROOT/p['path']).read_bytes())
 model();assert pin(G/'lm27.npy')['sha256']==old['table']['sha256'];return dict(rule=pin(ROOT/'results/marathon101_1175_20261107/READABILITY1175.json'),model=pin(G/'lm27.npy'),code=[pin(ROOT/'scripts/fs1076_readability.py'),pin(ROOT/'scripts/m74g_1014_v3.py')])
def score(pt):
 a=features(pt);b=independent_features(pt);assert all(abs(a[k]-b[k])<1e-7 for k in a);return a
if __name__=='__main__':
 if sys.argv[1]=='prepare':write(sys.argv[2],prepare())
 else:write(sys.argv[2],score(read(sys.argv[1])['plaintext']))
