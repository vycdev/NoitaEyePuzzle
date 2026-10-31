"""Frozen serialized-row consumers, used for rehearsal and actual delivery."""
import itertools,json,statistics
from fractions import Fraction
from runtime749 import *
CELLS=[('EYE',11,4,2,1,6),('D1',11,3,2,1,3),('D2',11,3,2,2,3),('A4S4',11,4,2,4,3),('M3S4',11,3,3,4,3),('D3',11,3,2,3,3),('N13',13,3,3,4,6)]
ROW_ORDER=[f'{name}:{i}' for name,N,A,m,s,n in CELLS for i in range(n)]
def split(flat,lengths):
 out=[];at=0
 for n in lengths:out.append(list(flat[at:at+n]));at+=n
 assert at==len(flat);return out

def grade_text(truth,other,A,lengths):
 assert len(truth)==len(other)==sum(lengths)
 perms=list(itertools.permutations(range(A)))
 pm=max(perms,key=lambda p:sum(x==p[y] for x,y in zip(truth,other)))
 aligned=[pm[y] for y in other];cells=[];at=0;keep=[]
 for b,n in enumerate(lengths):
  for t in range(n):
   if t:keep.append(at+t)
   if truth[at+t]!=aligned[at+t]:cells.append([b,t])
  at+=n
 c=sum(x==y for x,y in zip(truth,aligned));cr=max(sum(truth[i]==p[other[i]] for i in keep) for p in perms)
 period=[];period_root=[]
 for a,b in itertools.combinations(range(A),2):
  expected=[];at=0
  for n in lengths:
   for t in range(n):
    x=truth[at+t];expected.append((b if x==a else a if x==b else x) if t%2 else x)
   at+=n
  if aligned==expected:period.append([a,b])
  if all(aligned[i]==expected[i] for i in keep):period_root.append([a,b])
 return dict(correct=c,total=len(truth),G=str(Fraction(c,len(truth))),root_removed=9,root_correct=cr,root_total=len(keep),G_r=str(Fraction(cr,len(keep))),useful=gate(cr,len(keep)),plain_useful=gate(c,len(truth)),changed=len(cells),changed_cells=cells,period_two_pairs=period,period_two_up_to_root=period_root,alignment=list(pm))

def accept_stamp(v,total):
 assert 0<=v['replay_done']<=v['found_seconds']<=total

def cap_state(out):
 return 'COMPLETE' if out['complete'] else 'UNKNOWN'

def reduce_layers(out,wholecpu):
 layers=out.get('layers',{});s=sum(v['cpu'] for v in layers.values());assert s<=wholecpu+0.2,(s,wholecpu)
 return dict(layers=layers,unresolved_cpu=max(0,wholecpu-s))

def validate_rows(rows):
 ids=[r['id'] for r in rows];assert len(ids)==len(set(ids));assert ids==[x for x in ROW_ORDER if x in ids]
 for r in rows:
  if r['status'] in ['NOT_RUN','NOT_BUILT']:assert r.get('first_class') is None;continue
  assert r['classes']>=0 and r['L']==sum(r['lengths'])
  assert (r['first_class'] is None)==(r['classes']==0)
  assert r['status'] in ['COMPLETE','UNKNOWN','CAPPED_BY_ENCODING']
  if r.get('grade'):
   g=r['grade'];assert g['total']==r['L'];assert g['root_total']==r['L']-9
   assert g['useful']==gate(g['root_correct'],g['root_total']);assert g['G']==str(Fraction(g['correct'],g['total']));assert g['G_r']==str(Fraction(g['root_correct'],g['root_total']))
 return True

def labels(rows,ledger):
 # All real finalization reads this sealed ledger from disk. No fixture fallback.
 assert ledger['sealed'] and ledger['status'] in ['DONE','FAILED_CONTROL']
 validate_rows(rows)
 if ledger['status']=='FAILED_CONTROL':return dict(shape='FAILED_CONTROL',ladder='FAILED_CONTROL',weight=0)
 def counts(name):
  rs=[r for r in rows if r['cell']==name];ran=sum(r['status']!='NOT_RUN' for r in rs);legal=sum(r.get('first_class') is not None for r in rs);good=sum(bool(r.get('grade',{}).get('useful')) for r in rs);return rs,ran,legal,good
 e,ran,legal,good=counts('EYE')
 if ran<4:shape='INCOMPLETE'
 elif any(r['status']=='NOT_BUILT' for r in e):shape='NOT_BUILT'
 elif good>=5:shape='EYE_USEFUL'
 elif legal>=5 and good<=1:shape='EYE_AMBIGUOUS'
 elif legal<=1:shape='EYE_CAPPED'
 else:shape='MIXED'
 n,ran,legal,good=counts('N13')
 if ran==0:ladder='NOT_RUN'
 elif good>=5:ladder='N13_USEFUL'
 elif legal<=1:ladder='N13_CAPPED'
 else:ladder='MIXED'
 return dict(shape=shape,ladder=ladder,weight=0)

def finalize(rows_path,ledger_path):return labels(json.loads(Path(rows_path).read_text()),json.loads(Path(ledger_path).read_text()))
def median(xs):
 xs=[x for x in xs if x is not None];return statistics.median(xs) if xs else None

def table(rows):
 validate_rows(rows);out=[]
 for cell,*_ in CELLS:
  rs=[r for r in rows if r['cell']==cell];run=[r for r in rs if r['status'] not in ['NOT_RUN','NOT_BUILT']];exact=[r for r in run if r['status']=='COMPLETE']
  out.append(dict(cell=cell,packets=len(run),scheduled=len(rs),L=sorted(set(r['L'] for r in rs if 'L' in r)),first_wall=median([r.get('first_class') for r in run]),first_cpu=median([r.get('first_class_cpu') for r in run]),first_range=[min([r['first_class'] for r in run if r.get('first_class') is not None],default=None),max([r['first_class'] for r in run if r.get('first_class') is not None],default=None)],useful=sum(bool(r.get('grade',{}).get('useful')) for r in run),legal=sum(r.get('first_class') is not None for r in run),classes=median([r['classes'] for r in exact]),observed_classes=median([r['classes'] for r in run]),capped=sum(r['status']!='COMPLETE' for r in run),complete=len(exact),cnf_cpu=median([r.get('layers',{}).get('cnf_translation',{}).get('cpu') for r in run]),solve_cpu=median([r.get('layers',{}).get('solving',{}).get('cpu') for r in run])))
 return out

def render(rows,ledger):
 t=table(rows);lab=labels(rows,ledger)
 s='|Cell|Ran/scheduled|L|Median first wall / CPU s|Useful|Complete median classes|Capped|\n|---|---:|---|---:|---:|---:|---:|\n'
 def f(x):return '—' if x is None else f'{x:.3f}'
 for r in t:s+=f"|{r['cell']}|{r['packets']}/{r['scheduled']}|{r['L']}|{f(r['first_wall'])} / {f(r['first_cpu'])}|{r['useful']}|{f(r['classes'])}|{r['capped']}|\n"
 return s+f"\nLabels: {lab['shape']}; {lab['ladder']}. Weight 0.\n"
