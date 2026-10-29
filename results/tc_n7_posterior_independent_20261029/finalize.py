"""Strict semantic finalizer; comparisons use clean re-aggregation, not hashes."""
import json,copy
from pathlib import Path

def strict(text):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d: raise ValueError('duplicate field/class')
   d[k]=v
  return d
 return json.loads(text,object_pairs_hook=pairs)
def compare(actual,clean):
 if actual!=clean:raise ValueError('semantic discrepancy')
def sample_set(actual,expected):
 if len(actual)!=len(set(actual)) or set(actual)!=set(expected):raise ValueError('missing or duplicate sample')
def keys_equal(actual,clean):
 if actual!=clean:raise ValueError('truncated or changed enumeration')
def selftest():
 base={'classes':{'p':'1/3','q':'2/3'},'unnormalized':{'p':'1','q':'2'},'verdict':'unattainable'}
 compare(base,copy.deepcopy(base));sample_set([0,8],[0,8]);keys_equal('a\nb\n','a\nb\n')
 mutants=[]
 for op in ('numerator','missing','verdict'):
  v=copy.deepcopy(base)
  if op=='numerator':v['unnormalized']['p']='2'
  if op=='missing':del v['classes']['q']
  if op=='verdict':v['verdict']='attainable'
  mutants.append(lambda v=v:compare(v,base))
 mutants += [lambda:strict('{"classes":{"x":1,"x":2}}'),lambda:sample_set([0],[0,8]),lambda:sample_set([0,0],[0,8]),lambda:keys_equal('a\n','a\nb\n')]
 for mutation in mutants:
  try:mutation()
  except ValueError:continue
  raise AssertionError('corruption escaped validation')
 print('PASS: numerator, missing/duplicate class, missing/duplicate sample, verdict, truncated key stream')
if __name__=='__main__':selftest()
