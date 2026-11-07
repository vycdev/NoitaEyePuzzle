"""Reused TRAIN packet: exact supplied-key check and two 300-second pilots."""
from tc1157_models import *
from tc1157_runner import child

def main():
    clock('stage1_development_before');memory('stage1_development')
    assert read(R/'CONTROLS1157.json')['status']=='PASS'
    old=read(ROOT/'results/tcdec_1154_20261106/DEVELOPMENT_FINAL1154.json')
    source=old['rows'][0]['input'];assert pin(ROOT/source['path'])==source
    base=read(ROOT/source['path']);key=base.pop('fixed_key');rows=[]
    modes=[('known_key',90,dict(fixed_key=key)),('naming_supplied',300,dict(fixed_q=key['q'])),('fully_hidden',300,{})]
    for name,cap,extra in modes:
        clock('stage1_development_call_before',component=name)
        ip=G/f'inputs/development_{name}.json';op=G/f'outputs/development_{name}.json'
        write(ip,dict(base,cap=cap,**extra))
        got,rec=child('tc1157_native',[ip,op],cap+5,op,f'development_{name}')
        if got['keys']:
            selected=got['keys'][0]
            assert legal(selected['T']) and physical(selected['plaintext'],selected['T'],selected['q'])==base['ciphertext']
        row=dict(component=name,status=got['status'],reason=got['reason'],seconds=got['seconds'],cap_seconds=cap,peak_rss_bytes=rec['peak_rss_bytes'],nodes=got.get('nodes'),input=pin(ip),output=pin(op),receipt=rec,progress=got.get('progress',{}))
        rows.append(row);write(R/'DEVELOPMENT1157.json',dict(status='IN_PROGRESS',rows=rows,source=source,information='Full plaintext always supplied. TRAIN packet reused, exposed development only.'))
        print('DEVELOPMENT',name,got['status'],got['seconds'],rec['peak_rss_bytes']/2**20,flush=True)
        if got['status'] in ('UNSAT','ERROR') or name=='known_key' and got['status']!='SAT':
            write(R/'FAILED_CONTROL1157.json',dict(status='FAILED_CONTROL',case=row,reason='Known positive rejected, supplied-key control capped, or implementation error.'))
            raise RuntimeError('FAILED_CONTROL')
        clock('stage1_development_call_checkpoint',component=name,status=got['status'])
    both=all(r['status']=='CAPPED' for r in rows[1:])
    write(R/'DEVELOPMENT1157.json',dict(status='COMPLETE',rows=rows,source=source,both_development_calls_capped=both,next_stage='STAGE4_LEGALITY_ONLY' if both else 'STAGE2_LADDER',price=dict(seconds_budget_each=300,memory_budget_MiB=6144,peak_rss_bytes=max(r['peak_rss_bytes'] for r in rows),interpretation='A cap supplies no time-only completion forecast or exclusion. No positive completion rate is inferred.'),information='Full plaintext always supplied. TRAIN packet reused; no fresh recovery credit.'))
    clock('stage1_checkpoint',both_development_calls_capped=both)

if __name__=='__main__':main()
