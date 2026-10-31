import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
import late_descriptive757 as Late
ids=set(balanced(757060000,8));n=0
for p in stream(G/'main/packets.jsonl'):
 if p['trial'] in ids:assert Late.distinct(p['S'])==Late.distinct_slow(p['S']);n+=1
save('LATE_COUNTER_ACCELERATION.json',dict(status='PASS',role='LATE_DESCRIPTIVE',balanced_blocks=8,packets=n,slow_fast_exact=True,proof='The public-tree node representative, bin and event key depend only on fixed lengths/opening hierarchy and clock, so they are precomputed once. The same equality predicate and per-bin sets are evaluated for eachpacket. No selected law, primary counter, table value or verdict changes.',archived_slow_tables='generated/slow_late_outputs'))
