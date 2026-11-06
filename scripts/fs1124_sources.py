"""Unchanged1054/1076joined-prose source and strict1084null law, owned paths."""
from fs1124_solver import *
import urllib.request,unicodedata,shutil,ctypes,numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect'},globals())
defs(ROOT/'scripts/ct1085_sources.py',{'fetch'},globals())
defs(ROOT/'scripts/m91w1117_sources.py',{'strict_null'},globals())
defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},globals())
def build_support():
 for src,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
def base_source(seed,corpus):
 ns=dict(globals());tree=ast.parse((ROOT/'scripts/rt1065_controls.py').read_text());nodes=[z for z in tree.body if isinstance(z,ast.FunctionDef) and z.name in ['opening','lcp','plaintext'] or isinstance(z,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='COPIES' for t in z.targets)]
 exec(compile(ast.Module(body=nodes,type_ignores=[]),'pinned1054builder1124','exec'),ns);return ns['plaintext'](seed,corpus),ns['COPIES']
def source_join_d(model,q,seed,corpus,D):
 ns=dict(globals());ns['table']=lambda _:tuple(tuple((s+d)%83 for d in D) for s in range(83));ns['encode']=lambda m,q,pt:encode_d(m,q,pt,list(range(83)),D)
 ns['opening_ok']=lambda ct:list(map(len,ct))==L and all(lcp(ct[i],ct[j])==k for i,j,k in TREE)
 ns['plaintext']=lambda sd,cp:base_source(sd,cp)[0];defs(ROOT/'scripts/m86_1084_source.py',{'source_join'},ns)
 pt,prov=ns['source_join'](model,q,seed,corpus);return pt,prov

def locate(rel):
 for lane in [3,1,2,*range(4,16)]:
  root=ROOT.with_name('NoitaEyePuzzle' if lane==1 else f'NoitaEyePuzzle-lane{lane}');p=root/rel
  if p.exists():return p
 raise FileNotFoundError(rel)
def language():
 old=read(ROOT/'results/free_select_1076_20261105/SELECTOR1076.json');src=locate(old['table']['path']);assert sha(src)==TABLE_SHA;shutil.copyfile(src,G/'selector27.bin')
 sr=read(ROOT/'results/free_select_1076_20261105/SCORER1076.json');src=locate(sr['table']['path']);assert sha(src)==sr['table']['sha256'];shutil.copyfile(src,G/'lm27.npy')
 training=[]
 for bid in [11,84]:
  src=locate(f'generated/fs1076/books/TRAIN{bid}.txt');shutil.copyfile(src,G/f'books/TRAIN{bid}.txt');training.append(pin(G/f'books/TRAIN{bid}.txt'))
 write(R/'LANGUAGE1124.json',dict(selector_table=pin(G/'selector27.bin'),A27v3_table=pin(G/'lm27.npy'),training=training,rule_sha256=V3_SHA,A27v3_report_only=True))
_READ=None
defs(ROOT/'scripts/m91w1117_sources.py',{'model'},globals())
def fresh_sources(phase='pilot'):
 dest=R/f'{phase.upper()}_SOURCES1124.json'
 if dest.exists():return read(dest)['books']
 res=read(R/'RESERVATIONS1124.json');inv=read(G/'freshness_inventory.json');old=set(inv['hashes']);used=set(inv['ids'])|set(res['used_ids']);chosen=[];rejected=[];wanted=2 if phase=='pilot' else 4
 for bid in res['cohorts'][phase]:
  clock('source_preflight',phase=phase,book=bid);assert bid not in used
  try:
   b=fetch(bid);assert not {b['raw']['sha256'],b['normalized']['sha256'],b['collapsed_sha256'],b['normalized_newline_sha256']}&old,'Prior source hash collision';chosen.append(b);print('SOURCE',bid,b['title'].replace('\n',' '),flush=True)
  except Exception as e:rejected.append(dict(book=bid,error=repr(e)));print('SOURCE_SKIP',bid,str(e),flush=True)
  if len(chosen)==wanted:break
 assert len(chosen)==wanted,'Frozen source candidates exhausted'
 write(dest,dict(status='FROZEN_BEFORE_PLANTS',books=chosen,used_ids=[b['book'] for b in chosen],rejected=rejected,law='First eligible English prose sources from disjoint frozen80candidatecohorts; fixed metadata/size/hash preflight, no recovery-output selection.'))
 res['used_ids']=sorted(set(res['used_ids'])|{b['book'] for b in chosen});write(R/'RESERVATIONS1124.json',res);return chosen
