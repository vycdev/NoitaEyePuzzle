from cg1027_common import *
# Copy only the independently validated pure source-construction implementation.
s=(L1/'scripts/rt1023_sources.py').read_text().replace('from rt1023_common import *','from cg1027_common import *\nGEN=G')
(ROOT/'scripts/cg1027_sources.py').write_text(s)
s=(L1/'scripts/rt1023_nulls.py').read_text().replace('from rt1023_common import *','from cg1027_common import *\nGEN=G').replace('from rt1023_sources import','from cg1027_sources import').replace('a27_eye947_null759.cpp','cg1027_null_kernel.cpp').replace('a27_eye947_detect759.cpp','cg1027_null_detect.cpp')
(ROOT/'scripts/cg1027_nulls.py').write_text(s)
for src,dst in [('a27_eye947_null759.cpp','cg1027_null_kernel.cpp'),('a27_eye947_detect759.cpp','cg1027_null_detect.cpp')]:
 (ROOT/'scripts'/dst).write_bytes((ROOT/'scripts'/src).read_bytes())
