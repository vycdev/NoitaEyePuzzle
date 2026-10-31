print('773_CLOSE_AUDIT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
import ast
r=read('REPAIRS.json');r.extend([dict(kind='bookkeeping',values_unchanged=True,description='Summary writer repeated the keyword rows for both data and row count, causing SyntaxError before entry. Rename only the count key to row_count. All underlying measured input files retain their SHA256 values.',input_hashes={x:sha(ROOT/x) for x in ['LANDSCAPE_ROWS.json','INSTRUMENT_GATE.json','FULL_SIZE_ROWS.json']}),dict(kind='logic',number=2,affected='DESCRIPTIVE reach probability rendering only',description='A positive favorable-ball volume below2^-1074 rounded to0 when rendered as float. Preserve original receipt and render exact-integer log2 volume instead. Necessary radii300/326/516 and all stochastic measurements unchanged; no redraw applies to deterministic arithmetic.')]);save('REPAIRS.json',r)
(ROOT/'generated/REACH_ARITHMETIC_initial.json').write_bytes((ROOT/'REACH_ARITHMETIC.json').read_bytes())
for p in ROOT.glob('*.py'):ast.parse(p.read_text(),filename=str(p))
save('SYNTAX_AUDIT.json',dict(files=len(list(ROOT.glob('*.py'))),all_parse=True))
clock('delivery_audit_checkpoint')
