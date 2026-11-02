"""Frozen R2 job paths; all historical execution occurs in an owned mirror."""
from b2_repair941_common import *
import ctypes as C, random, re, signal, argparse, multiprocessing, concurrent.futures
e=provision()
np=e.np;ENC=e.ENC;S=e.S;D917=e.D917
features_v3=e.features_v3;accepts_v3=e.accepts_v3;RULE=e.RULE
models=e.models;alphabet=e.alphabet;sequence=e.sequence;natural=e.natural;split=e.split
countwords=e.countwords;load=e.load
GATE_NAME='GATE_B2_A27_R2.md'
def selected():return read(R/'FORECAST.json')['chosen_repair']
def build_selected():
 mode=selected();target=G/f'{mode}.dylib'
 expected=read(R/'BUILD.json')['files'][str(target.relative_to(ROOT))]
 runtime=G/'RUNTIME_BUILD941.json'
 if target.exists():
  assert sha(target)==expected or (runtime.exists() and read(runtime)['binary_sha256']==sha(target) and read(runtime)['source_sha256']==sha(R/f'search941_{mode}.cpp')),'UNAUTHENTICATED_BINARY'
 else:
  subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(R/f'search941_{mode}.cpp'),'-o',str(target)],check=True)
  # Rebuild only the already frozen source, then prove a full supplied-key
  # control before generation/worker startup. All compiler outputs stay owned.
  n=Native();n.init(27);n.lib.wordmodel904(None,None,None,None,0,0.,0.,1e300)
  k=dict(A=27,w=[1,2,3,4,5,6],mul=2,off=3);pt=[[(j+b)%27 for j in range(length)] for b,length in enumerate(L)];ct=ENC.encode(pt,**k)
  check=n.evaluate(ct,k,bound=-1e300);assert check['legal'] and check['plaintext']==pt
  write(runtime,dict(source_sha256=sha(R/f'search941_{mode}.cpp'),binary_sha256=sha(target),full_key_characters=1027,utc=now()))
 return target
def Native():
 from b2_repair941_native import Repair
 return Repair(e,selected()).n
def verify():
 freeze=read(R/'PACKAGE_FREEZE.json')
 for name,h in freeze['files'].items():assert sha(ROOT/name)==h,('PACKAGE_CHANGED',name)
 assert sha(R/GATE_NAME)==freeze['gate_sha256']
 return freeze
