#!/Users/vycdev/eyeloop/venv/bin/python
"""Fixed descriptive placements, with explicit complete-block validation."""
import json,math,collections
ROLES={'644':('R_6_3','R_6_3_NULL','K0'),'662':('DP24','DP24_NULL','K0')}

def validate(rows,expected=None):
    seen={}
    for row in rows:
        cohort=row['cohort']; role=row['role']; key=(cohort,row['block'],role)
        if cohort not in ROLES or role not in ROLES[cohort] or key in seen:raise ValueError('cohort/role identity or duplicate')
        if row['language'] not in ('en','fi') or row['book'] is None:raise ValueError('missing stratum')
        seen[key]=row
    groups=collections.defaultdict(dict)
    for (c,b,r),x in seen.items():groups[c,b][r]=x
    for (c,b),v in groups.items():
        if set(v)!=set(ROLES[c]):raise ValueError('missing parent or role')
        if len({(x['language'],x['book']) for x in v.values()})!=1:raise ValueError('stratum mismatch')
        parent=ROLES[c][0]; null=ROLES[c][1]
        if v[null].get('parent')!=parent:raise ValueError('wrong parent')
    if expected is not None:
        for c,n in expected.items():
            if sum(k[0]==c for k in groups)!=n:raise ValueError('wrong allocated block count')
    return groups

def qnearest(sorted_values,q):
    return sorted_values[max(0,math.ceil(q*len(sorted_values))-1)] if sorted_values else None

def placement(rows,target):
    out={}
    for cohort in ROLES:
      for role in ROLES[cohort]:
       for language in ('all','en','fi'):
        for corner in (False,True):
         sample=[r for r in rows if r['cohort']==cohort and r['role']==role and (language=='all' or r['language']==language) and (not corner or r['corner'])]
         item={'n':len(sample)}
         for stat in ('D','C'):
          v=sorted(r[stat] for r in sample);t=target[stat];lo=sum(x<t for x in v);eq=sum(x==t for x in v)
          item[stat]={'band':[qnearest(v,.025),qnearest(v,.975)],'below':lo,'equal':eq,'above':len(v)-lo-eq,'midquantile':(lo+eq/2)/len(v) if v else None}
         out['/'.join([cohort,role,language,'corner' if corner else 'all'])]=item
    return out

def markdown(data):
 out=['| Cohort/role/language/scope | N | D band | D below/equal/above | D mid | C band | C below/equal/above | C mid |','|---|---:|---|---|---:|---|---|---:|']
 for k,x in data.items():
  d=x['D'];c=x['C']; fmt=lambda v:'undefined' if v is None else f'{v:.6f}'
  out.append(f"| {k} | {x['n']} | {d['band']} | {d['below']}/{d['equal']}/{d['above']} | {fmt(d['midquantile'])} | {c['band']} | {c['below']}/{c['equal']}/{c['above']} | {fmt(c['midquantile'])} |")
 return '\n'.join(out)+'\n'
