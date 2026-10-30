#!/Users/vycdev/eyeloop/venv/bin/python
"""Independent histogram-based reconstruction of report draws and Markdown."""
import math,collections,numpy as np

def independent(rows,target,draws=2000,seed=71420261030):
 roles={'644':['R_6_3','R_6_3_NULL','K0'],'662':['DP24','DP24_NULL','K0']}; rng=np.random.default_rng(seed);result={}
 for cohort,names in roles.items():
  byblock={}
  for r in rows:
   if r['cohort']==cohort:byblock.setdefault(r['block'],{})[r['role']]=r
  strata={}
  for block in sorted(byblock):
   r=byblock[block][names[0]];strata.setdefault((r['language'],r['book']),[]).append(block)
  for name in names:
   for lang in ('all','en','fi'):
    for scope in ('all','corner'):result['/'.join((cohort,name,lang,scope))]=[]
  for draw in range(draws):
   weights=collections.Counter()
   for population in strata.values():
    for ix in rng.integers(0,len(population),len(population)):weights[population[ix]]+=1
   for name in names:
    for lang in ('all','en','fi'):
     for scope in ('all','corner'):
      hist=[collections.Counter(),collections.Counter()]; n=0
      for block,w in weights.items():
       row=byblock[block][name]
       if lang!='all' and row['language']!=lang:continue
       if scope=='corner' and not row['corner']:continue
       n+=w; hist[0][row['D']]+=w;hist[1][row['C']]+=w
      values=[]
      for h,field in zip(hist,('D','C')):
       if not n:values.append([None,None,None]);continue
       def at(p):
        goal=math.ceil(p*n);acc=0
        for v,count in sorted(h.items()):
         acc+=count
         if acc>=goal:return v
       below=sum(count for v,count in h.items() if v<target[field]);tied=h[target[field]]
       values.append([at(.025),at(.975),(below+tied/2)/n])
      result['/'.join((cohort,name,lang,scope))].append([n,*values])
 return result

def render(data):
 lines=['| Cohort/role/language/scope | N | D band | D below/equal/above | D mid | C band | C below/equal/above | C mid |','|---|---:|---|---|---:|---|---|---:|']
 def mid(x):return 'undefined' if x is None else format(x,'.6f')
 for name,row in data.items():
  cells=[name,str(row['n'])]
  for stat in ('D','C'):
   z=row[stat];cells.extend([str(z['band']),str(z['below'])+'/'+str(z['equal'])+'/'+str(z['above']),mid(z['midquantile'])])
  lines.append('| '+' | '.join(cells)+' |')
 return '\n'.join(lines)+'\n'
