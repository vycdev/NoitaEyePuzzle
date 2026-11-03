"""Unchanged certified984/904/759 null builder, rebound to owned storage only."""
from m70_990_common import *
namespace=dict(globals())
source=(ROOT/'scripts/lfnm984_nulls.py').read_text()
expected=read(ROOT/'results/leading_free_naming_menu_984_20261103/FREEZE984.json')['scripts']['scripts/lfnm984_nulls.py']
assert sha(ROOT/'scripts/lfnm984_nulls.py')==expected
source=source.replace('from lfnm984_common import *','from m70_990_common import *\nvalidate_framing=framing\ndef flatten(x):return sum(x,[])\ndef split(x):return [list(x[o:o+n])for o,n in zip(OFF,L)]',1)
exec(compile(source,'<unchanged984 null functions, owned path binding>','exec'),namespace)
null904=namespace['null904']
