"""Absolute Python -I -S -B entry; pins local imports and cache directories."""
import os,sys,runpy
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D),'/Users/vycdev/eyeloop/venv/lib/python3.12/site-packages']
os.environ.update(TMPDIR=str(D/'generated/tmp'),XDG_CACHE_HOME=str(D/'generated/cache'),PYTHONDONTWRITEBYTECODE='1')
sys.argv=sys.argv[1:];runpy.run_path(str(D/sys.argv[0]),run_name='__main__')
