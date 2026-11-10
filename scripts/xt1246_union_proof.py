"""Finite, independently checkable source-equality/involution certificate."""
from xt1246_laws import *
def main():
 clock('union_certificate_replay');d=DSU()
 for name in ('S3','D'):
  q=laws()[name]
  for w in q['windows']:
   b,s=w['left'];c,t=w['right']
   for off in range(w['length']):d.join((b,s+off),(c,t+off),dict(law=name,window=w,offset=off))
  for kind in ('opening','mask'):
   for a,b in q[kind]:d.join(a,b,dict(law=name,kind=kind))
 def path(a,b):
  todo=collections.deque([a]);prev={a:None}
  while todo:
   x=todo.popleft()
   if x==b:break
   for y,reason in d.adj[x]:
    if y not in prev:prev[y]=(x,reason);todo.append(y)
  assert b in prev;out=[];x=b
  while x!=a:
   y,reason=prev[x];out.append(dict(left=list(y),right=list(x),reason=reason));x=y
  return out[::-1]
 paths=[path((7,64),(7,65)),path((7,65),(7,66))];m=model();assert all(all(a[a[x]]==x for x in range(83))for a in m['actions'])
 root=load(R/'CONTRAST1246.json')['rows'][2]['cases'][0]['reduced_root'];assert root['cells']==[[7,64],[7,66]]and root['glyphs']==[73,21]
 checks=[]
 for i in range(28):
  a=load(G/'evaluator'/f'known_U_{i}.json');assert a['plain'][7][64]==a['plain'][7][65]==a['plain'][7][66];assert a['ct'][7][64]==a['ct'][7][66];checks.append(dict(case=i,source_triple_equal=True,cipher_first_third_equal=True))
 dump('U_CONFLICT1246',dict(utc=utc(),scope='U cannot hold on the public Eye under this1233fixed involutive model. U is consistent as a generic synthetic source law. D andS3alone not excluded. This is independent of naming, language, bridge prior and solver budget.',zero_based_cells=[[7,64],[7,65],[7,66]],equality_paths=paths,proof='For source letter a repeated three times, emissions are H(site[a]), H(Aa(site[a])), H(Aa(Aa(site[a]))). Aa^2=id, so ciphertext64=ciphertext66 for every83cardnaming. Eye glyphs73!=21 contradict that necessary equality.',observed_glyphs_64_66=[73,21],all27_actions_involutive=True,positive_replays=checks,reduced_root_qualification='Primary1242root misses this consequence. Strengthened exact roots reject Eye+8parents+8shuffles underU; inherited protected cells explain shared deaths, not contrast.'))
 checkpoint('EXTRATIES1246 exact U source-triple involution conflict certificate')
if __name__=='__main__':main()
