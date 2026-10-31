print('772_KEYEXEC_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import os,sys,pathlib
script=pathlib.Path(__file__).resolve().with_name('keys772.cjs')
os.execvp('node',['node',str(script),*sys.argv[1:]])
