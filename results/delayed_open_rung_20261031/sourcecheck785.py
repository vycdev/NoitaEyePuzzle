print('785_SOURCE_CHECK_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from generate785 import *
clock('source_exact_before');rows=[]
for r in read('SOURCE_CENSUS_ROWS.json'):
 pk,ans=plant(pcell(r['cell']),r['tag']);pr=probability(pk['params'],ans['plaintext']);assert pr>0;rows.append(dict(tag=r['tag'],cell=r['cell'],source_positive=True))
for r in read('COHORT.json'):
 pk=packet(r['tag']);ans=read(f"generated/evaluator/{r['tag']}.json");assert probability(pk['params'],ans['plaintext'])>0;rows.append(dict(tag=r['tag'],cell=r['cell'],source_positive=True))
save('SOURCE_EXACT_CHECK.json',dict(rows=rows,unchanged753_probability=True,checkpoint=clock('source_exact_checkpoint')))
