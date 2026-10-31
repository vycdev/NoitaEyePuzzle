"""Frozen serialized consumers. No oracle row enters any verdict."""
import json,statistics
from pathlib import Path
from fractions import Fraction
from runtime749 import gate
from consumers749 import grade_text
METHOD_LABELS=['FAILED_CONTROL','INCOMPLETE','NOT_BUILT','METHOD_EYE_USEFUL','METHOD_EYE_AMBIGUOUS','METHOD_REACHES','GAIN_ONLY','NO_METHOD_GAIN']
UNICITY_LABELS=['UNMEASURED','A4_IDENTIFIABLE','A4_AMBIGUOUS','UNCLEAR']
CELLS=[(7,3,1),(7,4,1),(7,5,1),(9,3,2),(9,4,2),(9,5,2)]
CELL_ORDER=[f'N{n}A{a}' for n,a,m in CELLS]
FRESH_ORDER=list(range(753500000,753500006))
METHOD_ORDER=['M1','M5','M2','M3','M4']
def med(x):
 x=[v for v in x if v is not None];return statistics.median(x) if x else None

def validate_rows(rows,fresh=False):
 ids=[r['tag'] for r in rows];assert len(ids)==len(set(ids))
 if fresh:assert ids==FRESH_ORDER
 for r in rows:
  assert r['status'] in ['COMPLETE','UNKNOWN','CAPPED_BY_ENCODING','NOT_RUN','NOT_BUILT']
  if r['status'] in ['NOT_RUN','NOT_BUILT']:assert r.get('first_class') is None;continue
  assert r['L']==sum(r['lengths']);assert (r['first_class'] is None)==(r['classes']==0)
  assert r['complete']==(r['status']=='COMPLETE')
  if r.get('grade'):
   g=r['grade'];assert g['total']==r['L'] and g['root_total']==r['L']-9
   assert g['G']==str(Fraction(g['correct'],g['total'])) and g['G_r']==str(Fraction(g['root_correct'],g['root_total']))
   assert g['useful']==gate(g['root_correct'],g['root_total']);assert r['graded_after_seal']
 return True

def unicity(rows):
 rs=[r for r in rows if r['cell']=='N9A4' and r.get('complete')]
 if len(rs)<3:return 'UNMEASURED'
 c=med([r['classes'] for r in rs]);good=sum(bool(r.get('grade',{}).get('useful')) for r in rs)
 if c<=5 and 3*good>=2*len(rs):return 'A4_IDENTIFIABLE'
 if c>50:return 'A4_AMBIGUOUS'
 return 'UNCLEAR'

def labels(fresh,ledger):
 assert ledger['sealed'];assert ledger['status'] in ['DONE','FAILED_CONTROL'];validate_rows(fresh,True)
 repairs=ledger['repairs'];bad=ledger['status']=='FAILED_CONTROL' or repairs['logic']>2 or repairs['no_value']>2 or repairs['formatting']>3 or repairs['legal_excluded_production']>0
 if bad:return 'FAILED_CONTROL'
 ran=sum(r['status'] not in ['NOT_RUN','NOT_BUILT'] for r in fresh)
 if ran<4:return 'INCOMPLETE'
 built=[m for m in ledger['methods'] if m['bench']=='PASS']
 if not built:return 'NOT_BUILT'
 legal=sum(r.get('first_class') is not None for r in fresh);useful=sum(bool(r.get('grade',{}).get('useful')) for r in fresh)
 if useful>=5:return 'METHOD_EYE_USEFUL'
 if legal>=5 and useful<=1:return 'METHOD_EYE_AMBIGUOUS'
 if legal>=2:return 'METHOD_REACHES'
 if any((m.get('gain_complete_n9') or 0)>=5 and m.get('paired_complete_n9',0)>=2 for m in built):return 'GAIN_ONLY'
 return 'NO_METHOD_GAIN'

def finalize(rows_path,ledger_path):
 # Required on-disk ledger: no fallback values for controls or repairs.
 return dict(method_label=labels(json.loads(Path(rows_path).read_text()),json.loads(Path(ledger_path).read_text())),weight=0)

def ratio(base,test):
 # Resource-to-first endpoint. Censoring yields intervals, never exact ratios.
 if test.get('method') in ['M5','M1_kissat404']:return dict(kind='not_comparable',lo=None,hi=None)
 bc=base.get('first_conflicts');tc=test.get('first_conflicts')
 if bc is not None and tc is not None:return dict(kind='exact',lo=bc/max(1,tc),hi=bc/max(1,tc))
 if bc is None and tc is not None:return dict(kind='lower',lo=base['conflicts']/max(1,tc),hi=None)
 if bc is not None and tc is None:return dict(kind='upper',lo=0,hi=bc/max(1,test['conflicts']))
 return dict(kind='unlocated',lo=0,hi=None)

def table(rows):
 validate_rows(rows);out=[]
 for cell in CELL_ORDER:
  rs=[r for r in rows if r['cell']==cell];run=[r for r in rs if r['status'] not in ['NOT_RUN','NOT_BUILT']];done=[r for r in run if r['complete']]
  out.append(dict(cell=cell,ran=len(run),partial=sum(bool(r.get('partially_ran')) for r in rs),scheduled=len(rs),complete=len(done),L=sorted(set(r['L'] for r in rs)),median_classes=med([r['classes'] for r in done]),median_first_conflicts=med([r['first_conflicts'] for r in run]),median_first_cpu=med([r['first_class_cpu'] for r in run]),median_exhaustion_conflicts=med([r['conflicts'] for r in done]),first_events=sum(r['first_class'] is not None for r in run),useful=sum(bool(r.get('grade',{}).get('useful')) for r in run)))
 return out

def render(stage1,fresh,ledger):
 t=table(stage1);s='|Cell|Ran|Complete|L|Median complete classes|Median first conflicts|First events|\n|---|---:|---:|---|---:|---:|---:|\n'
 for r in t:s+=f"|{r['cell']}|{r['ran']}/{r['scheduled']}|{r['complete']}|{r['L']}|{r['median_classes']}|{r['median_first_conflicts']}|{r['first_events']}|\n"
 s+='\nUnicity: '+unicity(stage1)+'\n\n|Fresh packet|Status|CPU|Conflicts|Classes|G|G_r|Changed|\n|---|---|---:|---:|---:|---|---|---:|\n'
 validate_rows(fresh,True)
 for r in fresh:
  g=r.get('grade',{});s+=f"|{r['tag']}|{r['status']}|{r.get('cpu')}|{r.get('conflicts')}|{r.get('classes')}|{g.get('G','—')}|{g.get('G_r','—')}|{g.get('changed','—')}|\n"
 return s+'\nMethod label: '+labels(fresh,ledger)+'. Weight 0.\n'
