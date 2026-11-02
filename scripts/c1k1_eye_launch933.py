"""Run the pinned930 entry point with only administrative output/clock routing.

The original modules, binary bytes, model, seeds, ranking and call caps are used.
R remains the frozen metadata root for all reads. Writes below it are redirected
to step933; G points at authenticated byte-identical copies. No frozen file edits.
"""
from c1k1_eye_common933 import *
import runpy
def main():
    assert read(R/'PINS.json')['pass_pins']
    if '--input' in sys.argv:
        for m in ['C1','K1']:
            s=read(R/'STANDIN_TEST.json')['summaries'][m]
            assert s['standin_correct']==1027 and s['null_readable']==[0]*4 and s['caps']==0
    import c1k1_keygate930_common as common
    original_write=common.write
    def owned_write(path, obj):
        path=Path(path)
        if path.is_relative_to(F):path=R/path.relative_to(F)
        assert path.is_relative_to(R),path
        original_write(path,obj)
    common.G=G
    common.write=owned_write
    common.checkpoint=checkpoint
    common.charge=charge
    # Importing common sets its legacy environment; restore owned temporary paths.
    os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'))
    start=time.monotonic();checkpoint('stage0_before_standin' if '--stand-in' in sys.argv else 'stage2_before_frozen_eye_run')
    runpy.run_path(str(ROOT/'scripts/c1k1_eye_run930.py'),run_name='__main__')
    # Stand-in main already charges itself; actual-input main does not.
    if '--stand-in' not in sys.argv:charge('stage2_frozen_eye_null_build_search_seal',time.monotonic()-start)
    checkpoint('stage0_standin_returned' if '--stand-in' in sys.argv else 'stage2_frozen_eye_returned')
if __name__=='__main__':main()
