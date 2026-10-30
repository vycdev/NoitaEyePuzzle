"""Second standalone consumer: column-first parsing and moment/projection algebra.
Does not import matrix697 or any historical statistical implementation.
"""
from base697 import *
from fractions import Fraction
from collections import Counter

def split(records,n=4,m=32):
 # Validate identities before sorting by key then source, not row-major insertion.
 identity=[(x['language'],x['arm'],x['column'],x['row']) for x in records]
 target={(l,a,j,i) for l in LANGS for a in ARMS for j in range(m) for i in range(n)}
 assert len(identity)==len(target) and set(identity)==target
 out={l:{t:{} for t in METRICS} for l in LANGS};groups={}
 for r in records:groups[r['language'],r['arm'],r['column'],r['row']]=r
 for l in LANGS:
  for t in METRICS:
   for a in ARMS:
    cols=[]
    for j in range(m):
     col=[]
     for i in range(n):
      r=groups[l,a,j,i]
      if t=='E8':
       v=None if r['E8_denominator']==0 else Fraction(r['E8_numerator'])/r['E8_denominator']
      else:v=r[t]
      col.append(v)
     cols.append(col)
    out[l][t][a]=cols
   out[l][t][VIEWS[2]]=[]
   for c0,c1 in zip(out[l][t][ARMS[0]],out[l][t][ARMS[1]]):out[l][t][VIEWS[2]].append([None if x is None or y is None else y-x for x,y in zip(c0,c1)])
 return out

def calc(columns,exact=False):
 m=len(columns);n=len(columns[0]) if m else 0
 if m==0 or n==0:return None
 assert all(len(c)==n and all(v is not None for v in c) for c in columns)
 if exact:
  cols=[[Fraction(v) for v in col] for col in columns];zero=Fraction(0)
  cm=[sum(c,zero)/n for c in cols];rm=[sum((c[i] for c in cols),zero)/m for i in range(n)];g=sum(cm,zero)/m
  total=sum((v*v for c in cols for v in c),zero)/(n*m)-g*g
  source=sum((v*v for v in rm),zero)/n-g*g;key=sum((v*v for v in cm),zero)/m-g*g;inter=total-source-key
  assert min(total,source,key,inter)>=0
  result={'mean':float(g),**{k:float(v) for k,v in zip(COMPONENTS,[total,source,key,inter])},'fractions':{k:float(v/total) if total else None for k,v in zip(COMPONENTS[1:],[source,key,inter])},'exact':{k:str(v) for k,v in zip(COMPONENTS,[total,source,key,inter])},'exact_additive_identity':True,'row_averages':list(map(float,rm)),'column_averages':list(map(float,cm)),'variation_row_averages':float(source),'variation_column_averages':float(key)}
 else:
  vals=[float(v) for col in columns for v in col]
  if len(set(vals))==1:return {'mean':vals[0],**{c:0. for c in COMPONENTS},'fractions':{c:None for c in COMPONENTS[1:]}}
  cm=[math.fsum(float(v) for v in c)/n for c in columns];rm=[math.fsum(float(c[i]) for c in columns)/m for i in range(n)];g=math.fsum(vals)/(n*m)
  # Explicit projected vectors, and residual obtained by a different moment route.
  total=math.fsum((v-g)*(v-g) for v in vals)/(n*m)
  source=math.fsum((v-g)*(v-g) for v in rm)/n;key=math.fsum((v-g)*(v-g) for v in cm)/m
  inter=math.fsum((float(columns[j][i])-rm[i]-cm[j]+g)**2 for j in range(m) for i in range(n))/(n*m)
  assert math.isclose(total,source+key+inter,abs_tol=2e-9,rel_tol=2e-10)
  result={'mean':g,**dict(zip(COMPONENTS,[total,source,key,inter])),'fractions':{c:v/total if total else None for c,v in zip(COMPONENTS[1:],[source,key,inter])}}
 return result

def omit(cols):
 if not cols or not cols[0]:return None
 return {'leave_one_source':[calc([c[:i]+c[i+1:] for c in cols]) for i in range(len(cols[0]))],'leave_one_key':[calc(cols[:j]+cols[j+1:]) for j in range(len(cols))]}
def selections(cols):
 m=len(cols);n=len(cols[0]) if m else 0
 bad={(i,j) for j in range(m) for i in range(n) if cols[j][i] is None}
 goodcol=sorted(set(range(m))-{j for i,j in bad});goodrow=sorted(set(range(n))-{i for i,j in bad})
 return {'complete_columns':(list(range(n)),goodcol),'complete_rows':(goodrow,list(range(m)))}
