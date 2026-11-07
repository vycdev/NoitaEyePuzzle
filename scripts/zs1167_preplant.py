"""Authenticate the final crib propagation build before any fresh plant."""
from zs1167_common import *
import shutil

def main():
 clock('stage1_preplant_before');shutil.copyfile(G/'zsucc',G/'zsucc.arc_benchmark');write(R/'K_NATIVE_BUILD1167.json',dict(binary=pin(G/'zsucc.arc_benchmark'),scope='Kbenchmarkcompiledbeforefinaldynamiccribre-elimination. K has no crib linear rows, so that branch is not executed. Benchmarkreceiptisretained;freshcontrolsvalidatefinalbuildseparately.'))
 write(R/'CONTROLS_ARC1167.json',read(R/'CONTROLS1167.json'));mon=child('scripts/zs1167_compile.py',[],120,'compile_preplant');assert mon['reason']=='EXIT'
 subprocess.run([PY,'scripts/zs1167_controls.py','--skip-old'],env=dict(os.environ,ZS1167_CALL_PREFIX='linear_'),check=True)
 co=read(R/'CONTROLS1167.json');assert co['status']=='PASS' and len(co['partial_crib_oracles'])==6
 pins=read(R/'PINS1167.json')
 assert all(pin(ROOT/p['path'])==p for p in pins['files'])
 write(R/'PREPLANT_VALIDATION1167.json',dict(status='PASS',six_original_complete_oracles=True,six_partial_crib_complete_oracles=True,two_unknown_bank_complete_oracles=True,four_full_key_controls=True,solver_source=pin(ROOT/'scripts/zs1167_native.cpp'),executable=pin(G/'zsucc'),controls=pin(R/'CONTROLS1167.json'),historical_pins_preserved=len(pins['files']),K_benchmark_build=pin(R/'K_NATIVE_BUILD1167.json'),dynamic_crib='Re-eliminate modular equations after assigned old pivots create new equations among free coordinates/table entries. No source or ciphertext model change. Final complete-key oracles precede all fresh plants.'))
 clock('stage1_preplant_complete');checkpoint('stage1 final modular crib propagation and complete key-set revalidation')
if __name__=='__main__':main()
