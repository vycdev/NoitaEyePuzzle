"""Counters-only timing addition after curve, before new rung pilots."""
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from study874 import *
import difflib
def run():
    clock('rung_timing_before');assert (D/'CURVE.json').exists() and not read(D/'CURVE.json')['incomplete']
    path=D/'solver874.cpp';before=path.read_text();assert 'firstwitness' not in before
    after=before.replace('vector<vector<int>> allT;', 'double firstwitness=-1,secondwitness=-1;\n vector<vector<int>> allT;')
    after=after.replace('if(enumerate){solutions++;', 'if(enumerate){if(firstwitness<0)firstwitness=elapsed();solutions++;')
    after=after.replace('if(enumerate||distinct){solutions++;', 'if(enumerate||distinct){if(firstwitness<0)firstwitness=elapsed();else if(secondwitness<0)secondwitness=elapsed();solutions++;')
    after=after.replace('<<",\\\"path_passes\\\":"<<pathpasses', '<<",\\\"first_witness_seconds\\\":"<<firstwitness<<",\\\"second_plaintext_seconds\\\":"<<secondwitness<<",\\\"path_passes\\\":"<<pathpasses')
    assert 'first_witness_seconds' in after and after!=before
    write(G/'curve_solver_source_pin.json',filepin(path));(G/'curve_solver874.cpp').write_text(before)
    (D/'RUNG_TIMING_PATCH.diff').write_text(''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='curve/solver874.cpp',tofile='rung/solver874.cpp')))
    path.write_text(after)
    subprocess.run(['clang++','-std=c++17','-O2',str(path),'-o',str(G/'solver874')],check=True,env=os.environ.copy())
    p=read(G/'inputs'/'info0.json');item=solve(p,'PEL',0,5,tag='rung_timing_control',extra=dict(second=True));z=item['z'];assert z['status']=='SAT' and 0<=z['first_witness_seconds']<=z['seconds'] and z['second_plaintext_seconds']==-1
    rows=seal_grade([item],'rung_timing_control');assert rows[0]['pass'];write(D/'RUNG_TIMING.json',dict(passed=True,before_pin=read(G/'curve_solver_source_pin.json'),after_pin=filepin(path),only_changes='record first and second distinct-plaintext witness elapsed times; no search branch or selection changes',row=rows[0]));checkpoint('rung_timing_complete',passed=True)
if __name__=='__main__':run()
