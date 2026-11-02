from common879 import *
checkpoint('final_pre_main_freeze_before')
assert read(D/'CONTROLS_FINAL_PATH.json')['passed']and read(D/'CONTROLS_GRID.json')['passed']and read(D/'LAW.json')['passed']
old=read(D/'PRE_MAIN.json');write(D/'EARLY_PRE_MAIN.json',old)
files=['common879.py','keys879.cjs','native879.cpp','laws879.py','decoder879.py','source879.py','observe879.py','pipeline879.py','study879.py','controls879.py','controls_grid879.py','control_replay879.py','power879.py','tables879.py','validate879.py']
write(D/'PRE_MAIN.json',dict(protocol_sha256=sha(D/'PROTOCOL.json'),code={name:sha(D/name)for name in files},labels_fixed_before_main=True,allocation=read(D/'ALLOCATION.json'),note='Final scope-aware forecast;unpowered Part A stops;no label or numerical study value changed;all controls replayed through this code.'))
checkpoint('final_pre_main_freeze_complete')
