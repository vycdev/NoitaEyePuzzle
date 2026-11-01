print('787_PIN_SUPPLEMENT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
def run():
 files=['results/clean_class_corner_20261031/base766.py','results/clean_class_corner_20261031/odd766.cpp','results/map_corner_redteam_20261031/decision759.py','results/map_corner_redteam_20261031/stages759.py','results/restart_anatomy_20261031/io768.py','results/floor_multiplicity_20261031/common770.py','results/fair_back_text_20261031/checks775.py','results/fence_rail_parity_20261031/reduce782.py']
 out={p:dict(sha256=filehash(ROOT/p),bytes=(ROOT/p).stat().st_size)for p in files if(ROOT/p).exists()}
 for p in [ROOT/'results/eye_map_source_20261030/generated/books.json']+[G/n for n in ['core751.dylib','core759.dylib','odd764.dylib','laws769.dylib','walk770.dylib','physical_fast777.dylib','slow777.dylib']]:out[str(p)]=dict(sha256=filehash(p),bytes=p.stat().st_size)
 write(D/'ADDITIONAL_CODE_PINS.json',dict(files=out,status='BOOKKEEPING_SLIP',qualification='Transitive766/base wrapper hash was omitted from the initial compact pin list. The historical tracked file was unedited throughout; initial Git status was clean and no pull occurred before scientific completion. This late explicit hash names the already-executed source; the full physical/detector/source/table replay proves zero value changes.',scientific_values_changed=0))
 checkpoint('additional_code_pins')
if __name__=='__main__':run()
