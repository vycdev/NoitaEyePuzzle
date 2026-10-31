"""Real frozen reducer/finalizer/render routes, including disk-authenticated control state."""
from common774 import *
import statistics
CELLS=['OPEN_A4','CLOSED_A4','OPEN_A3','CLOSED_A3']
def summarize(rows):
 out={}
 for cell in CELLS:
  out[cell]={}
  for method in ['kissat404','sampler','cadical195']:
   rs=[r for r in rows if r['cell']==cell and r['method']==method and r.get('fresh',False)]
   assert len({r['tag'] for r in rs})==len(rs)
   ran=[r for r in rs if r['status']!='NOT_RUN'];hits=[r for r in ran if r.get('first_class_cpu') is not None]
   out[cell][method]=dict(scheduled=len(rs),ran=len(ran),hits=len(hits),median_event_cpu=statistics.median([r['first_class_cpu'] for r in hits]) if hits else None,median_censored_cpu=statistics.median([r['first_class_cpu'] if r.get('first_class_cpu') is not None else r['cap_cpu'] for r in ran]) if ran else None,plant=sum(r.get('grade',{}).get('plant_equivalent',False) for r in hits),rival=sum(r.get('grade',{}).get('plant_equivalent') is False for r in hits))
 return out
def ledger_load(path):
 x=json.loads(Path(path).read_text());seal=Path(str(path)+'.sha256').read_text().strip();assert objsha(x)==seal;return x
def finalize(path,rows,census):
 state=ledger_load(path);s=summarize(rows)
 failed=not state['controls_pass'] or state['repairs']['logic']>2 or state['repairs']['no_value']>4 or state['repairs']['formatting']>3
 ready=any(s['OPEN_A4'][m]['ran']==8 for m in ['kissat404','sampler'])
 count=len({r['tag'] for r in rows if r['cell']=='OPEN_A4' and r['method'] in ['kissat404','sampler'] and r.get('fresh') and r.get('first_class_cpu') is not None})
 label='FAILED_CONTROL' if failed else 'INCOMPLETE' if not ready else 'AUDIT_FAULT' if not state['audit_pass'] else 'INSTRUMENT_WEAK' if not any(state['instruments'].values()) else 'OPEN_SOLVED' if count>=6 else 'OPEN_PARTIAL' if count>=2 else 'OPEN_WALL'
 closed=s['CLOSED_A4'];toy='TOY_WALL' if closed['sampler']['hits']>=6 and closed['kissat404']['hits']<=2 and state['cnf']=='CNF_ADMITS' else 'CNF_FINE' if closed['kissat404']['hits']>=6 else 'TOY_MIXED'
 ambiguity={}
 for shape0 in ['OPEN','CLOSED']:
  vals=[r['unique_classes'] for r in census if r['cell'].startswith(shape0) and r.get('fresh')]
  ambiguity[shape0]=('AMBIGUOUS_' if statistics.median(vals)>=10 else 'FEW_')+shape0 if vals else 'NOT_RUN'
 return dict(label=label,toy=toy,ambiguity=ambiguity,cnf=state['cnf'],summary=s,weight=0)
def render(result):
 lines=[result['label']+'; '+result['toy']+'; '+result['cnf'], '|Cell|Method|Ran|First classes|Median event CPU|Plant/rival|','|---|---|---:|---:|---:|---:|']
 for cell in CELLS:
  for method in ['kissat404','sampler','cadical195']:
   r=result['summary'][cell][method]
   if not r['scheduled']:continue
   median='—' if r['median_event_cpu'] is None else f"{r['median_event_cpu']:.6f}"
   hits=str(r['hits']) if r['ran'] else 'NOT_RUN'
   lines.append(f"|{cell}|{method}|{r['ran']}|{hits}|{median}|{r['plant']}/{r['rival']}|")
 return '\n'.join(lines)+'\n'
def validate(result):
 assert result['label'] in ['FAILED_CONTROL','INCOMPLETE','AUDIT_FAULT','INSTRUMENT_WEAK','OPEN_SOLVED','OPEN_PARTIAL','OPEN_WALL'];assert result['toy'] in ['TOY_WALL','CNF_FINE','TOY_MIXED'];assert result['weight']==0
 return True
def seal_state(state,name='CONTROL_LEDGER.json'):
 save(name,state);(D/(name+'.sha256')).write_text(objsha(state)+'\n')
