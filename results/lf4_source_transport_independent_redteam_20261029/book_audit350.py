import json,hashlib
from pathlib import Path
import source350
O=Path(__file__).resolve().parent
refs=json.loads((O/'generated/reference_tables.json').read_text())
pin=json.loads((O.parent/'lf4_fresh_source_generalization_20261029/BOOK_MANIFEST.json').read_text())['books']
rows=[]
for i,(ref,manifest) in enumerate(zip(refs,pin)):
 b=source350.book(i)
 assert b['unigram']==ref['counts']['u']==manifest['unigram_counts']
 assert b['transitions']==ref['counts']['m']
 assert len(b['text'])==ref['normalized_length']==manifest['normalized_length']
 rows.append({'book':b['book'],'length':len(b['text']),'unigram_and_every_transition_count_equal':True,'unigram_total':sum(b['unigram']),'zero_rows':[i for i,row in enumerate(b['transitions']) if not sum(row)]})
(O/'BOOK_AUDIT.json').write_text(json.dumps(rows,indent=2)+'\n')
print(json.dumps(rows))
