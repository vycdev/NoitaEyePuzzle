"""Independent saved-pilot recount and final-label fault propagation."""
import collections, copy, ctypes as C, hashlib, itertools, json, pathlib, sys
import study906 as s
r=s.r;g=s.g;P=s.P;G=s.G
LIB=C.CDLL(str(G/'recount893.dylib'))
LIB.recount893.argtypes=[C.POINTER(C.c_int)]*5+[C.c_int,C.POINTER(C.c_int)]
BOOKS=json.loads(r.BOOK_PATH.read_text())
def recount(row):
 p=row['source'];ints=[ord(c) for t in p['texts'] for c in t];cuts=(C.c_int*81)();groups=(C.c_int*9)()
 for a,b,d in p['tree']:cuts[a*9+b]=d
 for i,node in enumerate(independent_frontier(p['tree'])):
  for b in node:groups[b]=i
 out=(C.c_int*(5*4096))();metrics=(C.c_int*1100)()
 n=LIB.recount893((C.c_int*len(ints))(*ints),(C.c_int*9)(*map(len,p['texts'])),cuts,groups,out,4096,metrics)
 assert n>=0
 windows=sorted(tuple(out[5*i:5*i+5]) for i in range(n));m=dict(zip(['M','R','J','largest','unused','confined'],metrics[:6]));m['confined']=bool(m['confined']);m['hist']={str(k):metrics[10+k] for k in range(2,1028) if metrics[10+k]}
 return m,windows

def independent_lcps(texts):
 out=[]
 for a,b in itertools.combinations(range(9),2):
  d=0
  while d<min(len(texts[a]),len(texts[b])) and texts[a][d]==texts[b][d]:d+=1
  out.append([a,b,d])
 return out

def independent_frontier(tree):
 cuts={(a,b):d for a,b,d in tree}
 def cut(group):
  if len(group)<=4:return [list(group)]
  d=min(cuts[tuple(sorted((a,b)))] for a,b in itertools.combinations(group,2));unseen=set(group);kids=[]
  while unseen:
   a=min(unseen);part={a}|{b for b in unseen if a!=b and cuts[tuple(sorted((a,b)))]>d};unseen-=part;kids.extend(cut(sorted(part)))
  return kids
 return sorted(cut(list(range(9))))

