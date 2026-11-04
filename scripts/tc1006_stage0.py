import sys;sys.dont_write_bytecode=True
from tc1006_common import *
def main():
 clock('stage0_before');pins=[]
 files=['scripts/tol1001_engine.cpp','scripts/tol1001_search.py','scripts/tol1001_physical.py','scripts/tol1001_physical27.py','scripts/tol1001_nulls.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/fpm991_engine.cpp','scripts/a30fn993_engine.cpp','scripts/c1k1_eye_frame933.py','results/c1k1_eye_screen_933_20261102/EYE_INPUT933.md','results/tolerant_crib_1001_20261104/ORTHOGRAPHY1001.md','results/tolerant_crib_1001_20261104/PILOT_INPUT_SEAL1001.json','results/tolerant_crib_1001_20261104/generated/inputs/PILOT_p0.in','results/tolerant_crib_1001_20261104/generated/outputs/PILOT_p0.jsonl','results/tolerant_crib_1001_20261104/generated/inputs/GATE_27_p0_m0302_v0.in','results/tolerant_crib_1001_20261104/generated/outputs/GATE_27_p0_m0302_v0.jsonl','results/tolerant_crib_1001_20261104/generated/tables/27_M61_A4.actions','results/marathon72_1002_20261104/MENU1002.json','results/marathon68_980_20261103/MENU_INDEX980.json']
 # The framing document's committed location comes from the historical pin receipt.
 if not(ROOT/files[10]).exists():
  paths=subprocess.check_output(['git','ls-files','results/*/EYE_INPUT933.md'],text=True).splitlines();assert len(paths)==1;files[10]=paths[0]
 for p in files:
  assert(ROOT/p).is_file(),p
  pins.append(dict(path=p,sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size))
 menu=LANE3/'results/marathon72_1002_20261104/generated/menu_A27.json';m=read(menu);spec=next(x for x in read(ROOT/'results/marathon72_1002_20261104/MENU1002.json')['arms']if x['A']==27)
 assert sha(menu)==spec['menu_sha256'];assert {k:len(v)for k,v in m.items()}=={'D1':1000,'D2':100,'real':1000}
 assert all(list(map(len,x['prefixes']))==SHAPES[188]for kind in m.values()for x in kind)
 pins.append(dict(path=str(menu),sha256=sha(menu),bytes=menu.stat().st_size));menus=[dict(A=27,real=1000,D1=1000,D2=100,shape=SHAPES[188],read_only_lane3=True)]
 idx=read(ROOT/'results/marathon68_980_20261103/MENU_INDEX980.json')
 for k in ['A30_real','A30_decoy']:
  s=idx[k];p=ROOT/s['path'];assert sha(p)==s['sha256'];a=[json.loads(x)for x in p.read_text().splitlines()];assert len(a)==s['entries'];assert all(all(len(z)>=n for z,n in zip(x['prefixes'],SHAPES[188]))for x in a)
  pins.append(dict(path=s['path'],sha256=sha(p),bytes=p.stat().st_size))
 menus.append(dict(A=30,real=2000,decoy=200,cropped_shape=SHAPES[188]))
 subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tol1001_engine.cpp'),'-o',str(G/'old1001')],check=True,capture_output=True)
 table=ROOT/'results/tolerant_crib_1001_20261104/generated/tables/27_M61_A4.actions';replays=[]
 for tag,name in [('pilot','PILOT_p0'),('e0','GATE_27_p0_m0302_v0')]:
  ip=ROOT/'results/tolerant_crib_1001_20261104/generated/inputs'/(name+'.in');op=ROOT/'results/tolerant_crib_1001_20261104/generated/outputs'/(name+'.jsonl');dest=G/'outputs'/('S0_'+tag+'.jsonl');t=time.monotonic()
  with ip.open()as fi,dest.open('w')as fo:subprocess.run([str(G/'old1001'),str(table)],stdin=fi,stdout=fo,check=True,timeout=90)
  old=[json.loads(x)for x in op.read_text().splitlines()];new=[json.loads(x)for x in dest.read_text().splitlines()]
  if tag=='e0':
   assert old[:-1]==new[:-1] and new[-1]['hits']>0
   assert {k:v for k,v in old[-1].items()if k!='seconds'}=={k:v for k,v in new[-1].items()if k!='seconds'}
  else:assert new[-1]['status']=='UNKNOWN'and new[-1]['last_keyword']==[0,0,0,0]and new[-1]['hits']==0
  append(G/'replays.jsonl',dict(name=name,input=str(ip),output=str(dest),input_sha256=sha(ip),output_sha256=sha(dest),summary=new[-1]))
  replays.append(dict(tag=tag,status=new[-1]['status'],hits=new[-1]['hits'],wall_seconds=time.monotonic()-t,old_nodes=old[-1]['nodes'],new_nodes=new[-1]['nodes'],exact_nonclock_match=tag=='e0'))
 write(R/'PINS1006.json',dict(pins=pins,menus=menus,replays=replays,eye_values_read=False,owned=['scripts/tc1006_*','results/tolerant_bound_1006_20261104/','notes/TOLERANT_BOUND_20261104.md','required shared ledger/map closeout']))
 clock('stage0_checkpoint',pins=len(pins),replays=replays)
if __name__=='__main__':main()
