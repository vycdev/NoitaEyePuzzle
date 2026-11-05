from m86_1084_models import *
def opening_ok(ct):return list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)
_nodes=[n for n in ast.parse((ROOT/'scripts/rt1065_controls.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext']or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned1075_source1079','exec'),globals())
def source_join(m,q,seed,corpus):
 pt,provenance=plaintext(seed,corpus);T=table(m);rng=random.Random(seed+5000);ref=encode(m,q,pt)[0];joins=[]
 pt[1][29:32]=pt[0][29:32];pt[1][37:49]=pt[0][37:49]
 for start,end in [(24,29),(32,37)]:
  state=q
  for a in pt[1][:start]:state=T[state][a]
  for attempt in range(10000):
   off=rng.randrange(len(corpus)-5+1);part=[ALPH.index(c)for c in corpus[off:off+5]]
   if start==24 and part[0]in [pt[0][24],pt[2][24]]:continue
   s=state;em=[]
   for a in part:s=T[s][a];em.append(s)
   if em[-1]==ref[end-1]and all(a!=b for a,b in zip(em[:-1],ref[start:end-1])):
    pt[1][start:end]=part;joins.append(dict(body=1,start=start,length=5,offset=off,attempts=attempt+1,output_rejoins_at=end-1));break
  else:raise RuntimeError('Frozen10000joined-prose bridge search exhausted; no source/key redraw')
 ct=encode(m,q,pt);mask=''.join('='if a==b else'!'for a,b in zip(ct[0][:49],ct[1][:49]));assert mask=='='*24+'!'*4+'='*4+'!'*4+'='*13 and opening_ok(ct)
 return pt,dict(base_windows=provenance,bridges=joins,copied_common_continuations=[dict(from_body=0,to_body=1,start=29,length=3),dict(from_body=0,to_body=1,start=37,length=12)],law='Verbatim5character prose bridges selected solely for fixed mask, before solving. Key and source drawn once; no recovery outcome or language selector enters generation.')
