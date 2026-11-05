from m85_1079_models import *
_nodes=[n for n in ast.parse((ROOT/'scripts/rt1065_controls.py').read_text()).body if isinstance(n,ast.FunctionDef)and n.name in ['opening','lcp','plaintext']or isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in n.targets)]
exec(compile(ast.Module(body=_nodes,type_ignores=[]),'pinned1075_source1079','exec'),globals())
def canon(seq):
 d={};return tuple(d.setdefault(v,len(d))for v in seq)
def opening_ok(ct):return list(map(len,ct))==L and all(lcp(ct[i],ct[j])==opening(i,j)for i,j in itertools.combinations(range(9),2))
def windows(ct):return {(i,s):canon(r[s:s+34])for i,r in enumerate(ct)for s in range(max(opening(min(i,j),max(i,j))for j in range(9)if j!=i)+1,len(r)-33)}
def shifted_pairs(win):
 grouped=collections.defaultdict(list)
 for k,p in win.items():grouped[p].append(k)
 return [(a,b)for group in grouped.values()for a,b in itertools.combinations(group,2)if a[1]!=b[1]]
def exclusion(m,pt,child):
 T=table(m);out=[]
 for q in range(83):
  f={};iv={};bad=None
  for bi,(row,cy)in enumerate(zip(pt,child)):
   s=q
   for ti,(a,y)in enumerate(zip(row,cy)):
    s=T[s][a]
    if s in f and f[s]!=y:bad=dict(q=q,body=bi,offset=ti,physical=s,glyph=y,conflicting_glyph=f[s],kind='function');break
    if y in iv and iv[y]!=s:bad=dict(q=q,body=bi,offset=ti,physical=s,glyph=y,conflicting_state=iv[y],kind='injectivity');break
    f[s]=y;iv[y]=s
   if bad:break
  if bad is None:return None
  out.append(bad)
 return out

def make_null(m,parent,ss,truth=None):
 rng=random.Random(ss);fixed=[max(opening(min(i,j),max(i,j))for j in range(9)if i!=j)+1 for i in range(9)];wp=windows(parent);pairs=shifted_pairs(wp);old=canon(sum(parent,[]));rejected=[]
 for attempt in range(10000):
  child=[]
  for i,r in enumerate(parent):
   k=fixed[i];blocks=[r[s:s+4]for s in range(k,len(r),4)];rng.shuffle(blocks);child.append(r[:k]+sum(blocks,[]))
  reason=None
  if any(a==b for r in child for a,b in zip(r,r[1:])):reason='boundary_double'
  elif not opening_ok(child):reason='opening_changed'
  elif canon(sum(child,[]))==old:reason='equality_pattern_unchanged'
  else:
   wc=windows(child)
   if wc==wp:reason='window_isomorph_signature_unchanged'
   elif pairs and not any(wc[a]!=wc[b]for a,b in pairs):reason='all_parent_shifted_pairs_survive'
  cert=None
  if reason is None and truth is not None:
   cert=exclusion(m,truth,child)
   if cert is None:reason='parent_plaintext_still_legal'
  if reason:
   rejected.append(dict(attempt=attempt,reason=reason));continue
  assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
  return child,dict(seed=ss,accepted_attempt=attempt,replacements=rejected,fixed_prefix_lengths=fixed,body_histograms_preserved=True,openings_preserved=True,no_doubles=True,global_equality_pattern_changed=True,parent_shifted_pairs=len(pairs),broken_parent_shifted_pairs=sum(wc[a]!=wc[b]for a,b in pairs),window_signature_changed=True,parent_plaintext_exclusion=cert,all83resets_excluded=cert is not None,eye_certificate_pending_empty_exhaustion=truth is None)
 raise RuntimeError('Frozen10000null-permutation attempts exhausted')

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
