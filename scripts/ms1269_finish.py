from ms1269_common import *

def run():
    clock('stage4_before');c=read(R/'CENSUS.json');main=read(R/'MAIN.json');pilot=read(R/'PILOT.json')
    assert main['status']=='MEASURED' and main['packets']==6000
    assert read(R/'CORRECTNESS.json')['passed'] and read(R/'FINITE_SUPPORT.json')['all_exact_minimum_supports_match']
    dep=[]
    for p in ('scripts/kc1152_models.py','scripts/tc2_1165_models.py','scripts/wd1259_model.py','scripts/ws1262_common.py','scripts/rw1264_sources.py'):
        b=subprocess.check_output(['git','show','112eba315:'+p]);assert b==(ROOT/p).read_bytes();dep.append(dict(**pin(ROOT/p),commit='112eba315'))
    for row in read(R/'PROTOCOL.json')['frozen_code']:assert pin(ROOT/row['path'])==row
    public='data/derived/messages.json'
    assert subprocess.check_output(['git','show','6c56d1b48:'+public])==(ROOT/public).read_bytes()
    dump('PUBLIC_INPUT',dict(**pin(ROOT/public),commit='6c56d1b48',scope='Public puzzle ciphertext; shape census only, no decoder or fitted key.'))
    current=read('/Users/vycdev/eyeloop/longjob/current.json');state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip()
    accepted=read(R/'LONGJOB_ACCEPTANCE.json')
    assert accepted['step']==1267
    dump('LONGJOB',dict(checked_utc=dt.datetime.now(dt.timezone.utc).isoformat(),current_request=current,state=state,editcells_accepted=accepted,request_changed_or_resubmitted=False))
    dump('DEPENDENCIES',dict(pins=dep,scope='Pure definitions; no historical runtime imported. Original committed dependencies unchanged from the pre-control source-audit revision.'))
    passing=[dict(pair=r['pair'],metric=r['metric'],languages=r['languages']) for r in pilot['power'] if r['passed']]
    dump('SUMMARY',dict(answer='Hard full-product/full-move support bounds only; no hard perturbation-width range. Powered L1249/W8 pilot; no corrected main rejection.',S3=c['layouts'][0]['branch_statistic_ranges'],U_sample=c['layouts'][1]['branch_statistic_ranges'],pilot_passes=passing,main_packets=main['packets'],rejected=main['rejected'],compatible=main['compatible'],eye_decoder_calls=0,eye_key_fits=0,readable_eye_text=False,recovery_gate_credit=0,workers=1))
    owned=list(G.rglob('*'));manifest=[pin(p) for p in owned if p.is_file()]
    dump('BULK_MANIFEST',dict(files=manifest,total_bytes=sum(p['bytes'] for p in manifest),scope='Ignored task-owned generated data; no other task bulk opened.'))
    clock('stage4_complete',main_packets=main['packets'],longjob=state)

if __name__=='__main__':run()
