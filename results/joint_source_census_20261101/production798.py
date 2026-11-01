"""Frozen production joins, attribution and all final rendered consumers."""
from base798 import *
from observer798 import observe,violations,ancestry,from_spans
from fractions import Fraction

def measure(q):
 assert digest(q['pt'])==q['source_hash'];bad=violations(q['pt'])
 return dict(law=q['law'],trial=q['trial'],book=q['book'],language=q['language'],source_hash=q['source_hash'],bad=bool(bad),bad_runs=bad,s0=observe(q['pt'],0),s3=observe(q['pt'],3))

def join(proposals,measured):
 index={}
 for r in measured:
  key=(r['slot'],r['ordinal'],r['trial'],r['law']);assert key not in index,('duplicate source identity',key);index[key]=r
 out=[];used=set()
 for p in proposals:
  parts={}
  for law in LAWS:
   key=(p['slot'],p['ordinal'],p['trial'],law);r=index.get(key);used.add(key)
   if r is not None:assert r['bad']==(law in p['bad_laws']),('bad law identity',key)
   parts[law]=r
  out.append(dict(**p,parts=parts))
 assert set(index)<=used, 'unjoined source identity'
 return out

def aggregate(joined):
 groups={};patterns=collections.Counter()
 for r in joined:
  pattern=''.join('?' if r['parts'][law] is None else str(int(not r['parts'][law]['bad'])) for law in LAWS)
  patterns[pattern]+=1
  for law in LAWS:
   z=r['parts'][law];local=law not in r['bad_laws'];joint=not r['bad_laws']
   populations=['all']+(['local','joint' if joint else 'companion_discard'] if local else ['illegal'])
   for scope in ['all',r['language'],'book'+str(r['book'])]:
    for pop in populations:
     key='/'.join([law,scope,pop]);a=groups.setdefault(key,dict(n=0,known=0,unknown=0,A0=0,A3=0))
     a['n']+=1;a['unknown']+=z is None;a['known']+=z is not None
     if z is not None:
      for s in (0,3):a['A'+str(s)]+=event(z['s'+str(s)],s)
 for a in groups.values():
  for s in (0,3):a['A'+str(s)+'_bounds']=[a['A'+str(s)],a['A'+str(s)]+a['unknown']]
 # Exact decompositions and rate ratios. No independence approximation.
 ratios={}
 for law in LAWS:
  for scope in ['all','en','fi']+['book'+str(b['book']) for b in read(D/'INPUT_ALLOWLIST.json')['books']]:
   k=law+'/'+scope;d={p:groups.get(k+'/'+p,dict(n=0,known=0,unknown=0,A0=0,A3=0)) for p in ['all','local','illegal','companion_discard','joint']}
   for v in ['n','known','unknown','A0','A3']:
    assert d['all'][v]==d['local'][v]+d['illegal'][v]
    assert d['local'][v]==d['joint'][v]+d['companion_discard'][v]
   rr={}
   for s in (0,3):
    a='A'+str(s);rr[a]={}
    for num,den in [('local','all'),('joint','local'),('joint','companion_discard'),('companion_discard','local'),('joint','all')]:
     x,y=d[num],d[den]
     value=None if x['unknown'] or y['unknown'] or not x['n'] or not y['n'] or not y[a] else Fraction(x[a]*y['n'],x['n']*y[a])
     rr[a][num+'_over_'+den]=None if value is None else [value.numerator,value.denominator]
   ratios[k]=rr
 return dict(groups=groups,patterns=dict(patterns),ratios=ratios,proposals=len(joined),missing=sum(r['parts'][l] is None for r in joined for l in LAWS))

def tags_for(q):
 tags=ancestry(q['pt'],q['plan'],OPEN)
 for op in q['plan']:
  for t in range(max(0,op['start']),min(op['end'],len(q['pt'][op['body']]))):
   tag=tags[op['body']][t]
   if tag['kind']=='donor':
    tag['public_coordinate']=q['passageTrace'][tag['donor']]['at']+tag['coordinate']
 return tags

def forced_spans(q,tags,s):
 # Plan-pair interval intersections, with each overwritten position removed.
 out=[];loss=collections.Counter();nominal=dict(R=0,J=0,M=0)
 donor_ops=collections.defaultdict(list)
 for op in q['plan']:
  if op['donor'] is not None:donor_ops[op['donor']].append(op)
 for donor,ops in donor_ops.items():
  ell=len(ops[0]['text']);assert all(len(o['text'])==ell for o in ops)
  if ell>=24+s:nominal['R']+=len(ops)*(ell-s);nominal['J']+=ell-s;nominal['M']+=math.comb(len(ops),2)
  for x,y in itertools.combinations(ops,2):
   if x['body']==y['body']:loss['same_body_pairs']+=1;continue
   if x['body']>y['body']:x,y=y,x
   i,j=x['body'],y['body'];a,b=x['start'],y['start'];n=min(ell,max(0,L[i]-a),max(0,L[j]-b))
   loss['clipped_pair_columns']+=ell-n
   if a==b:loss['zero_offset_pairs']+=1;loss['zero_offset_columns']+=n;continue
   start=None
   for u in range(n+1):
    alive=u<n and all(tags[k][v].get('donor')==donor and tags[k][v]['coordinate']==u for k,v in [(i,a+u),(j,b+u)])
    if alive and start is None:start=u
    if not alive and start is not None:
     size=u-start
     if size>=24+s:out.append([i,j,b-a,a+start+s,a+u])
     else:loss['ineligible_surviving_pair_columns']+=size
     start=None
   loss['overwritten_pair_columns']+=sum(not all(tags[k][v].get('donor')==donor and tags[k][v]['coordinate']==u for k,v in [(i,a+u),(j,b+u)]) for u in range(n))
 return sorted(set(map(tuple,out))),dict(loss),nominal

