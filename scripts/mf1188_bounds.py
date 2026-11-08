"""Intersect certified prefix intervals across equal-input timed attempts."""
def merge(new,old):
 def bounds(r):
  if r['status']=='SAT':return [1028,None]
  v=r.get('first_death_cell');return [v,v] if v is not None else r.get('first_death_bracket',[1,None])
 a,b=bounds(new),bounds(old);lo=max(a[0],b[0]);uu=[x for x in (a[1],b[1]) if x is not None];hi=min(uu) if uu else None
 assert hi is None or lo<=hi,(a,b)
 new['raw_attempt_status']=new['status'];new['first_death_bracket']=[lo,hi];new['first_death_cell']=lo if lo==hi else None
 if hi is not None:new['status']='UNSAT'
 new['certified_boundary_sources']=[new.get('output'),old.get('output')];new['initial_attempt']=old
 return new
