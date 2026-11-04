"""Pins, exact predecessor replays and capped puzzle-call diagnosis."""
from fn1004_common import *
from fn1004_models import write_table
from fn1004_extract import windows,normalized_map
from fn1004_tree import census,prefix
from fn1004_tree_recount import census as recount
from fn1004_counts import unique_total
from fn1004_plants import menu_plant
from fn1004_search import call,hits
OLD=ROOT/'results/marathon72_1002_20261104'; OG=OLD/'generated'
CELLS=[('KAL_FI','R2',30),('KANTELETAR','R2',30),('KAL_FI','R2',27),('KAL_FI','R1',27)]
def main():
 clock('stage0_before')
 paths=['scripts/m72_1002_'+n+'.py' for n in ['tree','tree_recount','counts','menus','plants','extract','search','models','physical','nulls','campaign']]+['scripts/fpm991_engine.cpp','scripts/a30fn993_engine.cpp','scripts/fpm991_physical.py','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp']
 specs=[x for x in read(OLD/'PROPOSALS1002.json')['sources']if x['id']in ['KAL_FI','KAL_EN','KANTELETAR']]
 pins=dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths},sources={s['id']:dict(path=s['path'],sha256=sha(ROOT/s['path']))for s in specs},packet_metadata_only=read(OLD/'PINS1002.json')['packet_metadata_only'],workers=1,eye_read=False,eye_hash=False)
 write(R/'PINS1004.json',pins);write(G/'source_specs.json',specs)
 for A,src in [(27,'scripts/fpm991_engine.cpp'),(30,'scripts/a30fn993_engine.cpp')]:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/src),'-o',str(G/f'engine{A}')],check=True,capture_output=True)
  for m in ['M61_A4','M61_A1']:write_table(m,G/'tables'/(m+(''if A==30 else'_A27')+'.actions'),A)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1004.dylib')],check=True,capture_output=True)
 counts=[]
 for source,rep,A in CELLS:
  s=next(s for s in specs if s['id']==source);rows,audit=windows(s,A,rep);tag=f'{source}_{rep}_{A}';write(G/f'windows_{tag}.json',rows)
  c=census(rows);u=unique_total(rows);old=next(x for x in read(OLD/'COUNTS1002.json')['cells']if x['cell']==tag)
  assert c==old['counts']and u==old['distinct_cribs_total']and recount(rows)['total']==c['total']
  counts.append(dict(cell=tag,counts=c,distinct=u,window_sha256=sha(G/f'windows_{tag}.json')))
 # Rebuild the A30 menu from its canonical source tuples and unchanged controls.
 from fn1004_counts import d1
 rows=read(G/'windows_KANTELETAR_R2_30.json');es,_,_=prefix(rows,1000)
 for e in es:e.update(id='KANTELETAR_R2_30:'+e['id'],source='KANTELETAR',representation='R2',A=30,kind='real')
 oldmenu=read(OG/'menu_A30.json');assert es[2:]==oldmenu['real']
 # D1 uses the exact predecessor seed, not this task's new seed space.
 m=dict(real=es[2:],D1=d1(es[2:],30,1002100000),D2=oldmenu['D2']);write(G/'replayed_menu1002_A30.json',m);assert sha(G/'replayed_menu1002_A30.json')==sha(OG/'menu_A30.json')
 e=read(OG/'power_reserved_A30.json')[0];spec=next(s for s in specs if s['id']==e['source']);source=normalized_map((ROOT/spec['path']).read_text(),30,'R1')[1]
 ans,ct=menu_plant(e,source,30,1002500000);assert ct==read(OG/'inputs/POWER_A30_0.json')['ct'];assert ans['text']==read(OG/'answers/POWER_A30_0.json')['text']
 s=call('REPLAY1002_A30_TRUE','M61_A4',ct,[[ALPH[30].index(c)for c in x]for x in e['prefixes']],A=30);assert any(h['text']==ans['text']for h in hits(s['name']))
 write(R/'REPLAY1004.json',dict(passed=True,counts=counts,A30_menu_sha256=sha(G/'replayed_menu1002_A30.json'),truth_call=s,truth_correct=1027,seed=1002500000))
 write(R/'BUILD1004.json',{str(p.relative_to(ROOT)):sha(p)for p in list((G/'tables').glob('*.actions'))+[G/'engine27',G/'engine30',G/'null1004.dylib']})
 clock('stage0_checkpoint',passed=True)
def diagnose():
 clock('stage1_diagnosis_before');oldcalls=[json.loads(s)for s in (OG/'calls1002.jsonl').read_text().splitlines()];out=[]
 m=read(OG/'POWER_menu_A30_1.json');ans=read(OG/'answers/POWER_A30_1.json');true=m['real'][ans['hidden']];ct=read(OG/'inputs/POWER_A30_1.json')['ct']
 for idx in [215,413]:
  e=m['real'][idx];crib=[[ALPH[30].index(c)for c in x]for x in e['prefixes']]
  s=call(f'DIAG1002_wrong_{idx}','M61_A4',ct,crib,cap=600,A=30)
  out.append(dict(index=idx,call=s,same_bodies=[i for i,(a,b)in enumerate(zip(e['prefixes'],true['prefixes']))if a==b],matching_characters=sum(a==b for x,y in zip(e['prefixes'],true['prefixes'])for a,b in zip(x,y)),total=188,wrong_lines=e['lines'],true_lines=true['lines'],old=next(x for x in oldcalls if x['name']==f'POWER_A30_p1_real_{idx:04d}')))
  write(R/'CAP_DIAG1004.json',dict(rows=out));clock('stage1_call_checkpoint',index=idx,status=s['status'],nodes=s['nodes'])
 clock('stage1_diagnosis_checkpoint',rows=len(out))
if __name__=='__main__': main()if sys.argv[1]=='pins'else diagnose()