def edge_set(lengths,spans):
 offsets=[0]
 for n in lengths:offsets.append(offsets[-1]+n)
 return {(offsets[i]+t,offsets[j]+t+d) for i,j,d,a,b in spans for t in range(a,b)}

def edge_category(x,y,coords,tags):
 i,a=coords[x];j,b=coords[y];p,q=tags[i][a],tags[j][b]
 if p['kind']==q['kind']=='donor':
  if (p['donor'],p['coordinate'])==(q['donor'],q['coordinate']):return 'forced_donor'
  if p['donor']!=q['donor'] and p['public_coordinate']==q['public_coordinate']:return 'cross_donor_same_book_coordinate'
  if p['donor']==q['donor'] and p['coordinate']!=q['coordinate']:return 'cross_column_periodicity'
 return 'other_literal'

def projected_graph(edges,coords):
 # Edges are already admitted by the frozen 24+s rule. Project each category
 # to maximal consecutive pair/offset intervals without applying a new cutoff.
 clocks=collections.defaultdict(list)
 for x,y in edges:
  i,a=coords[x];j,b=coords[y];clocks[i,j,b-a].append(a)
 spans=[]
 for (i,j,d),values in sorted(clocks.items()):
  values=sorted(set(values));start=last=values[0]
  for t in values[1:]:
   if t!=last+1:spans.append([i,j,d,start,last+1]);start=t
   last=t
  spans.append([i,j,d,start,last+1])
 c=from_spans(L,spans)
 return {k:c[k] for k in ['R','J','M','largest']}

def attribute(q,s):
 tags=tags_for(q);full=observe(q['pt'],s,True);spans,loss,nominal=forced_spans(q,tags,s)
 forced=from_spans(L,spans,True);fe=edge_set(L,spans);le=edge_set(L,full['windows']);assert fe<=le
 coords=[(i,t) for i,n in enumerate(L) for t in range(n)];flat=sum(q['pt'],[])
 bycat=collections.defaultdict(set);witness={}
 for x,y in sorted(le):
  category=edge_category(x,y,coords,tags);bycat[category].add((x,y))
  assert flat[x]==flat[y]
  if category not in witness:
   i,a=coords[x];j,b=coords[y]
   span=next(h for h in full['windows'] if h[0]==i and h[1]==j and h[2]==b-a and h[3]<=a<h[4])
   alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZ ' if q['language']=='en' else 'ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÅ '
   def literal(v):return ''.join(alphabet[t] if t<len(alphabet) else '{'+str(t)+'}' for t in v)
   witness[category]=dict(edge=[[i,a],[j,b]],tags=[tags[i][a],tags[j][b]],span=span,literal_left=literal(q['pt'][i][span[3]:span[4]]),literal_right=literal(q['pt'][j][span[3]+span[2]:span[4]+span[2]]))
 # A donor-labelled edge may be admitted by a longer literal context even when
 # the donor-only run fails eligibility. Keep that admission distinct.
 contextual=(bycat['forced_donor']-fe)
 category_graphs={k:projected_graph(v,coords) for k,v in bycat.items() if v}
 cumulative=[];active=set(fe);previous={k:forced[k] for k in ['R','J','M','largest']}
 for name,extra in [('context_admitted_donor',contextual),('cross_donor_same_book_coordinate',bycat['cross_donor_same_book_coordinate']),('cross_column_periodicity',bycat['cross_column_periodicity']),('other_literal',bycat['other_literal'])]:
  active.update(extra);c=projected_graph(active,coords)
  cumulative.append(dict(added=name,edges=len(extra),graph=c,delta={k:c[k]-previous[k] for k in ['R','J','M']}));previous=c
 assert all(previous[k]==full[k] for k in ['R','J','M','largest'])
 classes=[]
 for cc in full['classes']:
  positions=set(cc);edges={e for e in le if e[0] in positions};cats={k:len(v&edges) for k,v in bycat.items() if v&edges}
  fparts=collections.defaultdict(list)
  for p in cc:
   f=next((k for k,c in enumerate(forced['classes']) if p in c),None)
   fparts[('forced',f) if f is not None else ('singleton',p)].append(p)
  classes.append(dict(positions=cc,size=len(cc),categories=cats,forced_parts=len(fparts),joins_required=len(fparts)-1,forced_part_sizes=sorted(map(len,fparts.values())),context_admitted_donor_edges=len(edges&contextual)))
 return dict(s=s,full={k:v for k,v in full.items() if k!='classes'},forced={k:v for k,v in forced.items() if k!='classes'},nominal=nominal,loss=loss,delta={k:full[k]-forced[k] for k in ['R','J','M']},category_graphs=category_graphs,cumulative=cumulative,edge_counts={k:len(v) for k,v in bycat.items()},context_admitted_donor_edges=len(contextual),classes=classes,witnesses=witness,unresolved=0)

