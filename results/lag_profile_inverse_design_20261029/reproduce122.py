"""Re-run original functions without mutating any step122 artifact."""
from common import *
import importlib.util
import types
import numpy as np

def main():
    clock('before_stage0_reproduction')
    old=ROOT/'results/flat_hazard_theory_20261029'
    sys.path.insert(0,str(old))
    import model as M
    saved=json.loads((old/'generated/KEYS.json').read_text())
    reference=json.loads((old/'FORMULA_VALIDATION.json').read_text())
    cells=[]
    for name,cell in [('uniform16','uniform-m16-shared'),('tc16','tc-m16-shared')]:
        key=saved[name]
        for field in ('read','S','U'):key[field]=np.array(key[field])
        key['M']=np.zeros((83,83))
        for u in key['U']:key['M'][M.ID,u]+=1/M.A
        expected=next(c['expected'] for c in reference['cells'] if c['cell']==cell)
        obtained=M.binmean(M.curve(key)).tolist()
        assert obtained==expected,(cell,expected,obtained)
        v=(M.delta(key)==M.ID).astype(float);w=np.bincount(key['read'],minlength=83)/30
        curve=[]
        for _ in range(64):curve.append(float(w@v));v=key['M']@v
        error=float(np.max(np.abs(M.binmean(np.array(curve))-expected)))
        assert error<1e-14
        cells.append(dict(cell=cell,expected=expected,obtained=obtained,
                          exact_float_match=True,independent_vector_max_error=error))
    # ANALYTIC.json holds stationary/geometry predictions, not fixed-key cells.
    # Redirect only its clock/save adapter; execute its original main unchanged.
    capture={};adapter=types.ModuleType('validate')
    adapter.clock=lambda stage:None
    adapter.save=lambda name,value:capture.update({name:json.loads(json.dumps(value))})
    sys.modules['validate']=adapter
    spec=importlib.util.spec_from_file_location('step122_analytic',old/'analytic.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);module.main()
    expected=json.loads((old/'ANALYTIC.json').read_text())
    assert capture['ANALYTIC.json']==expected,'ANALYTIC.json differs'
    files=['model.py','analytic.py','ANALYTIC.json','FORMULA_VALIDATION.json','generated/KEYS.json']
    save('REPRODUCTION.json',dict(status='PASS',analytic_json_exact=True,cells=cells,
         clarification='ANALYTIC has no fixed-key cells; reproduce it fully plus two FORMULA_VALIDATION fixed-key cells.',
         inputs=[pin(old/f) for f in files],historical_writes=False))
    clock('stage0_checkpoint_PASS')

if __name__=='__main__':main()
