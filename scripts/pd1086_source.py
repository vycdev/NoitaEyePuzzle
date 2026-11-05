from pd1086_models import *
import ctypes
import numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
def build_detectors():
 for source,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/'scripts'/source),'-o',str(G/name)],check=True)
def base_source(seed,corpus):
 ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text());nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef)and z.name in ['opening','lcp','plaintext']or isinstance(z,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='COPIES'for t in z.targets)];exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1065source1086','exec'),ns);return ns['plaintext'](seed,corpus),ns['COPIES']
def source_join(m,seed,corpus,h):
 (pt,prov),copies=base_source(seed,corpus);rng=random.Random(seed+5000);joins=[];pt[1][29:32]=pt[0][29:32];pt[1][37:49]=pt[0][37:49]
 for start,end in [(24,29),(32,37)]:
  ref=pt[0][start:end]
  for attempt in range(100000):
   off=rng.randrange(len(corpus)-4);part=[ABC.index(c)for c in corpus[off:off+5]]
   if part[-1]==ref[-1]and all(a!=b and h[a]==h[b]for a,b in zip(part[:4],ref[:4]))and(start!=24 or part[0]!=pt[2][24]):
    pt[1][start:end]=part;joins.append(dict(start=start,offset=off,attempts=attempt+1));break
  else:raise RuntimeError('Frozen100000class-preserving bridge attempts exhausted')
 ct=encode(m,pt,list(range(83)),h)
 if not structural(ct)['mask49']or structural(ct)['forks']!=36:raise RuntimeError('Class-preserving bridge does not realize mask/forks for this recipe')
 return pt,dict(base_windows=prov,bridges=joins,copies=copies),copies

def measures(ct,copies=None):
 hits=independent_detect(ct);assert hits==frozen_detect(ct);found=[]
 if copies:
  for i,s,j,u,n in copies:found.append(any(h['i']==i and h['j']==j and h['d']==u-s and min(h['t'],s+n)-max(h['s'],s)>=24 for h in hits))
 mm=merged(hits);return dict(**structural(ct),detected=len(hits),non_identity=sum(any(a!=b for a,b in h['arrows'])for h in hits),merged=len(mm['windows']),closures=mm['closures']['total'],noncommuting=commutation(hits)['noncommuting'],copies_found=sum(found),per_copy_found=found),hits

def facts(ms):return dict(lengths=ms['lengths'],forks=ms['forks']==36,mask=ms['mask49'],no_doubles=ms['doubles']==0,all_labels=ms['labels']==83,pearson=ms['pearson']<=180,copies=ms['copies_found']>=12,non_identity=ms['non_identity']>=18,detected=ms['detected']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119)
# Public fetch/normalization is pure and rebound to task-owned directories.
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
def sources(slot,label):
 path=R/f'{label}_SOURCE1086.json'
 if path.exists():return read(path)['books']
 res=read(R/'RESERVATIONS1086.json');foreign=read(G/'foreign_union1086.json');old=set(foreign['hashes']);selected=[];rejected=[]
 for bid in res['reserved_ids'][slot*40:slot*40+40]:
  try:
   row=fetch(bid);assert not{row['raw']['sha256'],row['normalized']['sha256'],row['collapsed_sha256'],row['normalized_newline_sha256']}&old,'Prior source collision';selected.append(row);print('SOURCE',label,bid,row['title'].replace('\n',' '),flush=True)
   if len(selected)==4:break
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  write(path,dict(before_cohort_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,slot=slot))
 write(path,dict(before_cohort_plants=True,books=selected,used_ids=[b['book']for b in selected],rejected=rejected,slot=slot));assert len(selected)==4,'Frozen40candidate source slot exhausted';res['used_ids']=sorted(set(res['used_ids'])|{b['book']for b in selected});write(R/'RESERVATIONS1086.json',res);checkpoint(f'{label} source books before plants');return selected

def exclusion(m,truth,child):
 # H27 requires joint unknown-map proof in the exact solver, never this check.
 if m['rule']=='unknown':return None
 canonical=encode(m,truth,list(range(m['n'])));f={};iv={}
 for b,(r,s)in enumerate(zip(canonical,child)):
  for t,(x,y)in enumerate(zip(r,s)):
   if x in f and f[x]!=y or y in iv and iv[y]!=x:return dict(body=b,offset=t,site=x,glyph=y,function_conflict=f.get(x),inverse_conflict=iv.get(y),all_namings_excluded=True)
   f[x]=y;iv[y]=x
 return None
# Strict1084block kernel: detected spans and borders locked literally.
defs(ROOT/'scripts/m86_1084_nulls.py',{'make_null'},globals())
