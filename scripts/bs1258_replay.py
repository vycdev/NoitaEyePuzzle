"""Frozen numeric interface for exact synthetic card-puzzle discovery."""
from bs1258_model import *

def endpoint_equations(p):
 rs=readers(p['n'],p['a']);out=[]
 for t in range(max(map(len,p['crib']))):
  for b,(row,ct) in enumerate(zip(p['crib'],p['ciphertext'])):
   if t>=len(row):continue
   assert all(x is not None for x in row[:t+1]),'whole-text rung only'
   out.append((tuple(reversed(row[:t])),rs[row[t]],p['q'][ct[t]],b,t))
 return out

def replay(p,k):
 """Independent new endpoint replay, plus the reused full physical certifier."""
 for word,x,y,b,t in endpoint_equations(p):
  v=x
  for z in word:v=k['B'][k['T'][z][v]]
  assert v==y,(b,t,v,y)
 return verify(p,k)
