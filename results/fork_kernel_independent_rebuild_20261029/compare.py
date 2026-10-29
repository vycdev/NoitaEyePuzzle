#!/usr/bin/env python3
"""Exact-schema comparison and tolerance classification, retaining all differences."""
import math

def compare(a,b,path='',coef=False):
 dif=[]
 if isinstance(a,dict) and isinstance(b,dict):
  if set(a)!=set(b):raise ValueError('schema key mismatch at '+path)
  for k in sorted(a):dif.extend(compare(a[k],b[k],path+'/'+str(k),coef or k=='coefficients'))
 elif isinstance(a,list) and isinstance(b,list):
  if len(a)!=len(b):raise ValueError('schema length mismatch at '+path)
  for i,(x,y) in enumerate(zip(a,b)):dif.extend(compare(x,y,path+'/'+str(i),coef))
 elif type(a)==bool or type(b)==bool or isinstance(a,str) or isinstance(b,str) or a is None or b is None or isinstance(a,int) and isinstance(b,int):
  if a!=b:dif.append({'path':path,'old':a,'new':b,'pass':False})
 elif isinstance(a,(float,int)) and isinstance(b,(float,int)):
  if not math.isfinite(a) or not math.isfinite(b):raise ValueError('nonfinite')
  if a!=b:
   delta=abs(a-b);tol=1e-4 if coef else 1e-5+1e-8*abs(b);dif.append({'path':path,'old':a,'new':b,'abs':delta,'tolerance':tol,'pass':delta<=tol})
 elif a!=b:raise ValueError('type mismatch at '+path)
 return dif
