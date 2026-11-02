"""Final read-only slot snapshot; no waiting when final-case forecast exceeds60m."""
from b2_repair941_common import *
import re
stage('DELIVERY_STAGE_G')
base=JOB/'results/small_key_gate/generated';pr=read(base/'PROGRESS.json');manifest=read(base/'MANIFEST.json')
grades=[read(base/'grades'/f'{case}.json') for case in pr['completed_cases']]
counts=dict(completed=len(grades),total=9,plants=sum(g['kind']=='PLANT' for g in grades),plants_exact=sum(g['kind']=='PLANT' and g['exact_plaintext'] for g in grades),nulls=sum(g['kind']!='PLANT' for g in grades),nulls_rejected=sum(g['kind']!='PLANT' and g['accepted_count']==0 for g in grades),current_case=pr.get('current_case'),completed_chunks=pr.get('completed_chunks'),total_chunks=pr.get('total_chunks'),result_exists=(base/'RESULT.json').exists(),state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip(),utc=now())
last=next(r for r in manifest['rows'] if r['case']=='08_I_ARC')
finished=sum(read(p)['tested_words'] for p in (base/'chunks/08_I_ARC').glob('*.json'))
remaining=max(0,last['total_words']-finished);minutes=remaining/manifest['rate_904']/120
elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
eligible=counts['current_case']=='08_I_ARC' and minutes<=60 and elapsed+minutes*60<12600
snapshot=dict(label=read(R/'GATE_OUTCOME.json')['label'],counts=counts,last_case_remaining_words=remaining,frozen_rate=manifest['rate_904'],last_case_remaining_two_worker_minutes=minutes,waiting_eligible=eligible,waiting_performed=False,request_written=read(R/'GATE_OUTCOME.json')['request_written'],reason='Final-case frozen-rate forecast exceeds60minutes; no waiting allowed' if not eligible else 'Eligible only; caller must apply task waiting rule')
write(R/'GATE_DELIVERY_SNAPSHOT.json',snapshot);write(R/'GATE_COUNTS.json',counts)
close=read(R/'CLOSE.json');close.setdefault('research_gate_counts_before_delivery',close['old_gate_counts']);close.update(old_gate_counts=counts,delivery_utc=now(),waiting_eligible=eligible,waiting_forecast_minutes=minutes,gate_label=snapshot['label'],request_written=snapshot['request_written']);write(R/'CLOSE.json',close)
note=ROOT/'notes/B2_ENGINE_REPAIR_20261102.md';text=note.read_text();a=text.index('Stage G snapshot:');b=text.index("939's pushed QUEUE",a)
paragraph=f'''Delivery Stage G at {counts['utc']}: **{counts['completed']}/9 graded**,
{counts['plants_exact']}/{counts['plants']} finished plants exact and
{counts['nulls_rejected']}/{counts['nulls']} finished nulls rejected. Current
{counts['current_case']} at {counts['completed_chunks']}/729; state {counts['state']};
RESULT exists {counts['result_exists']}. The final 928 collector is not called
while unfinished; any eventual formal pass is HISTORICAL/GATE_FORMAL_PASS_HELD
under 937. No b2_eye_a27 or other live request is written. The slot is occupied.
The exact remaining final-case completion count, priced at the frozen 904 rate,
forecasts {minutes:.3f} minutes at two workers. This exceeds the 60-minute waiting
limit, so finish without waiting; the next lane-3 task collects and submits.
'''
note.write_text(text[:a]+paragraph+text[b:])
pending=ROOT/'notes/pending/step941_IDEAS_ROWS.md'
if pending.exists():pending.write_text(re.sub(r'GATE_STILL_RUNNING \d/9\([^)]*\)',f"GATE_STILL_RUNNING {counts['completed']}/9({counts['plants_exact']}exactplants/{counts['nulls_rejected']}rejectednulls)",pending.read_text()))
q=R/'QUEUE_LANE3.md';q.write_text(re.sub(r'Current snapshot:.*?remaining time UNKNOWN\.',f"Delivery snapshot: {counts['completed']}/9 graded; current {counts['current_case']} at {counts['completed_chunks']}/729 chunks. Final-case remaining forecast {minutes:.3f} minutes at the frozen rate; this exceeds the60-minute waiting limit.",q.read_text(),flags=re.S))
print(canon(snapshot))
