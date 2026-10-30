import json
from census603 import P,G,clock,summarize,save
clock('before_compact_rebuild')
rows=json.loads((P/'ROWS.json').read_text());rebuilt=summarize(rows);assert rebuilt==json.loads((P/'TABLES.json').read_text());save(P/'REBUILD.json',{'status':'PASS','rows':len(rows),'comparison':'canonical parsed JSON equality, all cohort tables, gain IDs, paired effects, rankings and exact ties','input':'ROWS.json'})
clock('compact_rebuild_checkpoint')
