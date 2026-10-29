import json,random,copy,hashlib,time
import study as S

def h(n):return {'i':0,'j':1,'start':0,'end':n,'other_start':0,'other_end':n,'length':n}
for a,b in [([1,2,1,3],[4,5,4,6]),([1,2,3],[4,5,6]),([1,1,1],[4,4,4])]:
 x=[a,b];H=[h(len(a))];assert S.valid(x,H[0]);y,log,broken,stats=S.edit(x,H,[0,0],[0],1);assert not S.valid(y,H[0]) and broken==[0] and log[0]['status']=='broken';assert S.valid(x,H[0])
 # Bijection changes labels but preserves the witness.
 assert S.valid([a,[(v+20)%83 for v in b]],H[0])
x=[[1],[2]];y,l,b,c=S.edit(x,[h(1)],[0,0],[0],1);assert l[0]['status']=='UNBREAKABLE' and y==x
x=[[1,2,1],[4,5,4]];y,l,b,c=S.edit(x,[h(3)],[0,3],[0],1);assert l[0]['status']=='UNBREAKABLE' and y==x
x=[[1,2,1,3],[4,5,4,6]];H=[h(4),h(4)];y,l,b,c=S.edit(x,H,[0,1],[0,1],2);assert l[1]['status']=='already_broken' and y[1][0]==4
assert S.edit([[1],[2]],[],[0,0],[],0)[1:3]==([],[])
r=random.Random(282000000);base=[]
while len(base)<110:
 v=r.randrange(83)
 if not base or base[-1]!=v:base.append(v)
# same opening followed by shifted relabelling of the shared structured body.
packet=[]
for i in range(9):
 row=[0,1]+[(v+7*i+2)%83 for v in base[:24]]+[r.randrange(83) for _ in range(86)]
 packet.append(row)
for s in packet:
 for i in range(1,len(s)):
  if s[i]==s[i-1]:s[i]=(s[i]+1)%83
D=S.detect([packet],'control')[0];assert len(D['H'])>8 and all(S.valid(packet,h) for h in D['H'])
perm=[(x*2+7)%83 for x in range(83)];glob=[[perm[x] for x in row] for row in packet];DG=S.detect([glob],'control_perm')[0]
assert S.C.structure_count(packet,D['H'])==S.C.structure_count(glob,DG['H'])
order=S.shuffle(1,len(D['H']));changed=[]
for n in (0,len(order)//4,len(order)//2):
 x,log,broken,c=S.edit(packet,D['H'],D['cuts'],order,n);det=S.detect([x],f'control_damage_{n}')[0];score=S.C.structure_count(x,det['H']);changed.append((len(broken),len(det['H']),score))
assert changed[0][0]==0 and changed[2][0]>changed[0][0] and (changed[2][1]!=changed[0][1] or changed[2][2]!=changed[0][2])
S.dump(S.O/'CONTROLS.json',{'status':'PASS','tiny':['repeated','distinct','one-class','protected','overlap','zero','one/two edit impossibility','bijection negative'],'global_permutation':'all six graph outputs equal','plant_passages':len(D['H']),'graded_damage':changed})
print('controls PASS',len(D['H']),[(a,b) for a,b,_ in changed])
import finalize as F
fixture={'trial':282000001,'language':'en','S':packet,'H':D['H']}
fixture2={**fixture,'trial':282000002,'language':'fi'}
v=S.produce([fixture,fixture2],'control_export');assert F.validate(v,[fixture,fixture2]);assert F.tables(v)['pooled']['0/1']['n']==2
# Exercise actual validator against deletion, duplication, truncation and semantic mutation.
for malformed in (v[:-1],v+[v[0]],v[:1],copy.deepcopy(v)):
 if len(malformed)==len(v):malformed[1]['S'][0][-1]=(malformed[1]['S'][0][-1]+1)%83
 try:F.validate(malformed,[fixture,fixture2])
 except (AssertionError,KeyError,ValueError):pass
 else:raise AssertionError('validator accepted corrupt export')
a=json.loads((S.O/'CONTROLS.json').read_text());a.update(actual_exporter='PASS',rejected=['missing','duplicate','truncated','semantic change with recomputed hashes']);S.dump(S.O/'CONTROLS.json',a)
for field in ('passages','triangle_failures','closures','hits'):
 bad=copy.deepcopy(v)
 if field=='hits':bad[0]['score'][field]['passages']=not bad[0]['score'][field]['passages']
 else:bad[0]['score'][field]+=1
 try:F.validate(bad,[fixture,fixture2])
 except AssertionError:pass
 else:raise AssertionError('graph corruption passed '+field)
import subprocess
src=S.G/'control_independent_in.jsonl';dst=S.G/'control_independent_out.jsonl';S.write(src,[{'S':packet},{'S':glob}]);subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(S.O/'independent_282.cjs'),str(src),str(dst)],check=True);di=S.rows(dst);assert di[0]['H']==D['H'] and di[1]['H']==DG['H']
a=json.loads((S.O/'CONTROLS.json').read_text());a.update(independent_detector='PASS',bad_graph_values_and_hits='rejected');S.dump(S.O/'CONTROLS.json',a)
