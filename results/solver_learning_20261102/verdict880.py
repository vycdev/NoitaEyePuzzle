"""Shared final label, sealing guard, and value checks used by controls and closeout."""
def verdict(rows=(),unlocks=None,rung=None,errors=(),complete=True,pilot_pass=True,speed_ratio=0):
 if errors:return 'FAILED_CONTROL'
 if not complete:return 'INCOMPLETE'
 if not pilot_pass:return 'PILOT_FLAT'
 u=unlocks or {};r=rung or {};best=max((u.get(a,0) for a in ('PI','PIN','PINR')),default=0)
 if r.get('pilots',0)==2 and r.get('fresh',0)>=3:return 'R1_CLEARS'
 if best>=8 and best>=2*u.get('P',0):return 'WALL_MOVED'
 if speed_ratio>=10 and best<8:return 'SPEED_ONLY'
 return 'WALL_STANDS'
def catalogue_errors(z,expected,texts=None,reference=None,counter=False):
 errors=[]
 if z['status']=='UNKNOWN':errors.append('catalogue censored')
 if counter:
  if z['class_count']!=len(expected):errors.append('class count includes illegal or omits legal image')
 elif {tuple(x) for x in z['all_T']}!=set(expected):errors.append('legal-key catalogue mismatch')
 if texts is not None and z['distinct_plaintexts']!=len(texts):errors.append('distinct plaintext count mismatch')
 if reference:
  for f in ('status','nodes','domain_cuts','path_passes','conflicts','branches','all_T'):
   if z[f]!=reference[f]:errors.append('incremental fixed-point/tree mismatch: '+f)
 return errors
