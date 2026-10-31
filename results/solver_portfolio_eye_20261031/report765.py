"""Pure projections from sealed rows. No fixture defaults or answer reads."""
import sys,json,statistics,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D))
from runtime749 import read,save,digest
from control765 import METHODS,TAGS,LADDER,decide,renderer,finalizer,size_label,equivalence_label

def cpu_pair(base,test):
 b=base.get('first_class_cpu');t=test.get('first_class_cpu')
 if b is not None and t is not None:return dict(kind='exact',ratio=t/b,gain=b/t)
 if b is not None:return dict(kind='lower',ratio=(test.get('own_cpu') or 0)/b,gain=None)
 if t is not None:return dict(kind='upper',ratio=t/max(base.get('own_cpu') or 0,1e-20),gain=None)
 return dict(kind='unlocated',ratio=None,gain=None)

def build():
 groups={}
 expected={'DETECTION':10,'LADDER':20,'DOSES':16,'EYE':40,'M6_LADDER':4,'M6_EYE':6}
 for name,n in expected.items():
  path=D/(name+'_ROWS.json')
  if not path.exists():path=D/(name+'_UNGRADED.json')
  if not path.exists():groups[name]=[];continue
  rows=json.loads(path.read_text());assert len(rows)==n,(name,len(rows),n);assert len({r['stem'] for r in rows})==n;groups[name]=rows
 fresh=[]
 for t in TAGS:
  for m in METHODS:
   rs=groups['M6_EYE'] if m=='M6' else groups['EYE'];r=next((dict(x) for x in rs if x['tag']==t and (m=='M6' or x['backend']==m)),None)
   if r is None:r=dict(tag=t,status='NOT_RUN',classes=None,first_class=None,complete=False,blocker='Not started before stage/global limit')
   r['method']=m;fresh.append(r)
 ladder=groups['LADDER'];pairs=[];gains={};best=read('BEST.json')['best']
 for m in METHODS:
  ratios=[]
  for t in LADDER:
   baseline=next((r for r in ladder if r['tag']==t and r['backend']=='glucose41'),None);rs=groups['M6_LADDER'] if m=='M6' else ladder;test=next((r for r in rs if r['tag']==t and (m=='M6' or r['backend']==m)),None)
   if baseline is None or test is None:continue
   pair=cpu_pair(baseline,test);pairs.append(dict(method=m,tag=t,baseline_first_cpu=baseline.get('first_class_cpu'),test_first_cpu=test.get('first_class_cpu'),test_cpu_bound=test.get('own_cpu'),baseline_conflicts=baseline.get('first_conflicts'),test_conflicts=test.get('first_conflicts'),**pair))
   if pair['kind']=='exact':ratios.append(pair['gain'])
  gains[m]=dict(n=len(ratios),gain=statistics.median(ratios) if ratios else 0)
 ledger=read('CONTROL_LEDGER.json');repairs=read('REPAIRS.json');ledger['repairs']={k:sum(r.get('counted',False) and r['kind']==k for r in repairs) for k in ['logic','no_value','formatting']};ledger['repair_log_sha256']=digest(D/'REPAIRS.json');ledger['gains']=gains;ledger['sealed']=True;save('FINAL_CONTROL_LEDGER.json',ledger);(D/'FINAL_CONTROL_LEDGER.json.sha256').write_text(digest(D/'FINAL_CONTROL_LEDGER.json')+'\n');save('FRESH_METHOD_ROWS.json',fresh)
 if (D/"M6_EQUIVALENCE.json").exists() and read("M6_EQUIVALENCE.json").get("fault"):ledger["status"]="FAILED_CONTROL";save("FINAL_CONTROL_LEDGER.json",ledger);(D/"FINAL_CONTROL_LEDGER.json.sha256").write_text(digest(D/"FINAL_CONTROL_LEDGER.json")+"\n")

 label=finalizer(D/'FRESH_METHOD_ROWS.json',D/'FINAL_CONTROL_LEDGER.json');counts=read('COUNTS_TARGET.json') if (D/'COUNTS_TARGET.json').exists() else {};equiv=read('M6_EQUIVALENCE.json') if (D/'M6_EQUIVALENCE.json').exists() else {};target=next((r for r in counts.get('rows',[]) if r['N']==83),None)
 summary=dict(method=label,size_label=size_label(target['M6']['clauses']) if target else 'INCOMPLETE',equivalence_label=equiv.get('label','MUX_EQUIV_PARTIAL'),target=target,best=best,gains=gains,paired_cpu=pairs,groups=groups,fresh=fresh,method_counts={m:dict(started=sum(r['status']!='NOT_RUN' for r in fresh if r['method']==m),reached=sum(r.get('first_class') is not None for r in fresh if r['method']==m),useful=sum(bool(r.get('grade',{}).get('useful')) for r in fresh if r['method']==m),excluded=m in ledger['excluded']) for m in METHODS},ladder_effect='NO_SOLVER_EFFECT_WITHIN_2X' if pairs and all(p['kind']=='exact' and .5<=p['ratio']<=2 for p in pairs if p['method']!='M6') else 'SOME_SOLVER_OR_CENSORING_DIFFERENCE',startup_stalls=len((D/'STARTUP_STALLS.jsonl').read_text().splitlines()) if (D/'STARTUP_STALLS.jsonl').exists() else 0,readable=False,weight=0,owner_gate_credit=0)
 md=renderer(fresh,ledger)+'\n|Method|Packet|First CPU s|Glucose CPU s|CPU ratio test/Glucose|Native first conflicts test / Glucose|\n|---|---:|---:|---:|---|---|\n'
 for p in pairs:md+=f"|{p['method']}|{p['tag']}|{p['test_first_cpu']}|{p['baseline_first_cpu']}|{p['kind']} {p['ratio']}|{p['test_conflicts']} / {p['baseline_conflicts']}|\n"
 md+='\nNative conflicts have backend-specific units and enter no gain or BEST calculation. CP-SAT with one worker is not its portfolio.\n'
 for name in ['DOSES','EYE','M6_EYE']:
  md+='\n'+name+'\n\n|Packet|Backend / encoding|Status|Wall s|CPU s|Conflicts|Classes seen|Physical replay|G|G_r|Changed|\n|---|---|---|---:|---:|---:|---:|---|---|---|---:|\n'
  for r in groups[name]:
   g=r.get('grade',{});md+=f"|{r['tag']}|{r['backend']} / {r['encoding']}|{r['status']}|{r.get('wall')}|{r.get('cpu')}|{r.get('conflicts')}|{r.get('classes')}|{r.get('physical_replay')}|{g.get('G','—')}|{g.get('G_r','—')}|{g.get('changed','—')}|\n"
 save('REPORT_DATA.json',summary);(D/'TABLES.md').write_text(md);save('FINAL_LABEL.json',dict(**label,size_label=summary['size_label'],equivalence_label=summary['equivalence_label'],best=best));return summary,md

_build_without_best_pairs=build
def build():
 summary,md=_build_without_best_pairs();pairs=[];best=summary['best']
 for t in LADDER:
  base=next((r for r in summary['groups']['LADDER'] if r['tag']==t and r['backend']==best),None);test=next((r for r in summary['groups']['M6_LADDER'] if r['tag']==t),None)
  if base and test:pairs.append(dict(tag=t,best=best,M1_first_cpu=base.get('first_class_cpu'),M6_first_cpu=test.get('first_class_cpu'),**cpu_pair(base,test)))
 summary['M6_vs_BEST']=pairs;md+='\nM6 versus BEST with M1, paired by packet:\n\n|Packet|BEST M1 first CPU|M6 first CPU|M6/M1 CPU ratio|\n|---|---:|---:|---|\n'
 for p in pairs:md+=f"|{p['tag']}|{p['M1_first_cpu']}|{p['M6_first_cpu']}|{p['kind']} {p['ratio']}|\n"
 save('M6_BEST_PAIRS.json',pairs);save('REPORT_DATA.json',summary);(D/'TABLES.md').write_text(md);return summary,md
