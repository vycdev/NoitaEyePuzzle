"""Serialized reporting rule, renderer and strict number parser."""
import json,re
LABELS=['FAILED_CONTROL','CONTROL_ORDER_MISSED','INPUT_LIMITED','INCOMPLETE','INSTRUMENT_WEAK','PILOT_TOO_SLOW','ENCODING_FAULT','FINITE_EQUIVALENCE']
def finalizer(r):
 if not r['controls']:return 'FAILED_CONTROL'
 if not r['order']:return 'CONTROL_ORDER_MISSED'
 if not r['inputs']:return 'INPUT_LIMITED'
 if not r['complete']:return 'INCOMPLETE'
 if not r['sensitive']:return 'INSTRUMENT_WEAK'
 if not r['timely']:return 'PILOT_TOO_SLOW'
 if r['historical_mismatch'] and r['confirmed']:return 'ENCODING_FAULT'
 if r['own_mismatch'] or r['historical_mismatch']:return 'FAILED_CONTROL'
 return 'FINITE_EQUIVALENCE'
def render(r):
 return '|'+finalizer(r)+'|'+str(r['fibres'])+'|'+str(r['classes'])+'|'+str(r['empty'])+'|\n'
def parse(s):
 m=re.fullmatch(r'\|([A-Z_]+)\|(0|[1-9][0-9]*)\|(0|[1-9][0-9]*)\|(0|[1-9][0-9]*)\|\n',s)
 if not m or m[1] not in LABELS:raise ValueError('invalid rendered report')
 return dict(label=m[1],fibres=int(m[2]),classes=int(m[3]),empty=int(m[4]))
def roundtrip(r):return parse(render(json.loads(json.dumps(r,allow_nan=False))))
