"""Pre-freeze adversarial controls, including actual child termination."""
import copy,json,sys
from pathlib import Path
from common import ROOT,save,clock,digest
from runner365 import read,report,worker
from validate365 import check
from physical365 import certificate
from aggregate365 import census

def rejects(f):
 try:f()
 except (AssertionError,ValueError,KeyError,TypeError,IndexError):return
 raise AssertionError('corruption accepted')

clock('barrier_before');p=365000030;n=365000031
packet=read(f'generated/solver/{p}.input.json');out=read(f'generated/solver/{p}.output.json');candidate=ROOT/f'generated/solver/{p}.tsv';text=candidate.read_text()
checks=[]
def mutate(label,fn):
 bad=copy.deepcopy(out);fn(bad);rejects(lambda:check(packet,bad,candidate));checks.append(label)
mutate('missing_class',lambda r:r['classes'].clear())
mutate('duplicate_class',lambda r:r['classes'].append(copy.deepcopy(r['classes'][0])))
mutate('altered_mass',lambda r:r['classes'][0].__setitem__('weight','0'))
mutate('boolean_label',lambda r:r['selected_key']['read'].__setitem__(0,True))
mutate('out_of_range',lambda r:r['selected_key']['read'].__setitem__(0,7))
for label,data in [('truncated',text[:-5]),('duplicate',text+text)]:
 path=ROOT/'generated/tmp/bad_candidate.tsv';path.write_text(data);bad=copy.deepcopy(out);bad['candidate_sha256']=digest(path);rejects(lambda:check(packet,bad,path));checks.append(label)
rows=read('generated/SUPPLIED_REHEARSAL_rows.json');original=copy.deepcopy(rows)
for label,fn in [('residual',lambda x:x[0]['certificate']['residual'].append([0,0])),('false_zero',lambda x:x[1].__setitem__('zero_keys',False)),('missing_row',lambda x:x.pop()),('duplicate_row',lambda x:x.append(copy.deepcopy(x[0]))),('mass',lambda x:x[0].__setitem__('independent_seal','bad'))]:
 altered=copy.deepcopy(original);fn(altered);save('generated/SUPPLIED_REHEARSAL_rows.json',altered)
 rejects(lambda:report('SUPPLIED_REHEARSAL',[p],[n]));checks.append(label)
save('generated/SUPPLIED_REHEARSAL_rows.json',original)
assert report('SUPPLIED_REHEARSAL',[p],[n])['plant_success']==1
# Own real children: each first leaves an apparent late positive selection.
for tag,kind in ((365000040,'timeout'),(365000041,'exit')):
 target=ROOT/f'generated/solver/{tag}.output.json';target.unlink(missing_ok=True)
 child="import pathlib,time,sys;pathlib.Path(sys.argv[1]).write_text('{\\\"accepted\\\":true}');"+('time.sleep(2)' if kind=='timeout' else 'sys.exit(7)')
 worker(tag,tag,whole=.2,command=[sys.executable,'-B','-c',child,str(target)])
 v=json.loads(target.read_text());assert v['failure']==kind and v['accepted'] is False and v['selected_text'] is None
 checks.append('own_child_'+kind)
# JSON round trips exercise fork tuples, MAP tuples, certificates and histogram keys.
roundtrip=json.loads(json.dumps({'forks':[(1,[0],[[0]])],'map':(0,1,2),'certificate':original[0]['certificate'],'histogram':{0:3,'1':4}}))
assert roundtrip['forks']==[[1,[0],[[0]]]] and roundtrip['map']==[0,1,2] and roundtrip['histogram']=={'0':3,'1':4}
checks.append('json_roundtrip')
# A nonempty physical census cannot support a claimed zero count.
plantrow=original[0]
rejects(lambda:census(ROOT/f'generated/posterior/{p}.tsv',packet['params'],packet['ciphertext'],0))
checks.append('false_zero_with_nonempty_stream')
save('BARRIER.json',{'checks':checks,'status':'PASS','checkpoint':clock('barrier_complete')});print(json.dumps(checks))
