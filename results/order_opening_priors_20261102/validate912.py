"""Separate graph recount, complete saved-row reconstruction and provenance."""
import order912 as s
import arms912 as a
import collections,copy,ctypes as C,itertools,json,math,pathlib,random
from scipy.stats import fisher_exact
P=s.P;G=s.G;g=a.g;r=a.r
LIB=C.CDLL(str(G/'recount893.dylib'))
LIB.recount893.argtypes=[C.POINTER(C.c_int)]*5+[C.c_int,C.POINTER(C.c_int)]

def independent_clades(tree):
 d={(a,b):v for a,b,v in tree};cc={};dd={}
 def rec(group):
  if len(group)<2:return
  depth=min(d[tuple(sorted((a,b)))] for a,b in itertools.combinations(group,2));parts=[];remaining=set(group)
  while remaining:
   a=min(remaining);part={a}|{b for b in remaining if b!=a and d[tuple(sorted((a,b)))]>depth};remaining-=part;parts.append(tuple(sorted(part)))
  cc[tuple(group)]=parts;dd[tuple(group)]=depth
  for part in parts:rec(part)
 rec(tuple(range(9)));return cc,dd

def independent_frontier(tree):
 cc,_=independent_clades(tree);out=[]
 def rec(group):
  if len(group)<=4:out.append(list(group))
  else:
   for child in cc[group]:rec(child)
 rec(tuple(range(9)));return sorted(out)

def lcps(texts):
 out=[]
 for a,b in itertools.combinations(range(9),2):
  n=0
  while n<min(len(texts[a]),len(texts[b])) and texts[a][n]==texts[b][n]:n+=1
  out.append([a,b,n])
 return out

def metric(row):
 p=row['source'];ints=[ord(c) for text in p['texts'] for c in text];cuts=(C.c_int*81)();groups=(C.c_int*9)()
 for aa,bb,d in p['tree']:cuts[aa*9+bb]=d
 for i,group in enumerate(independent_frontier(p['tree'])):
  for b in group:groups[b]=i
 out=(C.c_int*(5*4096))();mm=(C.c_int*1100)();n=LIB.recount893((C.c_int*len(ints))(*ints),(C.c_int*9)(*map(len,p['texts'])),cuts,groups,out,4096,mm);assert n>=0
 m=dict(zip(['M','R','J','largest','unused','confined'],mm[:6]));m['confined']=bool(m['confined']);m['hist']={str(k):mm[10+k] for k in range(2,1028) if mm[10+k]}
 w=sorted(tuple(out[5*i:5*i+5]) for i in range(n));return m,w

def decision(prices,arms,controls=True):
 tables=arms['tables'];best=prices['cheapest'];tests={}
 if any(v['MAPW']>2 for k,v in tables.items() if k.startswith('A:') and k.endswith('_NULL')):return dict(label='FAILED_CONTROL')
 for source in ['C1','G3L']:
  x=tables['A:'+source];y=arms['baseline'][source];p=float(fisher_exact([[x['MAPW'],x['n']-x['MAPW']],[y['MAPW'],y['n']-y['MAPW']]],alternative='greater').pvalue)
  tests[source]=dict(p_one_sided_Fisher=p,A=x['MAPW'],A_n=x['n'],baseline=y['MAPW'],baseline_n=y['n'],beats=p<.01 and x['share']>y['share'])
 n=sum(x['beats'] for x in tests.values())
 if best['total_bits']<=12 and n==2:label='ORDER_CHEAP'
 elif best['total_bits']<=12 and n==1:label='ORDER_CHEAP_SCOPED'
 elif all(v['total_bits'] is None or v['total_bits']>=20 for v in prices['rows']):label='ORDER_DEAR'
 else:label='ORDER_PRICED'
 return dict(label=label if controls else 'FAILED_CONTROL',diagnostic_label_without_failed_controls=label,statistical_controls_pass=controls,cheapest_total_bits=best['total_bits'],tests=tests,arm_B_report_only=True)

