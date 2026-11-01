from laws785 import *
import ctypes
_lib=None
def dl(k,ct,cap=20000,all_bindings=False):
 global _lib
 if _lib is None:_lib=ctypes.CDLL(str(D/'generated/libdecoder785.dylib'));_lib.decode785.restype=ctypes.c_int
 n=k['n'];a=k['a'];flat=flatten(ct);L=len(flat);starts=flatten([[1]+[0]*(len(row)-1) for row in ct]);arr=lambda xs:(ctypes.c_int*len(xs))(*xs);maxout=20000 if all_bindings else 1
 summary=arr([0]*4);texts=arr([0]*(maxout*L));maps=arr([0]*(maxout*n));B=k['B'] if k['law']=='R' else k['read']
 count=_lib.decode785(n,a,L,k['d'],len(B),cap,arr(flat),arr(starts),arr(B),arr(flatten(k['actions'])),int(all_bindings),summary,texts,maps,maxout)
 out=dict(DL=summary[0],nodes=summary[1],capped=bool(summary[2]),bindings=summary[3],completions=[])
 for z in range(count):out['completions'].append(dict(text=list(texts[z*L:(z+1)*L]),binding=list(maps[z*n:(z+1)*n])))
 return out
def witness(k,comp):
 b=comp['binding'].copy();free=[c for c in range(k['n']) if c not in b]
 for label in range(k['n']):
  if b[label]<0:b[label]=free.pop(0)
 return {**k,'deck':[b.index(c) for c in range(k['n'])]}
def accepted(p,k,ct,res):
 if not res['completions']:return None
 comp=res['completions'][0];text=split(comp['text'],p['lengths'])
 if tree(text)!=p['prefix']:return None
 prob=probability(p,text)
 if prob<=0:return None
 key=witness(k,comp);assert legal(key,p) and encode(key,text)==ct and positions(key,text)==ct
 return dict(plaintext=canon(comp['text']),raw_plaintext=comp['text'],key=key,source=str(prob),physical_routines=2,class_id=objsha(canon(comp['text'])))
