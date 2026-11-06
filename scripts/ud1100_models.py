"""Read-only1098 rule adapters, plus independent eight-body one-bit charts."""
from ud1100_common import *
NAMES=['REED16','ROTOR4','OFFSET4','SWITCH8','ROUTE16','ORDER24','GAP5','GAP26','PULSE4','PHASE7','RATE8','OCTAVE24','CHART256']
SIZES=[16,16,16,8,16,24,27,702,16,7,256,16777216,256]
defs(ROOT/'scripts/m88_1098_models.py',{'basebank','member','clock_value','_chart','chart','sites','encode','allkeys','anatomy'},globals())
_old_chart=_chart
@lru_cache(None)
def _chart(n,bank,s,b,q,k,kind):
 if kind=='CHART256':
  # Same one-or-two extra complement turns as ROTOR4, with eight independent
  # bits instead of repeating four bits. No additional site or key freedom.
  bit=(k>>(b-1))&1 if b else 0
  k=bit<<( (b-1)%4 ) if b else 0;kind='ROTOR4'
 return _old_chart(n,bank,s,b,q,k,kind)
