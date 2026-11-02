"""Task import locator for the unmodified 754 isolated bootstrap."""
import sys,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D));sys.argv=sys.argv[1:]
import inputs870
inputs870.install()
runpy.run_path(str(D/sys.argv[0]),run_name='__main__')