SCHEMAS={
 'FILTER':['law','stratum','population','n','known','unknown','A0','A0_hi','A3','A3_hi'],
 'PATTERN':['pattern','count'],
 'RATIO':['law','stratum','event','comparison','numerator','denominator'],
 'DONOR':['law','stratum','s','n','above5_classes','above5_sources','full_R','full_J','full_M','forced_R','forced_J','forced_M','cross_donor_edges','periodic_edges','other_edges','unresolved']}

def table_rows(kind,summary):
 out=[]
 if kind=='FILTER':
  for key,v in sorted(summary['groups'].items()):
   law,stratum,pop=key.split('/');out.append([law,stratum,pop]+[v[k] for k in ['n','known','unknown','A0']]+[v['A0']+v['unknown'],v['A3'],v['A3']+v['unknown']])
 elif kind=='PATTERN':out=[[k,v] for k,v in sorted(summary['patterns'].items())]
 elif kind=='RATIO':
  for key,r in sorted(summary['ratios'].items()):
   law,scope=key.split('/')
   for ev,values in sorted(r.items()):
    for name,v in sorted(values.items()):out.append([law,scope,ev,name]+(v if v else ['NA','NA']))
 elif kind=='DONOR':
  for key,v in sorted(summary.items()):
   law,scope,s=key.split('/');out.append([law,scope,s]+[v[k] for k in ['n','above5_classes','above5_sources','full_R','full_J','full_M','forced_R','forced_J','forced_M','cross_donor_edges','periodic_edges','other_edges','unresolved']])
 return out

def render(kind,values):return '|'+ '|'.join(SCHEMAS[kind])+'|\n|'+'|'.join(['---']*len(SCHEMAS[kind]))+'|\n'+''.join('|'+ '|'.join(map(str,r))+'|\n' for r in table_rows(kind,values))

def parse_table(kind,text):
 lines=text.splitlines();assert lines[0]=='|'+'|'.join(SCHEMAS[kind])+'|';assert lines[1]=='|'+'|'.join(['---']*len(SCHEMAS[kind]))+'|'
 parsed=[line.strip('|').split('|') for line in lines[2:]];assert all(len(r)==len(SCHEMAS[kind]) for r in parsed)
 return parsed

def validate_render(kind,text,values):
 assert parse_table(kind,text)==[[str(x) for x in r] for r in table_rows(kind,values)]
 return True

def donor_aggregate(records):
 groups={}
 for r in records:
  for scope in ['all',r['language'],'book'+str(r['book'])]:
   for a in r['attribution']:
    key='/'.join([r['law'],scope,str(a['s'])]);g=groups.setdefault(key,collections.Counter());g['n']+=1
    large=[c for c in a['classes'] if c['size']>5];g['above5_classes']+=len(large);g['above5_sources']+=bool(large)
    for graph in ['full','forced']:
     for k in ['R','J','M']:g[graph+'_'+k]+=a[graph][k]
    for k,v in a['loss'].items():g[k]+=v
    for k,v in a['nominal'].items():g['nominal_'+k]+=v
    for k,v in a['delta'].items():g['delta_'+k]+=v
    for step in a['cumulative']:
     for k,v in step['delta'].items():g['step_'+step['added']+'_'+k]+=v
    for cat in ['forced_donor','cross_donor_same_book_coordinate','cross_column_periodicity','other_literal']:g['edge_'+cat]+=a['edge_counts'].get(cat,0)
    g['cross_donor_edges']+=a['edge_counts'].get('cross_donor_same_book_coordinate',0);g['periodic_edges']+=a['edge_counts'].get('cross_column_periodicity',0);g['other_edges']+=a['edge_counts'].get('other_literal',0);g['unresolved']+=a['unresolved']
    g['context_admitted_donor_edges']+=a['context_admitted_donor_edges']
    for c in large:
     g['large_joins_required']+=c['joins_required'];g['large_context_donor']+=bool(c['context_admitted_donor_edges'])
     g['large_categories:'+'+'.join(sorted(c['categories']))]+=1
     for cat in c['categories']:g['large_has_'+cat]+=1
 return {k:dict(v) for k,v in groups.items()}

def finalizer(control,summary,donors):
 return dict(label=label(dict(failed=not control['pass'],late=control.get('late',False),incomplete=bool(summary['missing']) or not donors,weak=control.get('weak',False),slow=control.get('slow',False))),control_order='BEFORE_CENSUS' if not control.get('late') else 'LATE',family_credit=0,key_bits=0,gate_credit=0)
