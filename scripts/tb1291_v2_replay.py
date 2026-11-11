"""Unchanged independent push replay against corrected TCBEAM owned paths."""
from pathlib import Path
_path=Path(__file__).with_name('tb1291_replay.py')
_source=_path.read_text().replace('from tb1291_run import *','from tb1291_v2_run import *')
exec(compile(_source,str(_path)+':v2_paths','exec'),globals())
