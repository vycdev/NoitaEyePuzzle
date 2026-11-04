"""Pin and replay only public/synthetic predecessor inputs."""
from m72_1002_common import *
from m72_1002_tree import windows,kalevala_segments,prefix,normalize
from m72_1002_models import write_table
from m72_1002_plants import menu_plant
from m72_1002_search import call,hits

def main():
 clock('stage0_before')
 paths=['scripts/kt1000_menu.py','scripts/kt1000_tree_recount.py','scripts/kt1000_plants.py','scripts/kt1000_common.py','scripts/fpm991_engine.cpp','scripts/fpm991_models.py','scripts/fpm991_physical.py','scripts/a30fn993_engine.cpp','scripts/a30fn993_models.py','scripts/a30fn993_physical.py','scripts/efrt959_nulls.py','scripts/efrt959_null_extensions.py','scripts/lfn981_null_kernel.cpp','scripts/lfn981_null_detect.cpp','scripts/c1k1_eye_frame933.py','data/reference_texts/kalevala_manifest.json','data/reference_texts/newton_ms28_manifest.json','data/reference_texts/kalevala_english_pg5186.txt','data/reference_texts/kalevala_finnish_pg7000.txt']
 pins=dict(start_utc=START.isoformat(),head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),files={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in paths},packet_metadata_only=read(ROOT/'results/a30_free_naming_993_20261104/PINS993.json')['packet_hash_only'],eye_read=False,eye_hash=False,workers=1)
 write(R/'PINS1002.json',pins)
 for A,src in [(27,'scripts/fpm991_engine.cpp'),(30,'scripts/a30fn993_engine.cpp')]:
  subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/src),'-o',str(G/f'engine{A}')],check=True,capture_output=True)
  for model in ['M61_A4','M61_A1']:write_table(model,G/'tables'/(model+(''if A==30 else'_A27')+'.actions'),A)
 subprocess.run(['clang++','-O3','-std=c++17','-shared','-fPIC',str(ROOT/'scripts/lfn981_null_kernel.cpp'),str(ROOT/'scripts/lfn981_null_detect.cpp'),'-o',str(G/'null1002.dylib')],check=True,capture_output=True)
 rows,_=windows(kalevala_segments(ROOT/'data/reference_texts/kalevala_english_pg5186.txt','en'),27)
 entries,counts,visited=prefix(rows,1000);write(G/'reproduced1000_menu.json',dict(real=entries,decoy=[]))
 old=ROOT/'results/kalevala_tree_1000_20261104/generated/menu_en_27.json'
 assert sha(G/'reproduced1000_menu.json')==sha(old)
 source=normalize((ROOT/'data/reference_texts/kalevala_english_pg5186.txt').read_text(),27)
 ans,ct=menu_plant(entries[0],source,27,1000100100);ans['hidden']=0
 previous=ROOT/'results/kalevala_tree_1000_20261104/generated/inputs/power_en_27_0.json'
 assert dict(ciphertext=ct,arm='en_A27',plant=0)==read(previous)
 s=call('REPLAY1000_POWER','M61_A4',ct,[[ALPH[27].index(c)for c in x]for x in entries[0]['prefixes']],A=27)
 hh=hits(s['name']);assert len(hh)==1 and hh[0]['text']==ans['text']and s['exhaustive']
 write(R/'REPLAY1002.json',dict(menu_sha256=sha(old),reproduced_menu_sha256=sha(G/'reproduced1000_menu.json'),counts=counts,visited=visited,seed_replay=1000100100,input_sha256=sha(previous),exact_text=True,correct=1027,call=s,passed=True))
 write(R/'BUILD1002.json',dict(files={str(p.relative_to(ROOT)):sha(p)for p in list((G/'tables').glob('*.actions'))+[G/'engine27',G/'engine30',G/'null1002.dylib']}))
 clock('stage0_checkpoint',passed=True)
if __name__=='__main__':main()
