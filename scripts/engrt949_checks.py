from engrt949_native import *
from engrt949_model import physical

def build():
 commands=[]
 for name,src in [('enum','engrt949_enum.cpp'),('engine30','a30_speed942_engine.cpp'),('engine27','a27_speed946_engine.cpp')]:
  args=['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/f'{name}.dylib')];subprocess.run(args,check=True);commands.append(args)
 write(R/'BUILD.json',dict(commands=commands,binaries={n:sha(G/f'{n}.dylib')for n in ['enum','engine30','engine27']}))
def checks():
 rows=[];ind=Independent()
 for A in [27,30]:
  for ri,rule in enumerate(RULES):
   seed=949000000+A*100+ri;r=random.Random(seed);pt=[[r.randrange(A)for _ in range(n)]for n in L];plant=(0,1,0,1,1,0,2,1)
   ct=physical(A,rule,pt,plant)[0];assert ind.encrypt(A,rule,pt,plant)==ct
   keys=sorted(w+(m,o)for w in itertools.product(range(2),repeat=6)for m in [1,2]for o in range(3));expected=[];depths={}
   for k in keys:
    pp,dd=physical(A,rule,ct,k,True);actual,ad=ind.decode(A,rule,ct,k);assert actual==pp and ad==dd,(A,rule,k,'OWN_BUG')
    depths[k]=dd
    if pp is not None:expected.append([list(k),sum(pp,[])])
   result=ind.search(A,rule,ct,keys);assert signature(result['hits'])==signature(expected)
   seen={tuple(k):d for level,k,d in result['profiles']if level==8};assert seen==depths
   for level,k,dd in result['profiles']:
    if level==8:continue
    extensions=[d for key,d in depths.items()if key[:level]==tuple(k)]
    assert dd==[max(d[b]for d in extensions)for b in range(9)]
   path=G/f'enumchecks/A{A}_{rule}.json';write(path,result)
   rows.append(dict(A=A,rule=rule,seed=seed,keys=len(keys),accepted=len(expected),all_key_text_depth_profiles_equal=True,prefix_records=len(result['profiles']),output=str(path.relative_to(R)),output_sha256=sha(path)))
   print(A,rule,'independent checks PASS',flush=True)
 write(R/'ENUM_CHECKS.json',dict(label='PASS',rows=rows,keys=sum(r['keys']for r in rows),own_bugs=[]))
if __name__=='__main__':stage('stage1_'+sys.argv[1],{'build':build,'check':checks}[sys.argv[1]])
