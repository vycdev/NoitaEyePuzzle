"""Rebuild synthetic validation and literal counts; never rerun Eye searches."""
import os,sys,datetime,pathlib,subprocess,shutil,json,hashlib
sys.dont_write_bytecode=True
root=pathlib.Path(__file__).resolve().parents[1];base=root/'results/tolerant_windows_1015_20261104'
out=base/'generated'/('reproduction_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'))
os.environ['TT1015_OUTPUT_ROOT']=str(out);os.environ['PYTHONDONTWRITEBYTECODE']='1'
from tt1015_common import *
for name in ['RESERVATIONS1015.json','ROLES1015.json']:shutil.copy2(BASE_R/name,R/name)
for book in read(R/'RESERVATIONS1015.json')['books']:
 for name in [f'pg{book["book"]}.txt',f'A{book["A"]}_{book["book"]}.txt']:
  shutil.copy2(BASE_R/'generated/books'/name,G/'books'/name)
 assert sha(G/'books'/f'pg{book["book"]}.txt')==book['raw_sha256']
subprocess.run(['clang++','-O2','-std=c++17',str(ROOT/'scripts/tt1015_counter.cpp'),'-o',str(G/'counter')],check=True)
for name in ['tt1015_controls.py','tt1015_extra_controls.py']:
 subprocess.run([sys.executable,str(ROOT/'scripts'/name)],check=True,env=os.environ)
subprocess.run([sys.executable,str(ROOT/'scripts/tt1015_census.py'),'--e0'],check=True,env=os.environ)
if '--census'in sys.argv:subprocess.run([sys.executable,str(ROOT/'scripts/tt1015_census.py')],check=True,env=os.environ)
print(R)
