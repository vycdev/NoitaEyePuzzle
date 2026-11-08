"""Ciphertext-only map windows are ordering hints, never copy constraints."""
from ct1195_common import *
import ctypes, numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
def hints(ct,m):
 if len(ct)!=9 or m['n']!=83:return []
 hits=independent_detect(ct)
 return sorted(hits,key=lambda h:(-h['n'],-h['rich'],h['i'],h['j'],h['s'],h['u']))[:64]
def proof():
 m=host('LP');witnesses=[]
 for d in range(13):
  f={};bad=None
  for j in range(13):
   for a in range(27):
    x=m['maps'][0][0][j][a];y=m['maps'][0][0][(j+d)%13][a]
    if x in f and f[x][0]!=y and bad is None:bad=dict(x=x,first=f[x],second=[y,j,a])
    f.setdefault(x,[y,j,a])
  witnesses.append(dict(offset=d,single_glyph_map_possible=bad is None,conflict=bad))
 assert witnesses[0]['single_glyph_map_possible'];assert all(not r['single_glyph_map_possible'] for r in witnesses[1:])
 return dict(status='PROVED',same_text='Between reset overwrites, equal letters give equal reusable steps; subtracting the two phase recurrences leaves one constant offset d mod13. Simultaneous resets replace d by the public reset-phase difference. Unsynchronized resets break this constant-offset premise.',glyphs='Let T_c(j,a)=C_c(P_j((a+1)^5 mod83)). Equal windows emit sigma(T_c(j,a)) and sigma(T_e(j+d,a)). At d=0 and fixed chart contexts they are related by sigma*C_e*C_c^-1*sigma^-1 and hence have isomorphic equality patterns. At nonzero d no universal glyph map exists; the finite conflicts below witness this on all 27 letters and 13 phases. A particular window may still be isomorphic by chance.',converse='Ciphertext isomorphism does not imply equal plaintext or any particular phase offset. Use detector windows only to reorder choices; every original action branch remains.',offset_checks=witnesses,detector=pin(ROOT/'scripts/rt1065_native.cpp'))
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='build':os.execv('/usr/bin/clang++',['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rt1065_native.cpp'),'-o',str(G/'independent.dylib')])
 write(R/'COPY_ANCHORS1191.json',proof())
