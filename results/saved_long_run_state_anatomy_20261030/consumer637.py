import json,pathlib,sys,collections
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'
def write_report(path, raw=None, status='PASS', note=''):
 path.mkdir(parents=True,exist_ok=True)
 if status=='PASS' and (raw is None or not raw.exists()):status='MISSING_INPUT';note='raw trace file absent'
 rows=json.loads(raw.read_text()) if status=='PASS' else []
 if status=='PASS' and not rows:status='EMPTY'
 counts=collections.Counter((r['study'],r['family'],r['language'],tuple(r['pair'])) for r in rows)
 cells=[]; roles=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
 for study,arms in [('597',['K0','LF4_TC6','QT_K0_2','QT_TC6_2','QT_TC6_3']),('598',['K0','LF4_TC6'])]:
  for family in arms:
   for lang in ['en','fi']:
    for i in range(9):
     for j in range(i+1,9):cells.append({'study':study,'family':family,'language':lang,'pair':[roles[i],roles[j]],'count':counts[study,family,lang,(roles[i],roles[j])]})
 intervals=[{k:r[k] for k in ['study','trial','family','language','pair','indices','fork','start','end','length']} for r in rows]
 categories=[{'study':r['study'],'trial':r['trial'],'family':r['family'],'pair':r['pair'],'start':r['start'],'end':r['end'],'source_equal_ticks':r['source_equal_ticks'],'source_different_ticks':r['source_different_ticks'],'run_decks_equal':all(t['decks_equal'] for t in r['ticks'] if r['start']<=t['position']<=r['end']),'run_queue_history_equal':all(t['queue_history_equal'] for t in r['ticks'] if r['start']<=t['position']<=r['end']),'run_full_state_equal':all(t['full_state_equal'] for t in r['ticks'] if r['start']<=t['position']<=r['end'])} for r in rows]
 result={'status':status,'note':note,'intervals':intervals,'categories':categories,'cells':cells};(path/'report.json').write_text(json.dumps(result,indent=2)+'\n')
 text=['# Saved long return runs','',f'Status: {status}', '', '|Study|Trial|Family|Language|Pair|Interval|Source equal/different|Deck / queue-history / full state equal throughout|','|---|---:|---|---|---|---|---|---|']
 for r,c in zip(rows,categories):text.append(f"|{r['study']}|{r['trial']}|{r['family']}|{r['language']}|{'/'.join(r['pair'])}|{r['start']}–{r['end']}|{r['source_equal_ticks']}/{r['source_different_ticks']}|{c['run_decks_equal']} / {c['run_queue_history_equal']} / {c['run_full_state_equal']}|")
 text+=['','## Every study/family/language/pair cell','', '|Study|Family|Language|Pair|Runs|','|---|---|---|---|---:|']
 for c in cells:text.append(f"|{c['study']}|{c['family']}|{c['language']}|{'/'.join(c['pair'])}|{c['count']}|")
 (path/'report.md').write_text('\n'.join(text)+'\n');return result
if __name__=='__main__':write_report(pathlib.Path(sys.argv[2]),pathlib.Path(sys.argv[1]))

def checked_report(path, raw, expected=None, control_ok=True, budget_ok=True):
 if not control_ok:return write_report(path,status='FAILED_CONTROL',note='checker control rejected')
 if not budget_ok:return write_report(path,status='BUDGET_STOP',note='forecast exceeds budget')
 if raw is None or not raw.exists():return write_report(path,status='MISSING_INPUT',note='raw trace file absent')
 rows=json.loads(raw.read_text())
 if expected is not None and [tuple((r['start'],r['end'])) for r in rows]!=expected:return write_report(path,status='DISCREPANCY',note='interval verification mismatch')
 return write_report(path,raw)
