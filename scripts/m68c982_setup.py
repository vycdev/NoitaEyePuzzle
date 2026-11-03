from m68c982_common import *
def main():
 boundary('0 pins begin');old=ROOT/'results/marathon68_980_20261103';fr=load(ROOT/'results/fn_redteam_976_20261103/LADDER_FREEZE976.json');pins={};expected=load(old/'PINS980.json')['files'];p972=load(ROOT/'results/free_naming_crib_972_20261103/PINS.json')['files']
 paths=['scripts/fnrt976_engine.cpp','scripts/fnrt976_run.py','scripts/fnc972_engine.cpp','scripts/fnc972_rules.cpp','scripts/fnc972_reference.py','scripts/engrt949_model.py','scripts/alph969_source.py','scripts/alph969_shortref.py']
 paths += ['scripts/m68_980_'+s for s in ['common.py','pilot.py','forms.py','verify.py','cross.cpp']]
 paths += ['scripts/fnc972_nullkernel.cpp','scripts/fnc972_nulldetect.cpp']
 paths += ['results/marathon68_980_20261103/'+s for s in ['MENU_INDEX980.json','CELL_TABLE980.json','PRICING980.json','PINS980.json','BUILD980.json']]
 paths += ['results/fn_redteam_976_20261103/LADDER_FREEZE976.json','results/free_naming_crib_972_20261103/PILOT_FREEZE.json']
 for rel in paths:
  p=ROOT/rel;actual=sha(p);e=expected.get(str(p),p972.get(rel));want=e['sha256']if e else fr['files'].get(rel)
  assert want is None or actual==want,(rel,actual,want)
  pins[rel]=dict(sha256=actual,bytes=p.stat().st_size,historical_pin_checked=want is not None)
 assert sha(old/'MENU_INDEX980.json')==load(old/'REQUEST_DRAFT_980.json')['menu_index_sha256']
 for item in load(old/'MENU_INDEX980.json').values():
  p=ROOT/item['path'];assert sha(p)==item['sha256'];assert sum(1 for _ in p.open())==item['entries'];pins[item['path']]=item
 t=time.monotonic();subprocess.run(['clang++','-O3','-Wno-unqualified-std-cast-call','-std=c++17','scripts/fnrt976_engine.cpp','-o',str(GEN/'engine')],check=True);charge('build976',time.monotonic()-t)
 assert sha(GEN/'engine')==fr['files']['results/fn_redteam_976_20261103/generated/engine']
 pins[str((GEN/'engine').relative_to(ROOT))]=dict(sha256=sha(GEN/'engine'),historical_pin_checked=True)
 save(OUT/'PINS982.json',dict(files=pins,eye_packet_sha256_record_only=load(old/'PINS980.json')['eye_packet_sha256_record_only'],eye_bytes_read=False,compiler=subprocess.run(['clang++','--version'],capture_output=True,text=True).stdout))
 boundary('0 pins pass checkpoint')
if __name__=='__main__':main()
