import copy,json,hashlib
import study_366 as s
D=s.G/'rehash_corruption';D.mkdir(exist_ok=False)
d=s.G/'pilot';js=json.loads((d/'jobs.json').read_text());p=[json.loads(x) for x in (d/'packets.jsonl').read_text().splitlines()];r=json.loads((d/'rows.json').read_text());n=json.loads((d/'nulls.json').read_text());out=[]
for case in ('physical','null'):
 a=copy.deepcopy(p);b=copy.deepcopy(n)
 if case=='physical':a[0]['S'][0][0]=(a[0]['S'][0][0]+1)%83
 else:b[0]['S'][0][0]=(b[0]['S'][0][0]+1)%83
 path=D/(case+'.json');s.write(path,{'packets':a,'nulls':b,'rows':r});data=path.read_bytes();sha=hashlib.sha256(data).hexdigest();s.write(D/(case+'_seal.json'),{'sha256':sha});loaded=json.loads(data)
 assert hashlib.sha256(path.read_bytes()).hexdigest()==sha
 try:s.validate(loaded['rows'],js,loaded['packets'],loaded['nulls'])
 except (AssertionError,ValueError,KeyError,IndexError):out.append(case)
 else:raise AssertionError('invalid rehashed record accepted')
s.write(s.O/'REHASH_AUDIT.json',{'status':'PASS','ordering':'post-main; prefreeze fixture did not exercise a rehashed invalid record','rejected':out})
