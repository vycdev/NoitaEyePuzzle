"""Only the owner's requested repository checks, with local temp/cache paths."""
from common866 import *
import runpy
name=sys.argv[1];assert name in ['build_research_map.py','check_artifact_budget.py']
sys.path.insert(0,str(ROOT/'scripts'));sys.argv=[str(ROOT/'scripts'/name)];runpy.run_path(sys.argv[0],run_name='__main__')
