"""Separate reporting and physical witness validator."""
import math
from observer799 import observe,probability,canonical

def validate_row(row,result):
 # Do not call the finalizer when independently deciding precedence.
 flags=[(not row['controls'],'FAILED_CONTROL'),(not row['order'],'CONTROL_ORDER_MISSED'),(not row['inputs'],'INPUT_LIMITED'),(not row['complete'],'INCOMPLETE'),(not row['sensitive'],'INSTRUMENT_WEAK'),(not row['timely'],'PILOT_TOO_SLOW'),(row['historical_mismatch'] and row['confirmed'],'ENCODING_FAULT'),(row['own_mismatch'] or row['historical_mismatch'],'FAILED_CONTROL')]
 expected=next((v for ok,v in flags if ok),'FINITE_EQUIVALENCE')
 assert result==dict(label=expected,fibres=row['fibres'],classes=row['classes'],empty=row['empty'])
 assert 0<=result['empty']<=result['fibres'] and result['classes']>=0
 return True

def witness(p,c,pt,w):
 parts=w.split(':');bank=tuple(map(int,parts[0]));read=tuple(map(int,parts[1]));U=[tuple(map(int,v)) for v in parts[2:-1]];raw=tuple(map(int,parts[-1]));names={};deck=[None]*p['n']
 for x,y in zip(raw,c):
  if x in names:assert names[x]==y
  names[x]=y
 unused=iter(sorted(set(range(p['n']))-set(names.values())))
 for x in range(p['n']):deck[x]=names[x] if x in names else next(unused)
 assert probability(p,pt)>0
 assert observe(p,bank,read,U,deck,pt)==(tuple(c[:5]),tuple(c[5:]))
 return deck
