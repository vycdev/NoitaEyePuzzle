from nf1192_common import *
import urllib.request, unicodedata
# Read only public source reservation metadata, excluding protected lanes.
s=(ROOT/'scripts/pp1191_stage0.py').read_text();s=s[s.index('def sources():'):s.index('\ndef main():')]
s=s.replace('len(books)==8','len(books)==9').replace('range(70000,75500)','range(71040,75500)').replace('1191','1192').replace("spare_dev_plants=list(range(1192100000,1192100002)),spare_dev_nulls=list(range(1192150000,1192150002)),", "menu_power_plants=list(range(1192500000,1192500004)),decoys_start=1192550000,")
exec(compile(s,__file__,'exec'),globals())
def main():
 clock('stage0_start');pins=[];checks=[]
 for name in ['DECODER_FREEZE1191','GATE_FREEZE1191','OWNER_GATE1191','DEVELOPMENT1191','SCALING1191','PINS1191']:
  pins.append(pin(ROOT/f'results/phaseprop_1191_20261108/{name}.json'))
 for p in ['scripts/pp1191_solver.cpp','generated/pp1191/pp1191_solver','scripts/lp1180_model.py','scripts/m101_1175_models.py','scripts/m97_1149_models.py','scripts/m101_1175_limit.py','scripts/mf1188_probe.cpp','generated/mf1188/mf1188_probe']:
  pins.append(pin(p))
 for name in ['DEV_INPUT_SEAL1188']:
  p=ROOT/f'results/lpfront_1188_20261108/{name}.json';pins.append(pin(p))
  for row in read(p)['packets']:
   for ent in [row['packet']['answer'],row['packet']['input'],row['null']]:
    assert pin(ent['path'])==ent;checks.append(ent)
 for p in ['results/lpfront_1188_20261108/DEV_LADDER1188.json','results/binact_1184_20261107/FREEZE1184.json','results/phaseprop_1191_20261108/COPY_ANCHORS1191.json']:
  pins.append(pin(p))
 write(R/'PINS1192.json',dict(start=START.isoformat(),deadline=DEADLINE.isoformat(),files=pins,historical_checks=checks,packet_sha256_metadata_only=SHA,controls=read(ROOT/'results/binact_1184_20261107/FREEZE1184.json')['controls'],read_only_generated=['pp1191','mf1188','bk1184','lp1180'],protected_lanes='No jf1190/jointfit or mg1189/m1gate scientific output read.'))
 cc,neq=union_geometry();rr=[]
 for name,n,bs in [('C8',8,list(range(9))),('C4',4,list(range(9))),('G12',12,list(range(3))),('G24',24,list(range(3))),('C12',12,list(range(9))),('H',0,[]),('R',0,[])]:
  rr.append(dict(rung=name,letters=n,bodies=bs,supplied_cells=n*len(bs),menu_cost=len({cc[b][t] for b in bs for t in range(n)}),usable=name!='H'))
 write(R/'RUNGS1192.json',dict(before_any_solver_call=True,rows=rr,cost_definition='Number of distinct supplied character positions after the committed shared-opening equality geometry, not alphabet size. H supplies all27 step bits and is diagnostic only.',selection='Cheapest powered usable rung; R first, then cost, ties shorter per-body crib, then rung name. If none cheaper than C12, reuse unchanged1191C12gate. Same-kind cap skip: if G24 caps both skip G12; C8 caps both skip C4.'))
 pre=[]
 for script,args,cap,mem,want in [('scripts/m101_1175_dummy_exact.py',[],20,1024**3,'EXIT'),('scripts/m101_1175_dummy.py',['large'],20,1024**3,'MEMORY'),('scripts/m101_1175_dummy.py',['sleep'],3,1024**3,'TIME')]:
  r=child(script,args,cap,'preflight_'+want,mem);assert r['reason']==want;pre.append(r)
 write(R/'PREFLIGHT1192.json',dict(passed=True,rows=pre))
 assert child('scripts/nf1192_stage0.py',['sources'],400,'sources')['reason']=='EXIT'
 fold();mapchecks();clock('stage0_complete');checkpoint('stage0 pins rung cost freeze reservations own-child preflight')
if __name__=='__main__':sources() if len(sys.argv)>1 else main()
