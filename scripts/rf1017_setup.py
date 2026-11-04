"""Copy authenticated earlier puzzle inputs into this task's ignored workspace."""
from rf1017_common import *
import shutil

def main():
 old=ROOT/'results/tolerant_forms_1016_20261104';build=read(old/'RELATION_BUILD1016.json');p=old/'generated/relation_engine';assert sha(p)==build['binary_sha256'];assert sha(ROOT/'scripts/tf1016_relation.cpp')==build['source_sha256']
 for source,target in[(p,G/'relation_engine'),(old/'generated/null1016.dylib',G/'null1017.dylib')]:
  if not target.exists():shutil.copy2(source,target)
  assert sha(source)==sha(target)
 for z in read(old/'PINS1016.json')['build1011']['tables']:
  n=f'{z["A"]}_M61_A4.actions';src=old/'generated/tables'/n;assert sha(src)==z['sha256']
  if not(G/'tables'/n).exists():shutil.copy2(src,G/'tables'/n)
 for z in read(ROOT/'results/marathon74_1012_20261104/MENU_FREEZE1012.json')['menus']:
  n=f'menu_{z["family"]}_A{z["A"]}.json';src=old/'generated'/n;assert sha(src)==z['sha256']
  if not(G/n).exists():shutil.copy2(src,G/n)
 print('owned inputs authenticated')
if __name__=='__main__':main()
