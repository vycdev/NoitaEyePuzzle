import sys,runpy
from scan683 import D,G,clock
clock('independent_consumer_before')
sys.argv=[str(D/'rebuild683.py'),str(G/'census_rows.jsonl'),str(G/'rebuild')]
runpy.run_path(str(D/'rebuild683.py'),run_name='__main__')
clock('independent_consumer_checkpoint')
