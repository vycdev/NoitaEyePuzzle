"""Fresh source reservation; predecessor source utilities are read-only."""
from af1282_common import *
import urllib.request, urllib.parse
NS=dict(globals());defs(ROOT/'scripts/rw1264_sources.py',{'norm','audit','fetch','available'},NS)
norm,audit,fetch,available=[NS[k] for k in ('norm','audit','fetch','available')]
def run():
    clock('sources_before');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True,timeout=90)
    source=(ROOT/'scripts/cf1280_sources.py').read_text();tree=ast.parse(source);fn=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='run')
    # Reuse only reservation logic, binding every write to this task's namespace.
    s=ast.unparse(fn).replace("range(74781, 75000)","range(74820, 75000)")
    s=s.replace("assert len(ps) >= 10, 'SHORT_OR_INDEX'", "assert len(ps) >= 10, 'SHORT_OR_INDEX'\n            assert len(re.sub('[^a-z]+', ' ', unicodedata.normalize('NFKD', ' '.join(ps)).lower())) > 5000, 'NORMALIZED_BODY_TOO_SHORT'")
    exec(compile(s,'af1282_source_reservation','exec'),globals());globals()['run']()
if __name__=='__main__':run()
