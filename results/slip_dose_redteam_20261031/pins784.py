print('784_PINS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common784 import *
paths=[]
for name in ['map_corner_redteam_20261031','clean_class_corner_20261031','floor_multiplicity_20261031','fair_back_text_20261031','slip_twin_text_20261031','marathon42_20261031']:
    paths += sorted(p for p in (ROOT/'results'/name).iterdir() if p.is_file() and p.suffix in ('.py','.cpp','.cjs','.json'))
paths += [ROOT/'results/key_selected_return_20261031/boot754.py',ROOT/'results/solver_portfolio_eye_20261031/watch765.cpp']
paths += [ROOT/'results'/p for p in ['repeat_map_20261029/EYE_REPEAT_MAP.json','coded_input_deck_20261030/PASSAGE_POSITIONS.json','eye_return_ties_20261030/SITES.json','coded_reader_cover_20261030/EYE_GAPS.json']]
write(D/'INPUT_PINS.json',{'utc':utc(),'scope':'Hash only before independent rebuild; 780 scientific code not opened','files':{str(p.relative_to(ROOT)):filehash(p) for p in paths}})
checkpoint('pins',count=len(paths))
