"""Measure reconstruction cost on exposed 1017 Finnish development material."""
from fl1024_common import *
from fl1024_constructor import make_return
from fl1024_nulls import null904
from fl1024_plants import PAIRS

def entries(A):
 es=[]
 for m in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
  if m['A']!=A:continue
  src=OG/f'menu_{m["family"]}_A{A}.json';dst=G/src.name
  if not dst.exists():shutil.copy2(src,dst)
  assert sha(dst)==m['sha256'];menu=read(dst)
  for kind in['real','D1','D2']:
   for e in menu[kind]:es.append(dict(e,family=m['family']))
 assert len(es)==408
 return es