def run():
 s.clock('stage4_recount_before');arms=a.load('ARMS.json');pilot=a.load('PILOT.json');prices=a.load('PRICES.json');best=prices['cheapest'];books=r.Books().books;bad=[];cells={};total=integrity=passing=0;pools={}
 for stage,arm,n in [('912|pilot','A',256),('912|main','A',1024),('912|main','B',1024)]:
  pool=[json.loads(line) for line in (G/stage/('trees_'+arm+'.jsonl')).open()];assert len(pool)==n
  for row in pool:
   tree=row['tree'];cc,dd=independent_clades(tree);key=tuple(sorted(sum(1<<b for b in node) for node in cc));assert key==tuple(row['key'])
   if arm=='A':assert key==s.EYE
   rng=random.Random(row['seed'])
   if arm=='B':kk,oo=s.draw_topology(best['law'],s.ORDERS[best['order']],rng);assert tuple(kk)==key and list(oo)==row['draft_order']
   assert s.topology_tree(key,rng)==tree
   assert all(0<=d<=min(s.LENGTHS[b] for b in node)-2 for node,d in dd.items())
  pools[stage,arm]=pool
 for stage,arm,source,expected in [(stage,arm,source,expected) for stage,arm,n in [('912|baseline','TGEN_DGEN',512),('912|pilot','A',256),('912|main','A',1024),('912|main','B',1024),('912|main_null','A',1024),('912|main_null','B',1024)] for source in (['C1_NULL','G3L_NULL'] if stage.endswith('_null') else ['C1','G3L']) for expected in [arms['baseline'][source] if arm=='TGEN_DGEN' else pilot['tables'][source] if stage.endswith('pilot') else arms['tables'][arm+':'+source]]]:
  rows=a.pipeline.load_rows(stage,arm,source);parents=a.pipeline.load_rows('912|main',arm,source.removesuffix('_NULL')) if stage.endswith('_null') else None;checked=[]
  for i,row in enumerate(rows):
   p=row['source'];lang='en' if i%2==0 else 'fi';schedule=[b for b in books if b['language']==lang];bid=schedule[(i//2)%len(schedule)]['book'];integrity+=1
   tree=a.pipeline.factorial_tree('TGEN_DGEN',i,stage)[0] if arm=='TGEN_DGEN' else pools[stage.removesuffix('_null'),arm][i]['tree']
   checks=dict(lengths=list(map(len,p['texts']))==s.LENGTHS,exact36=lcps(p['texts'])==p['tree'],frontier=sorted(p['frontier'])==independent_frontier(p['tree']),tree_origin=p['tree']==tree,threshold=p['threshold']==4,language=p['language']==lang,book=p['book']==bid)
   if parents:
    q=parents[i]['source'];prefix=[max(d for aa,bb,d in tree if b in (aa,bb)) for b in range(9)]
    checks.update(null_moves=p['texts']!=q['texts'],null_prefixes=all(t[:k]==u[:k] for t,u,k in zip(p['texts'],q['texts'],prefix)),null_conservation=collections.Counter(''.join(t[k:] for t,k in zip(p['texts'],prefix)))==collections.Counter(''.join(t[k:] for t,k in zip(q['texts'],prefix))),atoms_preserved=p.get('atoms_preserved',False))
   if not all(checks.values()):bad.append(dict(stage=stage,arm=arm,source=source,index=i,checks=checks))
   if i<16 or stage=='912|main' and arm=='A' and row['MAPW']:
    mm,ww=metric(row);okay=mm==row['metrics'] and ww==sorted(map(tuple,row['windows'])) and r.passes(mm)==row['MAPW'];total+=1;passing+=stage=='912|main' and arm=='A' and row['MAPW'];checked.append(i)
    if not okay:bad.append(dict(stage=stage,arm=arm,source=source,index=i,recount=False))
  rebuilt=a.pipeline.summary(rows,expected['seconds']);assert rebuilt==expected,(stage,arm,source,'summary differs')
  cells[stage+':'+arm+':'+source]=dict(n=len(rows),recount_n=len(checked),indices=checked,pooled_MAPW=rebuilt['MAPW'],languages=rebuilt['languages']);s.clock('stage4_cell_complete',stage_name=stage,arm=arm,source=source,integrity_rows=integrity,recounts=total)
 controls=a.load('CONTROLS.json');good=not bad and controls['status']=='PASS';dec=decision(prices,arms,good)
 faults=[]
 for f in controls['faults']:
  dd=decision(prices,arms,controls=not f['caught']);assert dd['label']=='FAILED_CONTROL';faults.append(dict(name=f['name'],final_label=dd['label']))
 s.write('DECISION.json',dec);s.write('RECOUNT.json',dict(status='PASS' if not bad else 'FAILED_CONTROL',integrity_rows=integrity,independent_Cpp_recounts=total,every_A_main_pass_row_recounted=passing,tree_seed_replays=sum(len(x) for x in pools.values()),cells=cells,saved_tables_equal=True,step_label_rebuilt=dec['label'],faults=faults,bad=bad))
 s.clock('stage4_recount_complete',label=dec['label'],integrity_rows=integrity,recounts=total,passing_A_rows=passing);assert not bad
if __name__=='__main__':run()
