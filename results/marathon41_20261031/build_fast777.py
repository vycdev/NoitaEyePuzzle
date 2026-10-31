print('777_BUILD_FAST_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import pathlib,subprocess,os
D=pathlib.Path(__file__).resolve().parent
env=dict(os.environ,TMPDIR=str(D/'generated/tmp'))
subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(D/'physical_fast777.cpp'),'-o',str(D/'generated/physical_fast777.dylib')],env=env,check=True)
