"""Aggregate the exact new receipts and fully decode the selected diagnostics."""
import argparse, hashlib, json, re, sys, time
from pathlib import Path
import dictionary_followup_20261024 as run

if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf8')

def preview():
    run.guard()
    import dictionary_key_sweep as base
    import dictionary_read_top as reader
    run.save('READING_PLAN.json',dict(utc=run.utc(),selection='Final best200 over the twenty completed setting heaps plus the best of each setting if absent. Each completed setting best may be read early; exact full-string hashes carry its completed reading into final coverage. No tuning or extra key selection.',success='Stop on substantive actual Finnish/English; exact ordinary re-encryption required.',script_sha256=run.sha(Path(__file__))))
    base.old.GEN=run.GEN/'reference_source';base.old.cores()
    configs={c['id']:c for c in run.selected()};path=run.GEN/'PREVIEW_FULL.json'
    records=json.loads(path.read_bytes()) if path.exists() else []
    done={r['selection']['config'] for r in records}
    p=run.ROOT/base.old.EYE;assert run.sha(p)==base.old.EYE_SHA
    messages={n:v['values'] for n,v in json.loads(p.read_bytes())['messages'].items()}
    for id in configs:
        if id in done or not (run.OUT/('RESULT_'+id+'.json')).exists():continue
        run.guard();packet=json.loads((run.GEN/('TOP_'+id+'.json')).read_bytes())
        if packet['receipt']['all_openings_valid_keys']:raise RuntimeError('Extract complete opening hits immediately')
        c=min(packet['top'],key=lambda r:(-r['score'],r['config'],r['key']))
        result=reader.full(c,messages,configs,{},{});result['rank']='preview:'+id;records.append(result)
    run.save('generated/PREVIEW_FULL.json',records)
    print('Full best-setting previews:',len(records),flush=True)

def prepare():
    run.guard()
    import dictionary_key_sweep as base
    import dictionary_read_top as reader
    base.old.GEN=run.GEN/'reference_source';base.old.cores()
    configs={c['id']:c for c in run.selected()};tops=[];results=[];cals=[]
    for id in configs:
        path=run.OUT/('RESULT_'+id+'.json')
        if not path.exists():continue
        cal=json.loads((run.OUT/('CALIBRATION_'+id+'.json')).read_bytes())
        assert cal['passed'] and cal['rank']==1
        packet=json.loads((run.GEN/('TOP_'+id+'.json')).read_bytes())
        results.append(packet['receipt']);cals.append(cal);tops+=packet['top']
    assert results
    ranked=sorted(tops,key=lambda r:(-r['score'],r['config'],r['key']))
    chosen=ranked[:200];seen={(r['config'],r['key']) for r in chosen}
    for id in configs:
        candidate=next((r for r in ranked if r['config']==id),None)
        if candidate and (id,candidate['key']) not in seen:
            chosen.append(candidate);seen.add((id,candidate['key']))
    # Never assume that a score heap retains every alphabet-valid hit.
    # A positive receipt requires a separate complete hit extraction before
    # this negative-result reading path may proceed.
    if any(r['all_openings_valid_keys'] for r in results):
        raise RuntimeError('Complete opening hit: extract and inspect all hits immediately')
    run.save('READING_PROTOCOL.json',dict(utc=run.utc(),selection='Best200 over the twenty new setting heaps, plus best candidate of every completed setting if absent. Whole outputs, invalid positions retained. No new scoring or key tuning.',heap_boundary_tie='Inherited screen retains higher dictionary index on exact score ties within each <=200 setting heap; final pool order is score, config, spelling.',selected=len(chosen),complete_opening_sets=sum(r['all_openings_valid_keys'] for r in results),source_sha256=run.sha(Path(__file__))))
    p=run.ROOT/base.old.EYE;assert run.sha(p)==base.old.EYE_SHA
    messages={n:v['values'] for n,v in json.loads(p.read_bytes())['messages'].items()}
    records=[]
    for rank,c in enumerate(chosen,1):
        run.guard();result=reader.full(c,messages,configs,{},{});result['rank']=rank;records.append(result)
    run.save('generated/BEST200_FULL.json',records)
    distinct={m['text'] for r in records for m in r['messages']}
    rec=dict(utc=run.utc(),candidates=len(records),main_ranked_candidates=min(200,len(ranked)),per_setting_additions=max(0,len(records)-200),full_message_outputs=9*len(records),distinct_full_strings=len(distinct),distinct_characters=sum(map(len,distinct)),all_valid_messages=sum(m['all_valid'] for r in records for m in r['messages']),all_nine_valid_candidates=sum(all(m['all_valid'] for m in r['messages']) for r in records),valid_prefix_reencryptions=9*len(records),numeric_replays=sum(m['numeric_replay'] is True for r in records for m in r['messages']),full_sha256=run.sha(run.GEN/'BEST200_FULL.json'),reading_status='PENDING')
    run.save('SELECTION.json',rec)
    summary=dict(completed_settings=len(results),planned_settings=len(configs),unvisited=[id for id in configs if not any(r['config']==id for r in results)],distinct_primary_keys=1255247,nominal_key_settings=sum(r['nominal_keys'] for r in results),supported_key_settings=sum(r['supported_keys'] for r in results),all_openings_valid_keys=sum(r['all_openings_valid_keys'] for r in results),calibrations=len(cals),calibration_dictionary_evaluations=sum(c['enumerated_keys'] for c in cals),calibration_ranks=[dict(config=c['config']['id'],rank=c['rank'],ties=c['tied_score_keys']) for c in cals],eye_wall_seconds=sum(r['wall_seconds'] for r in results),eye_cpu_seconds=sum(r['cpu_seconds'] for r in results),settings=results,original_key_gate_changed=False,gate_credit=0)
    run.save('SWEEP_TOTALS.json',summary);print(json.dumps(rec),flush=True)
    lines=['# Twenty-setting dictionary follow-up, October24,2026','',
           'Existing keyword-XGAK definitions; same1,255,247 primary spellings per row. Every row first ranks its planted dictionary key over that whole list. These are finite literal trials, not general family exclusions or original-key gate credit.','',
           '| ID | Alphabet | Key use | Frame | Deck / palette / bank | Planted rank / ties | Eye keys | All-valid openings | Eye wall / CPU seconds |',
           '| --- | --- | --- | --- | --- | ---: | ---: | ---: | ---: |']
    byid={r['config']:r for r in results};calbyid={r['config']['id']:r for r in cals}
    for id,c in configs.items():
        if id not in byid:continue
        r=byid[id];a=calbyid[id];v=c['variant']
        lines.append('| '+' | '.join([id,c['alphabet_name'],c['usage'],c['frame'],' / '.join(v[k] for k in ['deck','palette','bank']),str(a['rank'])+' / '+str(a['tied_score_keys']),format(r['nominal_keys'],','),str(r['all_openings_valid_keys']),format(r['wall_seconds'],'.3f')+' / '+format(r['cpu_seconds'],'.3f')])+' |')
    (run.OUT/'TRIALS.md').write_text('\n'.join(lines)+'\n',encoding='utf8')

