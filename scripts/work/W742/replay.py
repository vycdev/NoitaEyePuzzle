"""Re-run key decisions under Clang's undefined-behavior traps and compare
every result field except runtime. No overwrite of the original receipts.
Run after 'sh scripts/work/W742/build.sh --checked'.
"""
import importlib
import json
import sys
import time
import common
from collections import Counter

assert '--checked' in sys.argv
assert common.TMP.name=='checked'
seen=[]


def compare(name,got):
    ref=json.loads((common.OUT/name).read_text())
    actual=json.loads(json.dumps(got))
    for k in ('cpu','elapsed','local_cpu','tiny_cpu','plants_cpu'):
        ref.pop(k,None)
        actual.pop(k,None)
    assert ref==actual,name
    seen.append(name)


def main():
    before=time.process_time()
    import controls, random
    common.save=compare
    rng=random.Random(742)
    compare('controls.json',dict(tiny=controls.tiny(rng),plants=controls.plants(rng)))
    for module in ('run','audit','free','complete','extend','edits','period','patterns','rotate'):
        at=time.process_time()
        script=importlib.import_module(module)
        script.save=compare
        script.main()
        print(module,'OK',round(time.process_time()-at,3),flush=True)
    assert len(seen)==10
    print('Compared',seen,'CPU',time.process_time()-before)


if __name__=='__main__':main()
