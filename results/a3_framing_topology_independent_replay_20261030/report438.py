import json,sys,hashlib
from pathlib import Path
p=Path(sys.argv[1]); d=json.loads((p/'scientific.json').read_text()); assert d['counts']=={'2':0,'3':7776} and d['physical_per_N']==7776 and d['random_per_cell']==32
text=(f"A2: {d['counts']['2']} of 8192; A3: {d['counts']['3']} of 1594323. "
      f"Physical assignments per N: {d['physical_per_N']}; random plants per cell: {d['random_per_cell']}. "
      f"Original body lengths: {d['original_lengths']}; unique edges: {d['original_edges']}. "
      f"Binary body lengths: {d['binary_lengths']}; unique edges: {d['binary_edges']}.\n")
(p/'numerical_prose.txt').write_text(text)
