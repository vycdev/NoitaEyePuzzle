import sys,pathlib,runpy
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P))
for name in ('late_rebuild757.py','validate_descriptive757.py','accounting757.py','rebuild_adapter757.py','delivery757.py','report757.py'):
 print('CLOSEOUT '+name,flush=True)
 runpy.run_path(str(P/name),run_name='__main__')
