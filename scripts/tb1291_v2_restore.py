"""Restore corrected TCBEAM inputs/tables, without replaying any search."""
from pathlib import Path
_path=Path(__file__).with_name('tb1291_restore.py')
_source=_path.read_text().replace('import tb1291_run as task','import tb1291_v2_run as task')
exec(compile(_source,str(_path)+':v2_paths','exec'),globals())
