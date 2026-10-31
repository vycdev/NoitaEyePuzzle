"""Frozen serialized-row auditor, finalizer, renderer and label fixtures."""
import json,statistics,copy,hashlib
from pathlib import Path
METHODS=['cadical195','kissat404','maplechrono','lingeling','cpsat','M6']
TAGS=list(range(753500000,753500006));LADDER=[749200100,749200101,753100300,753100301]
LABELS=['FAILED_CONTROL','INCOMPLETE','METHOD_EYE_USEFUL','METHOD_EYE_AMBIGUOUS','METHOD_REACHES','GAIN_ONLY','NO_METHOD_GAIN']
def validate(rows,ledger):
 assert ledger['sealed'] and ledger['status'] in ['DONE','FAILED_CONTROL']
 assert ledger['answers_opened_after_seal'] and ledger['physical_required'] and ledger['caps_unknown'] and ledger['stalls_excluded'] and ledger['root_alignment_required'] and ledger['conflicts_descriptive']
 ids=[(r['method'],r['tag']) for r in rows];assert len(ids)==len(set(ids));assert ids==[(m,t) for t in TAGS for m in METHODS if (m,t) in ids]
 for r in rows:
  assert r['status'] in ['COMPLETE','REACHED','UNKNOWN','NOT_RUN','FAILED_CONTROL']
  if r['status']=='NOT_RUN':assert r.get('classes') is None and r.get('first_class') is None;continue
  if r['status']=='UNKNOWN':assert not r.get('complete')
  if r.get('killed'):assert r['status']=='UNKNOWN' and not r.get('complete')
  if r.get('startup_stall'):assert r.get('charged_cap',0)==0
  if r.get('first_class') is not None:
   assert r['classes']>=1 and r['physical_replay'] and r['graded_after_seal'];g=r['grade'];assert g['useful']==(50*g['root_correct']>=49*g['root_total'])
   assert g['alignment_rule']=='independently maximize after deleting each body root';assert g['G_r']==str(__import__('fractions').Fraction(g['root_correct'],g['root_total']))
 return True

def decide(rows,ledger):
 validate(rows,ledger);repairs=ledger['repairs']
 if ledger['status']=='FAILED_CONTROL' or repairs['logic']>2 or repairs['no_value']>2 or repairs['formatting']>3:return 'FAILED_CONTROL'
 admitted=[m for m in METHODS if m not in ledger['excluded']]
 by={m:[r for r in rows if r['method']==m] for m in admitted}
 if not admitted or any(sum(r['status']!='NOT_RUN' for r in rs)<4 for rs in by.values()):return 'INCOMPLETE'
 if any(sum(bool(r.get('grade',{}).get('useful')) for r in rs)>=5 for rs in by.values()):return 'METHOD_EYE_USEFUL'
 if any(sum(r.get('first_class') is not None for r in rs)>=5 and sum(bool(r.get('grade',{}).get('useful')) for r in rs)<=1 for rs in by.values()):return 'METHOD_EYE_AMBIGUOUS'
 if any(sum(r.get('first_class') is not None for r in rs)>=2 for rs in by.values()):return 'METHOD_REACHES'
 if any(v['n']>=2 and v['gain']>=5 for m,v in ledger['gains'].items() if m in admitted):return 'GAIN_ONLY'
 return 'NO_METHOD_GAIN'

def finalizer(rowspath,ledgerpath):
 rows=json.loads(Path(rowspath).read_text());ledger=json.loads(Path(ledgerpath).read_text());seal=Path(str(ledgerpath)+'.sha256');assert seal.read_text().strip()==hashlib.sha256(Path(ledgerpath).read_bytes()).hexdigest();return dict(method_label=decide(rows,ledger),weight=0)
def renderer(rows,ledger):
 label=decide(rows,ledger);s='|Method|Fresh started|Legal first classes|Useful first classes|\n|---|---:|---:|---:|\n'
 for m in METHODS:
  rs=[r for r in rows if r['method']==m];s+=f"|{m}|{sum(r['status']!='NOT_RUN' for r in rs)}/6|{sum(r.get('first_class') is not None for r in rs)}|{sum(bool(r.get('grade',{}).get('useful')) for r in rs)}|\n"
 return s+'\nMethod label: '+label+'. Weight 0.\n'

