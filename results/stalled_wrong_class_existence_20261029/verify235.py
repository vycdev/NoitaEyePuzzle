#!/usr/bin/env python3
import json,sys
from model235 import *
from finalize235 import validate
i=int(sys.argv[1]);g=HERE/'generated';case=json.loads((SRC/f'generated/case_{i}.json').read_text());raw=json.loads((g/f'{i}.raw.json').read_text());out=validate(case,raw,g/f'{i}.cnf',g/f'{i}.proof');(g/f'{i}.validation.json').write_text(json.dumps(out,indent=2)+'\n')
