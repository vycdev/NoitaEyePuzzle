from common901 import *
import random,copy,ctypes as C,ast,subprocess
from functools import lru_cache
LIB=C.CDLL(str(G/'native879.dylib'))
LIB.build877.argtypes=[C.c_void_p,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_uint32,C.c_int]+[C.c_void_p]*4
LIB.encode879.argtypes=[C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*6+[C.c_uint64]+[C.c_void_p]*3
INV=C.CDLL(str(G/'inverse901.dylib'));INV.verify901.argtypes=[C.c_void_p,C.c_void_p,C.c_int]+[C.c_void_p]*4+[C.c_int]*3
ns=dict(C=C,copy=copy,random=random,math=math,lru_cache=lru_cache,LIB=LIB,digest=lambda x:hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest())
names={'Bank','order','frame','ints','build','audit','tape','configure','encode'}
tr=ast.parse((P/'vendor/laws879.py').read_text());exec(compile(ast.Module(body=[n for n in tr.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names],type_ignores=[]),'vendor/laws879.py','exec'),ns)
ki=dict(random=random,seed=lambda *tags:seed('901|inherited-I-key|'+canonical(tags)))
tr=ast.parse((P/'vendor/codec878.py').read_text());exec(compile(ast.Module(body=[n for n in tr.body if isinstance(n,ast.FunctionDef)and n.name=='make_key'],type_ignores=[]),'vendor/codec878.py','exec'),ki)
def trial(tag):return int.from_bytes(hashlib.sha256(tag.encode()).digest()[:6],'little')
def bases(tags,A,folder):
 folder.mkdir(parents=True,exist_ok=True);jobs=[dict(trial=trial(t),A=a)for t,a in zip(tags,A)]
 assert len({x['trial']for x in jobs})==len(jobs)
 (folder/'jobs.json').write_text(canonical(jobs))
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'keys879.cjs'),str(folder/'jobs.json'),str(folder/'bases.jsonl')],check=True)
 return [json.loads(l)for l in(folder/'bases.jsonl').open()]
def key(tag,A,machine,base=None):
 if machine=='I_ARC':return dict(ki['make_key'](trial(tag),A),kind='IRREG',guard=False,window=3,spare=0)
 assert base is not None
 k=ns['configure'](ns['tape'](base,1,'K'),3,3);assert ns['audit'](k)
 return k
def encode(pt,k):
 out=[];tot=[0,0];ints=ns['ints'];A=len(k['read']);deck=ints(k['deck']);read=ints(k['read']);act=ints(sum(k['actions'],[]));S=ints(k['S'])
 for p in pt:
  body=ints(p);c=(C.c_int*len(p))();ng=C.c_int();selected=C.c_int()
  rc=LIB.encode879(body,len(p),deck,read,act,S,A,3,3,0,int(k['guard']),k['spare'],0,c,C.byref(ng),C.byref(selected));assert rc==0,('encode',rc)
  assert INV.verify901(body,c,len(p),deck,read,act,S,A,int(k['guard']),k['spare'])==0,'independent inverse'
  out.append(list(c));tot[0]+=ng.value;tot[1]+=selected.value
 return out,tot
