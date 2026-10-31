print('REPAIR_REDRAW_PIPELINE761',flush=True)
import faulthandler;faulthandler.enable()
import pathlib,sys,runpy
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
P=pathlib.Path(__file__).resolve().parent
for n in('validate761.py','prepare_redraw761.py','stage2_redraw761.py','stage3_761.py','validate761.py','reproduce761.py','late_descriptive761.py','natural_arithmetic761.py','report761.py','package761.py'):
 runpy.run_path(str(P/n),run_name='__main__')
