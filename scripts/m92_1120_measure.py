"""Owned detector adapter and synthetic source; no Eye payload access."""
from m92_1120_models import *
import ctypes, numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'measures','loose_block_null'},globals())
def build():
 for src,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
  subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
def base_source(seed,corpus):
 ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text())
 nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ['opening','lcp','plaintext'] or isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in z.targets)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen1054_verbatim_builder1117','exec'),ns)
 return ns['plaintext'](seed,corpus),ns['COPIES']
def source_join(model,q,seed,corpus):
 ns=dict(globals());D=steps(model);ns['table']=lambda _:tuple(tuple((s+d)%83 for d in D) for s in range(83))
 ns['opening_ok']=lambda ct:all(lcp(ct[i],ct[j])==k for i,j,k in TREE)
 ns['plaintext']=lambda sd,cp:base_source(sd,cp)[0]
 defs(ROOT/'scripts/m86_1084_source.py',{'source_join'},ns)
 pt,prov=ns['source_join'](model,q,seed,corpus);(_, _),copies=base_source(seed,corpus)
 return pt,dict(**prov,copies=copies),copies
def facts(ms):
 return dict(lengths=ms['lengths'],forks=ms['forks']==36,mask49=ms['mask49'],no_doubles=ms['doubles']==0,labels=ms['labels']==83,flat=ms['pearson']<=180,copies=ms['copies_found']>=12,non_identity=ms['non_identity']>=18,detected=ms['detected']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119)
def literal_copy_equations(model,ct,hits,naming,n=83,switch=49):
 """Check the hypothesized constant register difference on each detector hit.

 This is conditional on a real source copy, never a deduction from isomorphism.
 A nonconstant result is a constructive false-premise certificate.
 """
 pos={y:x for x,y in enumerate(naming)};out=[]
 for k,h in enumerate(hits):
  values=[]
  for b,start in [(h['i'],h['s']),(h['j'],h['u'])]:
   inv={y:x for x,y in enumerate(chart(model,b,n))}
   values.append([pos[y] if t<switch else inv[pos[y]] for t,y in enumerate(ct[b][start:start+h['n']],start)])
  ds=[(v-u)%n for u,v in zip(*values)]
  out.append(dict(hit=k,constant=len(set(ds))==1,deltas=ds))
 return out
