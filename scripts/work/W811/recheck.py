"""Regression check after adapter changes. Does not replace or extend the primary samples."""
import json
from pathlib import Path
import sys
import time
import main
from shared import B, OUT, HERE, TMP


def run(lang):
    t = time.perf_counter()
    checked=[]
    original=B.dump
    def verify(name,result):
        data=json.loads(json.dumps(result,allow_nan=False,default=lambda v:v.tolist()))
        expected=json.loads((OUT/(name+'.json')).read_text())
        data.pop('seconds')
        expected.pop('seconds')
        assert data==expected
        checked.append(name)
    try:
        B.dump=verify
        main.controls(lang)
        main.target()
    finally:
        B.dump=original
    assert checked==['word_'+lang,'span_'+lang,'eyes']
    assert Path(main.__file__).resolve().parent==HERE
    assert B.TMP==TMP and B.OUT==OUT
    B.dump('recheck_'+lang,dict(identical_except_seconds=checked,seconds=time.perf_counter()-t))


if __name__=='__main__':
    run(sys.argv[1])
