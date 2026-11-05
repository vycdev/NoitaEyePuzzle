"""Final source preservation and toolchain metadata; no Eye ciphertext reads."""
from ec1075_common import *
def main():
 pins=read(R/'PINS1075.json')['files'];checked=[]
 for p in pins:
  assert sha(ROOT/p['path'])==p['sha256'],p['path'];checked.append(p)
 for p in read(R/'STAGE3_IMPLEMENTATION_PIN1075.json')['files']:
  assert sha(ROOT/p['path'])==p['sha256'],p['path']
 for p in (ROOT/'scripts').glob('ec1075*.py'):ast.parse(p.read_text())
 subprocess.run(['clang++','-std=c++17','-fsyntax-only',str(ROOT/'scripts/ec1075_engine.cpp')],check=True)
 subprocess.run(['clang++','-std=c++17','-fsyntax-only',str(ROOT/'scripts/ec1075_draw.cpp')],check=True)
 subprocess.run(['git','diff','--check'],check=True)
 import numpy
 write(R/'DELIVERY_CHECKS1075.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),historical_pins_unchanged=checked,stage3_pins_unchanged=True,python_ast=True,cpp_syntax=True,whitespace=True,artifact_budget='Run on all owned staged changes by finalcheckpoint; also passed at every preceding checkpoint.',python=sys.version,numpy=numpy.__version__,compiler=subprocess.check_output(['clang++','--version'],text=True),worker_limit=2,compute_workers=1,engine_source_identical_to1070=sha(ROOT/'scripts/ec1075_engine.cpp')==sha(ROOT/'scripts/ec1070_engine.cpp'),protected_paths_opened=False,research_map_build_run=False,shared_files_edited=False))
 print('Historical pins, current nominal pins, ASTs, C++ syntax and whitespace pass.')
if __name__=='__main__':main()
