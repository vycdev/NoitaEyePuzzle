"""Finite universe wiring check for the frozen synthetic-puzzle row repair."""
from rb1388_pipeline import *
beg=awake();assert universe(29,27)==fullrows()
base=bankread(NG/'banks/TOY7.bank');assert [set(b) for b in universe(7,3)]==[set(b) for b in base]
write(Path(sys.argv[1]),dict(status='PASS',seconds=awake()-beg,full29_lists_equal_frozen1376=True,full7_sets_equal_frozen1381_bank=True,row_counts29=list(map(len,fullrows())),toy_row_counts=list(map(len,base)),scope='Same row values and encounter order as frozen1376; toy repair restores the full independently enumerated legal row universe.'))
