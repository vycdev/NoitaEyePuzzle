"""Constructor -> inverse/replay -> observer -> decision -> entire report -> C."""
import copy
import hashlib
from pathlib import Path
from domain849 import CONTRACT,canonical,decision
from report849 import render,parse_entire
from consumer849 import consume

STREAMS=['physical.jsonl','observer.jsonl','decision.json','REPORT.md','consumer.json']

def pipeline(specs,engine,meter,mutation='lawful',capped=False,fault=None):
    rows=[]
    for r in specs:
        out={k:r[k] for k in ('id','kind','relation')}
        out['bodies']=[engine.construct(s,meter,mutation) for s in r['bodies']]
        out['observation']=engine.observe(out,meter);rows.append(out)
    dec=decision(rows,capped)
    meta=dict(contract=copy.deepcopy(CONTRACT),ids=[r['id'] for r in specs],capped=capped,planned_rows=len(specs)+int(capped))
    report_rows=copy.deepcopy(rows);report_dec=copy.deepcopy(dec)
    if fault=='missing_empty': report_rows=[r for r in report_rows if r['id']!='m-empty']
    if fault=='missing_fixture': report_rows=[r for r in report_rows if r['id']!='f00-empty']
    if fault=='missing_zero': report_dec.pop('bad_rows',None)
    if fault=='free_schedule': meta['contract']['schedule_free']=True
    if fault=='voice_partition': meta['contract']['voice_ranges_disjoint']=True
    if fault=='copy_claim': meta['contract']['general_copy_bijection']=True
    if fault=='decoder_feedback': meta['contract']['decoder_feedback']=True
    if fault=='flatness': meta['contract']['natural_flatness']=True
    if fault=='naming_null': meta['contract']['naming_is_null']=True
    if fault=='verdict': report_dec['verdict']='FAIL' if report_dec['verdict']=='PASS' else 'PASS'
    if fault=='false_complete': meta['capped']=False;report_dec['verdict']='PASS'
    if fault=='suppression':
        for r in report_rows:
            r['observation']['ok']=True
            for b in r['observation']['bodies']: b['errors']={}
        report_dec=decision(report_rows,capped)
    if fault=='recipe': report_rows[1]['bodies'][0]['spec']['word'][0][1]=1
    text=render(meta,report_rows,report_dec)
    if fault=='truncation': text=text[:-25]
    if fault=='suffix': text+='unparsed tail\n'
    parsed,parse_errors=parse_entire(text,meter)
    if parsed is None:
        final=dict(integrity_ok=False,errors={e:1 for e in parse_errors},decision=None,summary={},physical_law_ok=False)
    else:
        final=consume(parsed,specs,meter,capped)
    payload={
      'physical.jsonl':''.join(canonical({k:r[k] for k in ('id','kind','relation','bodies')})+'\n' for r in rows),
      'observer.jsonl':''.join(canonical(dict(id=r['id'],observation=r['observation']))+'\n' for r in rows),
      'decision.json':canonical(dec)+'\n','REPORT.md':text,'consumer.json':canonical(final)+'\n'}
    meter.add(serialized_bytes=sum(len(v.encode('utf8')) for v in payload.values()))
    return payload,final

def seal(directory,payload):
    directory=Path(directory)
    if directory.exists(): raise RuntimeError('absent_storage_required')
    directory.mkdir(parents=True)
    manifest={}
    for name,text in payload.items():
        data=text.encode('utf8');(directory/name).parent.mkdir(parents=True,exist_ok=True)
        (directory/name).write_bytes(data)
        manifest[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    (directory/'SEALED.json').write_text(canonical(manifest)+'\n')
    return manifest