def chosen(cols,r,c):return [[cols[j][i] for i in r] for j in c]
def profile(cols):
 m=len(cols);n=len(cols[0]);sel=selections(cols);missing=[[cols[j][i] is None for j in range(m)] for i in range(n)];count=sum(sum(r) for r in missing);full=count==0
 rect={}
 for name,(rr,cc) in sel.items():
  c=chosen(cols,rr,cc);rect[name]={'rows':rr,'columns':cc,'dimensions':[len(rr),len(cc)],'decomposition':calc(c,True),'sensitivity':None if full else omit(c)}
 def marginal(v):
  vv=[float(x) for x in v if x is not None];return {'n':len(vv),'missing':len(v)-len(vv),'mean':math.fsum(vv)/len(vv) if vv else None}
 return {'dimensions':[n,m],'missingness':missing,'missing':count,'values':[[float(cols[j][i]) if cols[j][i] is not None else None for j in range(m)] for i in range(n)],'per_source':[marginal([c[i] for c in cols]) for i in range(n)],'per_key':[marginal(c) for c in cols],'complete':full,'full':calc(cols,True) if full else None,'sensitivity':omit(cols) if full else None,'rectangles':rect}
def reconstruct(records,n=4,m=32):
 cols=split(records,n,m);strata={}
 for l in LANGS:
  strata[l]={}
  for t in METRICS:strata[l][t]={a:profile(cols[l][t][a]) for a in VIEWS}
 mean={};difference={}
 for t in METRICS:
  mean[t]={};difference[t]={}
  for a in VIEWS:
   pair=[strata[l][t][a]['full'] for l in LANGS]
   if all(pair):x,y=[r['mean'] for r in pair];mean[t][a]=.5*x+.5*y;difference[t][a]=y-x
   else:mean[t][a]=difference[t][a]=None
 return {'status':'COMPLETE','strata':strata,'pooled_mean_50_50':mean,'language_mean_contrast_fi_minus_en':difference}

def resample(records,indices,n=4,m=32):
 cols=split(records,n,m);answer={}
 for l in LANGS:
  answer[l]={}
  for t in METRICS:
   answer[l][t]={}
   for a in VIEWS:
    original=cols[l][t][a];draws=[]
    for ix in indices[l]:
     cc=[[original[j][i] for i in ix['rows']] for j in ix['columns']];sel=selections(cc);d={}
     for label,(rr,jj) in sel.items():d[label]={'dimensions':[len(rr),len(jj)],'decomposition':calc(chosen(cc,rr,jj))}
     draws.append(d)
    answer[l][t][a]=draws
 return answer

def bounds(samples):
 answer={}
 for l in LANGS:
  answer[l]={}
  for t in METRICS:
   answer[l][t]={}
   for a in VIEWS:
    answer[l][t][a]={}
    for rect in ['complete_columns','complete_rows']:
     sample=[d[rect] for d in samples[l][t][a]];vectors={f:[] for f in ['mean',*COMPONENTS,*['fraction_'+c for c in COMPONENTS[1:]]]}
     for d in sample:
      z=d['decomposition']
      for f in vectors:
       v=None if z is None else z['fractions'][f.removeprefix('fraction_')] if f.startswith('fraction_') else z[f]
       if v is not None:vectors[f].append(v)
     estimates={}
     for f,vec in vectors.items():
      vec=sorted(vec);n1=len(vec);estimates[f]={'defined':n1,'undefined':len(sample)-n1,'percentile95':[vec[(n1+39)//40-1],vec[(39*n1+39)//40-1]] if n1 else [None,None]}
     answer[l][t][a][rect]={'draws':len(sample),'dimensions_counts':dict(sorted(Counter(str(d['dimensions'][0])+'x'+str(d['dimensions'][1]) for d in sample).items())),'estimates':estimates}
 return answer

def render(result):
 if result['status']!='COMPLETE':return f"Status: {result['status']}\nReason: {result.get('reason','')}\n"
 text=['|Language|Metric|Arm/contrast|Mean|Total|Source / key / interaction|Fractions S / K / I|Missing|','|---|---|---|---:|---:|---|---|---:|']
 def number(x):return 'undefined' if x is None else '%.9g'%x
 for l in LANGS:
  for t in METRICS:
   for a in VIEWS:
    r=result['strata'][l][t][a];z=r['full']
    if z:row=[l,t,a,number(z['mean']),number(z['total']),' / '.join(number(z[c]) for c in ('source','key','interaction')),' / '.join(number(z['fractions'][c]) for c in ('source','key','interaction')),str(r['missing'])]
    else:row=[l,t,a,'incomplete','undefined','see rectangles','see rectangles',str(r['missing'])]
    text.append('|{}|'.format('|'.join(row)))
 return '\n'.join(text)+'\n'
def consume(path,out,indices,n=4,m=32,boot=True,write_raw=True):
 records=list(rows(path));z=reconstruct(records,n,m);save(out/'SUMMARY.json',z);(out/'TABLES.md').write_text(render(load(out/'SUMMARY.json')))
 raw=resample(records,indices,n,m) if boot else None
 if boot:
  save(out/'BOOTSTRAP.json',bounds(raw))
  if write_raw:save(out/'raw.json',raw)
 return z,raw
