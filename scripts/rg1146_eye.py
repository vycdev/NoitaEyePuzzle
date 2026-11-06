"""Freeze and single-import actual-puzzle arm. Never import raw glyphs elsewhere."""
import argparse
import hashlib
import json
import subprocess
import time
from datetime import datetime,timezone
from rg1146_admin import ROOT,OUT,BULK,dump,sha,clock
from rg1146_model import NAMES,CHAIN,LABELS,LENGTHS,spec,literal_encode
from rg1146_sat import solve
from rg1146_nulls import strict_null


def freeze():
    clock('Stage3 end / Stage4 freeze preparation')
    gates=json.loads((OUT/'OWNER_GATE1146.json').read_text())['rows']
    passed={x['design'] for x in gates if x['verdict']=='PASS'}
    routes=[dict(design=x,horizon=1027,route='GATED_DECODE' if x in passed else 'UNGATED_EXACT_LEGALITY') for x in NAMES+[CHAIN]]
    files=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rg1146_*') if p.is_file()]
    dump(OUT/'FREEZE1146.json',dict(status='FROZEN_BEFORE_SINGLE_EYE_IMPORT',routes=routes,
        code=[dict(path=p,sha256=sha(ROOT/p)) for p in files],
        gate_sha256=sha(OUT/'OWNER_GATE1146.json'),random_bands_sha256=sha(OUT/'RANDOM_BANDS1146.json'),
        prediction='For each fixed design, whether any legal key exists in its complete paid space; one independent full decode only if fresh gate passed. Old named verdicts/deaths known from prose; raw glyphs and sparse core payloads unopened.',
        prior='All-nine public framing, opening tree, mask and copy geometry known and used. No new held-out prediction claim.',
        raw_input='data/derived/messages.json',original_c0='Dropped and unused',order=LABELS,lengths=LENGTHS,
        expected_raw_sha256='b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08',
        expected_framed_sha256='92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f',
        strict_eye_null_seeds=list(range(1146300000,1146300004)),
        stage_cap_seconds=1800,solver_seconds_per_call=10,worker_threads=1,
        core_check='Every committed parent/null minimal certificate in1141/1144; exhaustive literal wheels for reset cores; operational sparse checker for delayed carry, including endogenous primer glyphs and deletion-minimality.',
        legal_key_policy='Seal complete key and literal full-packet re-encryption; A27v3 report-only; compare frozen random rate. UNGATED witness never earns recovery-gate credit.',
        clean_room_limitation='Original domain solver exposed by disclosed source-range overrun. Different Boolean SAT formulation and exhaustive controls, not untouched clean room.'))


