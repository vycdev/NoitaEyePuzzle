#!/usr/bin/env python3
"""Exercise the actual serial writer's failed intermediate-file path."""
import sys
from pathlib import Path
from pipeline284 import fixtures,write
out=Path(sys.argv[1]);rows=fixtures()[:2];rows[1]=dict(rows[1]);rows[1].pop('S')
try:write(rows,out,False)
except KeyError:pass
else:raise AssertionError('injected writer failure not raised')
partial=out.with_suffix(out.suffix+'.part');assert partial.exists() and not out.exists() and len(partial.read_text().splitlines())==1
print('PASS real serial writer failure leaves one partial record and no completed export')
