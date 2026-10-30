import copy,json,pathlib
from workflow import digest
from route import verify
p=pathlib.Path(__file__).parent;data=json.loads((p/'generated/rehearsal/table.json').read_text());wrapped={'data':data,'sha256':digest(data)}
def validate(x):assert x['sha256']==digest(x['data']);return verify(x['data'])
assert validate(wrapped)
x=copy.deepcopy(wrapped);x['data']['rows'][0]['counts']['CE']+=24;x['sha256']=digest(x['data'])
try:validate(x)
except AssertionError:print('PASS: altered and rehashed count rejected by recount')
else:raise AssertionError('tamper accepted')
