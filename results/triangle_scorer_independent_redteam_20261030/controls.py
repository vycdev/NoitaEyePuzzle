import itertools,json,hashlib,pathlib,shutil,tempfile
from scorer import edges,indexed,oracle,summary
P=pathlib.Path(__file__).parent

def edge(i,j,s,t,d,m):return {'i':i,'j':j,'start':s,'end':t,'offset':d,'arrows':sorted(m.items())}
def test(S,H,physical=False):
 e=edges(S,H,physical); a=indexed(S,e); b=oracle(S,e); assert a==b; return summary(a)
def rejects(S,H,physical=True):
 try: edges(S,H,physical)
 except ValueError:return
 raise AssertionError('invalid input accepted')
def carrier(n):
 S=[list(range(n))+[0]*(L-n) for L in (98,102,117,101,136,123,118,119,113)]; H=[edge(i,j,0,98,0,{x:x for x in range(n)}) for i,j in ((0,1),(1,2),(0,2))];return S,H

def main():
 S=[[0,1,2,0,1] for _ in range(3)]; choices=[None]+[(d,p) for d in (-1,0,1) for p in itertools.permutations(range(3))]; total=0; triangles=0
 for config in itertools.product(choices,repeat=3):
  H=[edge(i,j,1,4,d,dict(enumerate(p))) for (i,j),v in zip(((0,1),(1,2),(0,2)),config) if v is not None for d,p in [v]]
  r=test(S,H); total+=1; triangles+=r['triangles_directed']
 assert total==6859
 # Physical partial bijections, repeats, reversed orientations, disjoint and singleton intersections.
 Q=[[0,1,0,2,1] for _ in range(3)]
 for H in ([edge(1,0,0,3,0,{0:0,1:1}),edge(1,2,2,5,0,{0:0,1:1,2:2}),edge(0,2,2,3,0,{0:0})], [edge(0,1,0,2,0,{0:0,1:1}),edge(1,2,3,5,0,{1:1,2:2}),edge(0,2,0,2,0,{0:0,1:1})]): test(Q,H,True)
 rejects(Q,[edge(0,1,0,3,0,{0:0})]); rejects(Q,[edge(0,1,0,3,0,{0:0,1:0})]); e=edge(0,1,0,3,0,{0:0,1:1});rejects(Q,[e,e]);rejects(Q,[edge(0,1,0,3,0,{0:1,1:0})])
 # Incompatible extensions outside support cannot create failures.
 H=[edge(0,1,0,2,0,{0:0,1:1,2:2,3:3}),edge(1,2,0,2,0,{0:0,1:1,2:3,3:2}),edge(0,2,0,2,0,{0:0,1:1,2:2,3:3})];assert test(Q,H,True)['failures']==0
 instruments=[]
 for n in (24,25,26):
  S,H=carrier(n); r=test(S,H,True); assert r['support']==n and r['hit']==(n>=25) and r['max_overlap']==98; instruments.append({'id':387000000+n,'S':S,'H':H,'expected':r})
 S,H=carrier(26); H += [edge(i,j,0,98,0,{x:(1-x if x in (0,1) else x) for x in range(26)} if (i,j)==(3,5) else {x:x for x in range(26)}) for i,j in ((3,4),(4,5),(3,5))]; r=test(S,H);assert r['support']==26 and r['failures']>0 and not r['hit']; instruments.append({'id':387000099,'S':S,'H':H,'expected':r})
 out=P/'generated'/'controls';out.mkdir(parents=True,exist_ok=True); f=out/'instruments.json';f.write_text(json.dumps(instruments,sort_keys=True)); loaded=json.loads(f.read_text());assert len({v['id'] for v in loaded})==4
 for v in loaded: assert test(v['S'],v['H'],v['id']!=387000099)==v['expected']
 (out/'receipt.json').write_text(json.dumps({'graphs':total,'directed_triangles':triangles,'instruments':[{k:v[k] for k in ('id','expected')} for v in instruments]},sort_keys=True,indent=2)+'\n')
 print('controls',total,triangles)
if __name__=='__main__': main()