def data():
    path=run.GEN/'BEST200_FULL.json'
    if not path.exists():path=run.GEN/'PREVIEW_FULL.json'
    records=json.loads(path.read_bytes());out={}
    for r in records:
        for m in r['messages']:
            h=hashlib.sha256(m['text'].encode()).hexdigest()
            out.setdefault(h,dict(text=m['text'],examples=[]))['examples'].append(dict(rank=r['rank'],message=m['message'],config=r['selection']['config']))
    return records,out

def read(limit):
    records,items=data();p=run.GEN/'READ_STRINGS.json';seen=json.loads(p.read_bytes()) if p.exists() else {};pending=[];lines=[];size=0
    for h,r in items.items():
        if h in seen:continue
        text=re.sub('\ufffd{4,}',lambda m:'~('+str(len(m[0]))+')',r['text']).replace('\ufffd','~');e=r['examples'][0]
        # Full metadata remains in the JSON; a stable hash is enough to link
        # an exact displayed string without repeating metadata on every line.
        line=h[:12]+' | '+text
        if pending and size+len(line)>limit:break
        pending.append(h);lines.append(line);size+=len(line)
    run.save('generated/READ_PENDING.json',pending)
    print('BEGIN exact full strings; ~ invalid slot; ~(n) exactly n invalid slots.\n'+'\n'.join(lines)+'\nEND '+str(len(pending))+' strings; unread='+str(sum(h not in seen for h in items)),flush=True)

def mark():
    _,items=data();p=run.GEN/'READ_STRINGS.json';seen=json.loads(p.read_bytes()) if p.exists() else {}
    pending=json.loads((run.GEN/'READ_PENDING.json').read_bytes())
    for h in pending:assert h in items;seen[h]=dict(read_utc=run.utc(),decision='NOTHING',characters=len(items[h]['text']))
    run.save('generated/READ_STRINGS.json',seen);print('Marked',len(pending),'after actual displayed-string reading.',flush=True)

def finalize():
    records,items=data();seen=json.loads((run.GEN/'READ_STRINGS.json').read_bytes());assert all(h in seen and seen[h]['decision']=='NOTHING' for h in items)
    protocol=json.loads((run.OUT/'READING_PROTOCOL.json').read_bytes())
    protocol['final_reader_sha256']=run.sha(Path(__file__))
    protocol['source_change_after_full_generation']='Only console display/inspection metadata changed: force UTF-8 and omit repeated line metadata. Selection, deciphering and all full strings are unchanged.'
    run.save('READING_PROTOCOL.json',protocol)
    selection=json.loads((run.OUT/'SELECTION.json').read_bytes());selection['reading_status']='COMPLETE; no sustained Finnish or English';run.save('SELECTION.json',selection)
    run.save('INSPECTION.json',dict(utc=run.utc(),selected_candidates=len(records),full_message_outputs=9*len(records),distinct_strings_read=len(items),read_characters=sum(len(r['text']) for r in items.values()),all_selected_strings_covered=True,substantive_readable_passages=0,verdict='NOTHING in selected full outputs; lower-ranked strings not read.',display='UTF-8 with reversible invalid-run compression; the initial63 preview strings were redisplayed in explicit UTF-8 before any reading credit because the first console display lost accented letters.',selection_sha256=run.sha(run.OUT/'SELECTION.json'),full_sha256=run.sha(run.GEN/'BEST200_FULL.json'),reading_receipt_sha256=run.sha(run.GEN/'READ_STRINGS.json')))
    print(json.dumps(selection),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=['preview','prepare','read','mark','finalize']);p.add_argument('--max-chars',type=int,default=18000);a=p.parse_args()
    {'preview':preview,'prepare':prepare,'read':lambda:read(a.max_chars),'mark':mark,'finalize':finalize}[a.mode]()
