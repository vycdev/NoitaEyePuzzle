import copy, json, pathlib, tempfile, shutil
from route import create,verify,render
from workflow import digest
p=pathlib.Path(__file__).parent/'generated/rehearsal';shutil.rmtree(p,ignore_errors=True)
spec=[[4,2,0,372000000],[4,2,1,372000001],[5,3,0,372000002]];z=create(spec,p);assert verify(z)
rebuild=p.parent/'rehearsal_rebuilt';shutil.rmtree(rebuild,ignore_errors=True);create(spec,rebuild);assert (p/'table.json').read_bytes()==(rebuild/'table.json').read_bytes();assert (p/'report.txt').read_bytes()==(rebuild/'report.txt').read_bytes()
def fail(change):
 x=copy.deepcopy(z);change(x)
 try:verify(x)
 except (AssertionError,IndexError,KeyError):return
 raise AssertionError('fault accepted')
fail(lambda x:x['rows'].pop())
fail(lambda x:x['rows'].__setitem__(1,copy.deepcopy(x['rows'][0])))
def edge(x):x['rows'][0]['input']['edges'][0][4]=4;x['rows'][0]['input_hash']=digest(x['rows'][0]['input'])
fail(edge)
def cnt(x):x['rows'][0]['counts']['CE']+=120;x['rows'][0]['input_hash']=digest(x['rows'][0]['input'])
fail(cnt)
fail(lambda x:x['keys'][0].__setitem__('d',[0,0,2,3]))
fail(lambda x:x['keys'][0].__setitem__('t',[[0,1,2,3],[0,1,2,3]]))
fail(lambda x:x['rows'][0]['counts'].__setitem__('frame_factor',1))
print('PASS: reconstruction and seven fault injections')
