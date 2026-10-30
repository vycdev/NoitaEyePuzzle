"""Categorical closure statuses in each selected subgroup."""
import collections,json,pathlib
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3')
def closure(rows):
 out={}
 for arm in ARMS:
  for scope in ('all','en','fi'):
   for name,event in (('E',True),('non_E_C',False)):
    group=[r for r in rows if r['arm']==arm and (scope=='all' or r['language']==scope) and r['C'] and r['E']==event]
    c=collections.Counter(r['closure_status'] for r in group);out[arm+'/'+scope+'/'+name]={'n':len(group),'EXACT':c['EXACT'],'AT_LEAST':c['AT_LEAST'],'UNKNOWN':c['UNKNOWN'],'other':len(group)-sum(c[x] for x in ('EXACT','AT_LEAST','UNKNOWN'))}
 return out
def write(rows,path):
 data=closure(rows);pathlib.Path(path).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n');return data
