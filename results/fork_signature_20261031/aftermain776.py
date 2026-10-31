print('776_AFTER_MAIN_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
assert load(P/'STAGE3_CHECKPOINT.json')['status']=='DONE'
repair('post_no_value','Compile-only check caught a reserved keyword used as a descriptive metadata key in the unexecuted power-supplement script; renamed source before execution. Existing census inputs and values are unchanged.',log='generated/syntaxe_launch0.log')
for script in ['pincheck776.py','continuereport776.py','powercheck776.py','buildnear776.py','nullres776.py','proposed776.py','adaptercheck776.py','fullsaved776.py','samekeytable776.py','validate776.py','finish776.py']:
 runpy.run_path(str(P/script),run_name='__main__')