def fixtures(dest):
 dest.mkdir(exist_ok=True);base=dict(status='DONE',sealed=True,answers_opened_after_seal=True,physical_required=True,caps_unknown=True,stalls_excluded=True,root_alignment_required=True,conflicts_descriptive=True,repairs=dict(logic=0,no_value=0,formatting=0),excluded={},gains={})
 def r(m,t):return dict(method=m,tag=t,status='UNKNOWN',classes=0,first_class=None,complete=False)
 rows=[r(m,t) for t in TAGS for m in METHODS]
 def accept(row,useful=False):
  row.update(status='REACHED',classes=1,first_class=1,physical_replay=True,graded_after_seal=True,grade=dict(root_correct=100 if useful else 90,root_total=100,G_r='1' if useful else '9/10',useful=useful,alignment_rule='independently maximize after deleting each body root'))
 out=[]
 for label in LABELS:
  rr=copy.deepcopy(rows);ll=copy.deepcopy(base)
  if label=='FAILED_CONTROL':ll['repairs']['logic']=3
  elif label=='INCOMPLETE':
   for row in rr:
    if row['method']=='M6':row.update(status='NOT_RUN',classes=None)
  elif label=='METHOD_EYE_USEFUL':
   for row in rr:
    if row['method']=='cadical195' and row['tag']<TAGS[5]:accept(row,True)
  elif label=='METHOD_EYE_AMBIGUOUS':
   for row in rr:
    if row['method']=='cadical195' and row['tag']<TAGS[5]:accept(row)
  elif label=='METHOD_REACHES':
   for row in rr:
    if row['method']=='cadical195' and row['tag']<TAGS[2]:accept(row)
  elif label=='GAIN_ONLY':ll['gains']={'cadical195':dict(n=2,gain=5)}
  rp=dest/(label+'.rows.json');lp=dest/(label+'.ledger.json');rp.write_text(json.dumps(rr));lp.write_text(json.dumps(ll));Path(str(lp)+'.sha256').write_text(hashlib.sha256(lp.read_bytes()).hexdigest());actual=finalizer(rp,lp);md=renderer(json.loads(rp.read_text()),json.loads(lp.read_text()));assert actual['method_label']==label and label in md;out.append(dict(expected=label,actual=actual,rows=len(rr),rendered=True))
 # These are real faulty code paths, fed through the same serialized auditor.
 faulty=[]
 def fault(name,mutate):
  rr=copy.deepcopy(rows);ll=copy.deepcopy(base);accept(rr[0],True);mutate(rr,ll)
  try:validate(rr,ll)
  except AssertionError:faulty.append(dict(name=name,rejected=True));return
  raise AssertionError('Faulty consumer accepted '+name)
 def answer_before_seal(rr,ll):ll['answers_opened_after_seal']=False
 def skip_replay(rr,ll):rr[0]['physical_replay']=False
 def kill_zero(rr,ll):rr[1].update(status='COMPLETE',complete=True,killed=True)
 def charge_stall(rr,ll):rr[1].update(startup_stall=True,charged_cap=90)
 def cap_exhausted(rr,ll):rr[1].update(status='UNKNOWN',complete=True)
 def compare_conflicts(rr,ll):ll['conflicts_descriptive']=False
 def root_without_realignment(rr,ll):rr[0]['grade']['alignment_rule']='full-cell alignment reused'
 def duplicate(rr,ll):rr.append(copy.deepcopy(rr[0]))
 for name,fn in [('answer_read_before_seal',answer_before_seal),('class_without_replay',skip_replay),('killed_as_zero',kill_zero),('stall_charged',charge_stall),('cap_as_exhausted',cap_exhausted),('conflict_ratio_as_gain',compare_conflicts),('wrong_root_alignment',root_without_realignment),('packet_pooled_twice',duplicate)]:fault(name,fn)
 return out,faulty

def size_label(clauses):return 'MUX_WRITABLE' if clauses<=10**9 else 'MUX_REDUCES' if 10*clauses<=88108488218 else 'MUX_SAME'
def equivalence_label(rows):
 if any(r.get('difference') for r in rows):return 'FAILED_CONTROL'
 return 'MUX_EQUIVALENT' if sum(r.get('complete',False) for r in rows)>=10 else 'MUX_EQUIV_PARTIAL'
def extra_fixtures(dest):
 values=[dict(input=10**9,expected='MUX_WRITABLE'),dict(input=2*10**9,expected='MUX_REDUCES'),dict(input=2*10**10,expected='MUX_SAME')];out=[]
 for r in values:
  p=dest/(r['expected']+'.json');p.write_text(json.dumps(r));x=json.loads(p.read_text());actual=size_label(x['input']);assert actual==x['expected'];out.append(dict(**x,actual=actual))
 for name,n,diff in [('MUX_EQUIVALENT',10,False),('MUX_EQUIV_PARTIAL',9,False),('FAILED_CONTROL',10,True)]:
  rows=[dict(complete=True,difference=diff and i==0) for i in range(n)];p=dest/('equiv_'+name+'.json');p.write_text(json.dumps(rows));actual=equivalence_label(json.loads(p.read_text()));assert actual==name;out.append(dict(expected=name,actual=actual))
 return out
