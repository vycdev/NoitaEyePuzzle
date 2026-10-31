import sys,pathlib,runpy
P=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(P))
for name in ('delivery757.py','report757.py'):
 runpy.run_path(str(P/name),run_name='__main__')
