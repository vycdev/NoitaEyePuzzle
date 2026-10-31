print('PRECOHORT_PIPELINE761',flush=True)
import faulthandler;faulthandler.enable()
import runpy,pathlib
P=pathlib.Path(__file__).resolve().parent
for n in('controls_extended761.py','stage1_761.py'):
 runpy.run_path(str(P/n),run_name='__main__')
