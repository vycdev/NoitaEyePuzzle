"""Direct-exec validation so the own-child supervisor measures the real check."""
from em1173_common import *
if sys.argv[1]=='map':os.execv(PY,[PY,'scripts/build_research_map.py'])
elif sys.argv[1]=='node':os.execvp('node',['node','tests/test_research_map.cjs'])
else:raise ValueError(sys.argv[1])
