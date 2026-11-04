import sys;sys.dont_write_bytecode=True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
s=(ROOT/'scripts/lg1013_common.py').read_text().replace("R=ROOT/'results/language_naming_1013_20261104';G=R/'generated'","R=ROOT/'results/hybrid_naming_1019_20261104';G=R/'generated'\nPR=ROOT/'results/language_naming_1013_20261104';PG=PR/'generated'").replace('2026-11-04T12:18:01+00:00','2026-11-04T15:40:06+00:00').replace('CLOCK1013','CLOCK1019').replace("elapsed<12000,'200 conservative machine minute cap'","elapsed<12600,'210 conservative machine minute cap'")
(ROOT/'scripts/hy1019_common.py').write_text(s)
s=(ROOT/'scripts/lg1013_run.py').read_text().replace('lg1013_common','hy1019_common').replace('lg1013_actions','hy1019_actions').replace('CALLS1013','CALLS1019').replace('lg1013_cp','hy1019_cp')
(ROOT/'scripts/hy1019_run.py').write_text(s)
s=(ROOT/'scripts/lg1013_actions.py').read_text().replace('lg1013_common','hy1019_common')
(ROOT/'scripts/hy1019_actions.py').write_text(s)
s=(ROOT/'scripts/lg1013_batch.py').read_text();s=s[:s.index('\ndef controls():')];s=s.replace('lg1013_run','hy1019_run').replace('def __init__(self,A,N=83):','def __init__(self,A,N=83,binary=None):').replace("str(G/'batch_engine')","str(binary or G/'batch_engine')").replace("str(G/f'A{A}_N{N}.actions')","str(PG/f'A{A}_N{N}.actions')").replace("str(G/f'models/A{A}_order5.bin')","str(PG/f'models/A{A}_order5.bin')").replace('CALLS1013','CALLS1019').replace('BATCH_PROCESSES1013','BATCH_PROCESSES1019');(ROOT/'scripts/hy1019_batch.py').write_text(s)
