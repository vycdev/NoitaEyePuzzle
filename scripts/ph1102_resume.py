"""Seal completed exposed price calls, preserving both unresolved swap calls."""
from ph1102_models import *
from ph1102_stream import header

def main():
 clock('stage1_resume_before');screen=read(G/'catalogue_screen.json');members=screen['kept'];assert len(members)==5316;pilots=[]
 for fam in FAMILIES:
  ms=[e for e in members if e['member']['family']==fam]
  for ci,c in enumerate(screen['exposed']):
   label=f'pilot_{fam}_{ci}';rp=G/f'outputs/{label}_members.json';rows=read(rp);up=G/f'outputs/{label}_union.json';h=header(up);true=ms[(ci*max(1,len(ms)//2))%len(ms)]['member'];ct=encode(true,c['plaintext'],c['naming']);tick=time.monotonic();opens=0
   for e in ms:opens+=all(unary(e['member'],ct).values())
   elapsed=time.monotonic()-tick;sp=G/f'outputs/{label}.selection.json';sel=dict(status='UNRESOLVED',selected=None)
   if h['status']=='COMPLETE' and sp.exists():sel=dict(status='SELECTED',selected=pin(sp),classes=h['classes'],score=read(sp)['score'])
   unresolved=sum(r['status']!='COMPLETE' for r in rows);result=dict(label=label,member_calls=pin(rp),union=pin(up),unresolved=unresolved,legal_classes=h['classes'],member_statuses=dict(collections.Counter(r['status'] if r['status']!='COMPLETE' else 'NONEMPTY' if r['classes'] else 'EMPTY' for r in rows)),selection=sel)
   native=sum(r.get('seconds',0) for r in rows);mtimes=[(ROOT/r['output']['path']).stat().st_mtime for r in rows if 'output' in r];wall=max(mtimes)-min(mtimes)+rows[0].get('seconds',0)
   pilots.append(dict(family=fam,case=ci,true_member=true['name'],members=len(ms),unary_open=opens,unary_seconds=elapsed,whole_family_pipeline_seconds_lower_bound=wall,census_native_seconds=native,result=result,true_member_status=rows[len(rows)//2 if ci else 0]['status'],price_only=True))
 forecast=sum(max(p['unary_seconds'] for p in pilots if p['family']==fam) for fam in FAMILIES)
 write(R/'PRICE_PILOT1102.json',dict(report_only=True,cases=pilots,exposed_cases_per_family=2,maximum_whole_family_unary_seconds=forecast,scope='All four fixed exposed plants completed their prescribed whole-family sweep. Two EARLY_SWAPcase1 calls cap30seconds; including true member. Partial union is UNRESOLVED, not ranked, no recovery credit. Earlier wrapper asserted complete true presence after that unresolved call and stopped before writing receipts; this resume seals existing calls without rerunning any naming search. Native census times and file-timestamp pipeline lowerbounds are observed; cached unary forecast remeasured exactly.'))
 write(R/'PRICE_WRAPPER_CORRECTION1102.json',dict(status='CAPS_PRESERVED_NO_REGRADING',reason='The task Catalogue pass rule requires exact controls and whole-family Eye unary forecast<2700seconds, not complete exposed unknown-key recovery. An extra assertion in the pilot wrapper stopped on the correctly unresolved true call. All four exposed sweeps had already finished. Original failed adapter receipts remain separately preserved. No model, source, member, naming search cap, class cap or selector changed; no Eye read occurred. Both unresolved calls remain failures for any recovery gate; no exposed pilot is a fresh owner gate.',unresolved_calls=[dict(family=p['family'],case=p['case'],count=p['result']['unresolved']) for p in pilots if p['result']['unresolved']]))
 write(G/'catalogue_members.json',members);tp=G/'catalogue_tables.jsonl'
 with tp.open('w') as f:
  for e in members:f.write(canon(dict(**e,table=table(e['member'])))+'\n')
 assert forecast<2700 and read(R/'CONTROLS1102.json')['status']=='PASS'
 write(R/'CATALOGUE1102.json',dict(status='FROZEN',before_eye_access=True,plan=pin(R/'CATALOGUE_PLAN1102.json'),screen=pin(R/'SCREEN1102.json'),controls=pin(R/'CONTROLS1102.json'),quotient=pin(R/'KEY_QUOTIENT1102.json'),pilot=pin(R/'PRICE_PILOT1102.json'),members=pin(G/'catalogue_members.json'),complete_tables=pin(tp),member_counts=dict(collections.Counter(e['member']['family'] for e in members)),unary_forecast_seconds=forecast,execution_pins=[pin(p) for p in sorted((ROOT/'scripts').glob('ph1102_*.py'))],decoder_pin=pin(ROOT/'scripts/m87_1091_census.py'),selector_pin=pin(ROOT/'scripts/bs1094_select.py'),null_law=pin(ROOT/'scripts/m86_1084_nulls.py'),price_caps='Two exposed swap calls UNRESOLVED_TIME; no fresh gate or Eye naming credit.',criterion='Exact reduced/supplied-key/fault controls PASS; every retained member passes1054thenFthen1085; measuredwhole-familyunary<45minutes. Exposed naming-price caps are recorded, not counted as recovery passes.'))
 clock('stage1_complete',status='FROZEN',retained=len(members),forecast_seconds=forecast);checkpoint('stage1 freeze both catalogues with price caps preserved as unresolved')
if __name__=='__main__':main()
