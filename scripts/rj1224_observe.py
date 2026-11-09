"""Path-spelling-only adapter for the pushed extraction freeze.

The inherited Eye metadata spells its path absolute; owned pin() uses a
repository-relative path. Preserve its inherited spelling for that one
metadata comparison. Bytes/hash and every scientific extraction rule stay
unchanged. The first attempt stopped before JSON parsing.
"""
import rj1224_stage1 as stage
from rj1224_common import *
if __name__=='__main__':
    original=stage.pin
    eye=read(R/'FREEZE1224.json')['Eye_metadata']
    def compatible_pin(p):
        r=original(p)
        if Path(p).resolve()==Path(eye['path']).resolve():r['path']=eye['path']
        return r
    stage.pin=compatible_pin
    stage.observe()