def import_once():
    clock('Stage4 single raw import')
    contract=json.loads((OUT/'FREEZE1146.json').read_text())
    commit=subprocess.check_output(['git','log','-1','--format=%H','--','results/redgate_1146_20261106/FREEZE1146.json'],cwd=ROOT,text=True).strip()
    subprocess.run(['git','merge-base','--is-ancestor',commit,'origin/main'],cwd=ROOT,check=True)
    for item in contract['code']:assert sha(ROOT/item['path'])==item['sha256'],item['path']
    marker=OUT/'EYE_IMPORT_STARTED1146.json'
    assert not marker.exists(),'ONE_IMPORT_ALREADY_USED'
    dump(marker,dict(utc=datetime.now(timezone.utc).isoformat(),freeze_commit=commit,freeze_sha256=sha(OUT/'FREEZE1146.json'),raw_reads_authorized=1))
    raw=(ROOT/contract['raw_input']).read_bytes()
    digest=hashlib.sha256(raw).hexdigest();assert digest==contract['expected_raw_sha256']
    data=json.loads(raw)
    # Public file is a message dictionary. Support list records without an
    # additional raw read; framing remains exactly original c1 onward.
    if isinstance(data,dict) and 'messages' in data:data=data['messages']
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    if isinstance(data,list):
        if all(isinstance(x,dict) for x in data):data={x.get('name',x.get('id',x.get('label'))):x for x in data}
        else:data=dict(zip(names,data))
    packet=[]
    for name in names:
        row=data[name]
        if isinstance(row,dict):
            row=next(row[k] for k in ('symbols','values','message','data','glyphs','numbers') if k in row)
        packet.append(list(row)[1:])
    assert tuple(map(len,packet))==LENGTHS,tuple(map(len,packet))
    assert all(isinstance(x,int) and 0<=x<83 for row in packet for x in row)
    forms={}
    for key,serialized in [('compact',json.dumps(packet,separators=(',',':'))),('default',json.dumps(packet)),('pretty',json.dumps(packet,sort_keys=True,indent=2)+'\n')]:
        forms[key]=hashlib.sha256(serialized.encode()).hexdigest()
    forms['933_packet_object']=hashlib.sha256((json.dumps(dict(ciphertext=packet),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()).hexdigest()
    assert contract['expected_framed_sha256'] in forms.values(),forms
    from rg1146_source import structure,lcp
    tree,_,mask=structure()
    assert len(set(sum(packet,[])))==83
    assert not any(a==b for row in packet for a,b in zip(row,row[1:]))
    assert all(lcp(packet[i],packet[j])==f for i,j,f in tree)
    assert [a==b for a,b in zip(packet[0][:49],packet[1][:49])]==mask
    dump(BULK/'eye/packet.json',packet)
    nulls=[]
    for seed in contract['strict_eye_null_seeds']:
        child,meta=strict_null(packet,seed);path=BULK/f'eye/null{seed}.json'
        dump(path,child);dump(BULK/f'eye/nullmeta{seed}.json',meta)
        nulls.append(dict(seed=seed,path=str(path.relative_to(ROOT)),sha256=sha(path),changes=meta['changes'],checks=meta['checks']))
    dump(OUT/'EYE_INPUT_SEAL1146.json',dict(raw_reads=1,raw_sha256=digest,framed_hash_forms=forms,
         freeze_commit=commit,packet_sha256=sha(BULK/'eye/packet.json'),nulls=nulls,
         elapsed_stage_seconds=(datetime.now(timezone.utc)-datetime.fromisoformat(json.loads(marker.read_text())['utc'])).total_seconds()))


def run():
    clock('Stage4 frozen calls')
    start=datetime.fromisoformat(json.loads((OUT/'EYE_IMPORT_STARTED1146.json').read_text())['utc'])
    contract=json.loads((OUT/'FREEZE1146.json').read_text())
    parent=json.loads((BULK/'eye/packet.json').read_text());seal=json.loads((OUT/'EYE_INPUT_SEAL1146.json').read_text())
    bands={v['design']:v for v in json.loads((OUT/'RANDOM_BANDS1146.json').read_text())['rows']}
    rows=[]
    old={'DENSITY_QUAD':154,'DENSITY_MIRROR':150,'SUTURE_CUBE':171,'SUTURE_EUCLID':133,'SUTURE_FOLD':166,'NODE_BEAT':151,CHAIN:150}
    for route in contract['routes']:
        design=route['design'];d=spec(design);results=[]
        for seed,packet in [(None,parent)]+[(x['seed'],json.loads((ROOT/x['path']).read_text())) for x in seal['nulls']]:
            elapsed=(datetime.now(timezone.utc)-start).total_seconds()
            if elapsed>=1800:raise RuntimeError('STAGE4_30_MINUTE_CAP')
            label='parent' if seed is None else str(seed)
            ip=BULK/f'eye/input_{design}_{label}.json';path=BULK/f'eye/output_{design}_{label}.json'
            dump(ip,dict(design=design,ciphertext=packet))
            # Ciphertext-only child is bounded and reaped. A legal witness on
            # an ungated route remains UNGATED, with no recovery credit.
            try:
                proc=subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/rg1146_sat.py',str(ip),str(path)],
                                    cwd=ROOT,timeout=10,capture_output=True,text=True)
                if proc.returncode:dump(path,dict(status='ERROR',stderr=proc.stderr,first_death=None))
            except subprocess.TimeoutExpired:
                dump(path,dict(status='UNKNOWN',reason='FROZEN_10_SECOND_LIMIT',first_death=None))
            result=json.loads(path.read_text())
            record=dict(parent=label,status=result['status'],first_death=result['first_death'],output_sha256=sha(path))
            if result['status']=='SAT' and 'key' in result:
                assert literal_encode(d,result['key'],result['plaintext'])==packet
                record.update(full_key=result['key'],exact_reencrypt=True,readability='PENDING_REPORT_ONLY_A27_V3')
            results.append(record)
        band=bands[design]
        row=dict(**route,results=results,random_band=band['range'],random_mean=band['mean'],
                 random_SAT_at_horizon=sum(x['death'] is None or x['death']>route['horizon'] for x in band['trials']),random_n=64,
                 old_first_death=old.get(design),agrees_with_historical=(results[0]['status']=='UNSAT' and results[0]['first_death']==old[design]) if design in old else None)
        rows.append(row);print('EYE',design,route['route'],results[0]['status'],results[0]['first_death'],'random',row['random_band'],flush=True)
    any_sat=any(v['status']=='SAT' for row in rows for v in row['results'])
    dump(OUT/'EYE_VERDICTS1146.json',dict(rows=rows,raw_imports=1,full_packet_calls=85,readable_full_packet=None if any_sat else False,
         scope='Exact frozen model legality; only fresh-gate passes are recovery attempts. No broader cipher-family exclusion.'))
    replay=[]
    for item in seal['nulls']:
        child,meta=strict_null(parent,item['seed'])
        assert child==json.loads((ROOT/item['path']).read_text())
        assert meta==json.loads((BULK/f'eye/nullmeta{item["seed"]}.json').read_text())
        replay.append(dict(seed=item['seed'],byte_packet_equal=True,metadata_equal=True))
    dump(OUT/'EYE_NULL_SEED_REPLAY1146.json',dict(rows=replay,agreements=4,raw_rereads=0,
         stage='4 only; uses already imported sealed parent, no additional raw import.'))
    clock('Stage4 frozen calls complete')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['freeze','import_once','run']);args=p.parse_args();globals()[args.action]()