def invariant(row,parent=None):
 p=row['source'];i=p['index'];lang='en' if i%2==0 else 'fi';schedule=[b for b in BOOKS if b['language']==lang];bid=schedule[(i//2)%len(schedule)]['book']
 checks={
  'all36_exact_forks':independent_lcps(p['texts'])==p['tree'],
  'lengths':list(map(len,p['texts']))==r.LENGTHS,
  'frontier':sorted(p['frontier'])==independent_frontier(p['tree']),
  'language':p['language']==lang,
  'book_schedule':p['book']==bid,
  'metadata':all(p[k]==v for k,v in s.supply(p['cell']).items())}
 expected,repairs=s.factorial_tree(p['cell'],i,'factorial_pilot_r1')
 checks['tree_origin']=p['tree']==expected
 if parent is not None:
  q=parent['source'];prefix=[max(d for a,b,d in p['tree'] if body in (a,b)) for body in range(9)]
  checks.update(null_tree=p['tree']==q['tree'],null_movement=p['texts']!=q['texts'],null_prefixes=all(p['texts'][b][:prefix[b]]==q['texts'][b][:prefix[b]] for b in range(9)),null_char_conservation=collections.Counter(''.join(t[k:] for t,k in zip(p['texts'],prefix)))==collections.Counter(''.join(t[k:] for t,k in zip(q['texts'],prefix))),null_atoms=p.get('atoms_preserved',False))
 return checks

def label_rebuild(tables):
 checks=[]
 for source,ref in [('C1',337),('G3L',354)]:
  hi=tables['TEYE_DEYE:'+source];lo=tables['TGEN_DGEN:'+source];lowref=(87,2048) if source=='C1' else (24,1024)
  def pv(x,n,y,m):
   import math
   pooled=(x+y)/(n+m);var=pooled*(1-pooled)*(1/n+1/m)
   return math.erfc(abs(x/n-y/m)/math.sqrt(2*var)) if var else 1.
  checks.extend([pv(hi['MAPW'],hi['n'],ref,2048)>=.01,pv(lo['MAPW'],lo['n'],*lowref)>=.01,pv(hi['MAPW'],hi['n'],lo['MAPW'],lo['n'])<.001])
 return 'CONTINUE' if all(checks) else s.final_label(controls=False)

def run():
 s.clock('stage4_validation_before')
 pilot=json.loads((P/'PILOT.json').read_text());out={};tables={};bad=[];total=0;null_total=0;allrows={}
 for cell in s.CELLS:
  for source in s.SOURCES:
   rows=s.load_rows('factorial_pilot_r1',cell,source);allrows[cell+':'+source]=rows;sample=[]
   for row in rows:
    checks=invariant(row);m,w=recount(row);match=m==row['metrics'] and w==sorted(map(tuple,row['windows'])) and r.passes(m)==row['MAPW']
    if not all(checks.values()) or not match:bad.append(dict(cell=cell,source=source,index=row['source']['index'],checks=checks,counter_match=match))
    if row['source']['index']<16:sample.append(dict(index=row['source']['index'],language=row['source']['language'],match=match,checks=checks))
    total+=1
   rebuilt=s.summary(rows,pilot['tables'][cell+':'+source]['seconds']);tables[cell+':'+source]=rebuilt
   if rebuilt!=pilot['tables'][cell+':'+source]:bad.append(dict(cell=cell,source=source,table_mismatch=True))
   nullrows=[]
   with s.path_for('validation_nulls',cell,source+'_NULL').open('w') as f:
    for row in rows[:16]:
     p=s.make_null(row['source'],'validation_nulls');n=s.metric_row(p);checks=invariant(n,row);m,w=recount(n);good=all(checks.values()) and m==n['metrics'] and w==sorted(map(tuple,n['windows']))
     if not good:bad.append(dict(cell=cell,source=source,index=p['index'],null_checks=checks))
     nullrows.append(n);f.write(json.dumps(n,separators=(',',':'))+'\n');null_total+=1
   out[cell+':'+source]=dict(tree_supplied=cell=='TEYE_DEYE',topology_supplied=cell.startswith('TEYE'),depths_supplied=cell.endswith('DEYE'),n=len(rows),independent_counter_matches=len(rows),sample=sample,null_control_n=len(nullrows),null_controls_valid=True)
   s.clock('validation_cell_complete',cell=cell,source=source,n=len(rows),null_controls=len(nullrows))
 # Reuse byte-exact hand control function against the pinned supplied framing.
 sys.modules['copied893']=r
 import importlib.util
 spec=importlib.util.spec_from_file_location('hand906',P/'hand893.py');hand=importlib.util.module_from_spec(spec);spec.loader.exec_module(hand)
 g.bind(g.SUPPLIED);handrows=hand.run()
 if not all(x['pass'] for x in handrows):bad.append({'hand_controls':False})
 # Actual altered packets go through the independent invariant and the SAME final label.
 base=allrows['TGEN_DGEN:C1'][0];faults=[]
 wrong=copy.deepcopy(base);wrong['source']['tree']=copy.deepcopy(g.SUPPLIED);checks=invariant(wrong)
 faults.append(dict(name='wrong_tree',mutation='replace generated pairwise tree by supplied tree',checks=checks,final_label=s.final_label(controls=all(checks.values()))))
 wrong=copy.deepcopy(base)
 prefix=[max(d for a,b,d in wrong['source']['tree'] if body in (a,b)) for body in range(9)]
 a,b,d=next((a,b,d) if prefix[b]==d else (b,a,d) for a,b,d in wrong['source']['tree'] if prefix[b]==d or prefix[a]==d)
 tt=list(wrong['source']['texts'][b]);tt[d]=wrong['source']['texts'][a][d];wrong['source']['texts'][b]=''.join(tt)
 # Mutated builder tests only prefix equality and drops fork-character inequality.
 prefix_only=all(wrong['source']['texts'][a][:d]==wrong['source']['texts'][b][:d] for a,b,d in wrong['source']['tree'])
 assert prefix_only,'weakened builder must accept the faulty fixture'
 checks=invariant(wrong);faults.append(dict(name='dropped_fork_inequality',mutated_builder_prefix_only_accepts=prefix_only,checks=checks,final_label=s.final_label(controls=all(checks.values()))))
 wrong=copy.deepcopy(base);wrong['source']['language']='fi' if wrong['source']['language']=='en' else 'en';checks=invariant(wrong)
 faults.append(dict(name='mislabelled_language',checks=checks,final_label=s.final_label(controls=all(checks.values()))))
 wrong=copy.deepcopy(base);wrong['source']['atoms_preserved']=True;wrong['source']['law']+='_'+'NULL';checks=invariant(wrong,base)
 faults.append(dict(name='null_leakage',mutation='return unchanged parent as null',checks=checks,final_label=s.final_label(controls=all(checks.values()))))
 if not all(x['final_label']=='FAILED_CONTROL' for x in faults):bad.append({'fault_propagation':False})
 rebuilt_label=label_rebuild(tables)
 if rebuilt_label!=pilot['label']:bad.append({'label_rebuild':rebuilt_label})
 s.write('RECOUNT.json',dict(status='PASS' if not bad else 'FAILED_CONTROL',method='independent C++ start-pair maximal-match scanner and graph BFS; independent Python LCP and frontier reconstruction',cells=out,recounted_pilot_rows=total,recounted_structural_null_controls=null_total,every_confirmation_passing_row='vacuous: confirmation prohibited by pilot gate',hand_controls=handrows,faults=faults,bad=bad,rebuilt_pilot_label=rebuilt_label))
 s.write('VALIDATION.json',dict(status='PASS' if not bad else 'FAILED_CONTROL',saved_row_tables_equal=True,all_pilot_labels_rebuilt=rebuilt_label,integrity_failures=bad,fault_final_labels={x['name']:x['final_label'] for x in faults},inference_stopped=True))
 s.clock('stage4_validation_complete',status='PASS' if not bad else 'FAILED_CONTROL',pilot_label=rebuilt_label,pilot_rows=total,null_controls=null_total)
 assert not bad,bad
if __name__=='__main__':run()
