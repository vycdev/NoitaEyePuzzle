import json,subprocess
from replay import read,out
x = read()[4]
result = subprocess.check_output(['generated/work_W601/verify'],input=' '.join(map(str,[len(x)]+x)),text=True)
expected = json.loads((out/'census.json').read_text())
supports,tuples = [],[]
for row in result.splitlines():
    a,*v = row.split()
    z = list(map(int,v))
    if a=='t':
        tuples.append([z[:-1],z[-1]])
    if a=='s':
        supports.append(z)
    if a=='r':
        print(z)
        assert z[:6]==[expected[k] for k in ('raw','good','total','late')]+[p[0] for p in expected['best']]
        opt=z[6:]
assert sorted(tuples)==expected['tuples'] and supports==expected['supports']
if (out/'compact.json').exists():
    assert opt==json.loads((out/'compact.json').read_text())['scores']['0'][2:]
