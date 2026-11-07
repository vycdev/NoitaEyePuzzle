"""Reused TRAIN puzzle: optional known-key control plus two300s pilots."""
from tc1159_models import *
from tc1159_runner import child

def main():
    clock('stage1_development_before');memory('stage1_development')
    assert read(R/'CONTROLS_E1_1159.json')['status']=='PASS'
    old=read(ROOT/'results/tcdec_1154_20261106/DEVELOPMENT_FINAL1154.json');source=old['rows'][0]['input'];assert pin(ROOT/source['path'])==source
    base=read(ROOT/source['path']);key=base.pop('fixed_key');rows=[]
    modes=[('known_key',[120,600],dict(fixed_key=key)),('naming_supplied',[300],dict(fixed_q=key['q'])),('fully_hidden',[300],{})]
    for name,caps,extra in modes:
        for cap in caps:
            clock('stage1_development_call_before',component=name,cap=cap)
            tag=f'development_final_{name}_{cap}';ip=G/f'inputs/{tag}.json';op=G/f'outputs/{tag}.json';write(ip,dict(base,cap=cap,**extra))
            got,rec=child('tc1159_native',[ip,op],cap+5,op,tag)
            if got['keys']:
                k=got['keys'][0];assert legal(k['T']) and physical(k['plaintext'],k['T'],k['q'])==base['ciphertext']
            row=dict(component=name,status=got['status'],reason=got['reason'],seconds=got['seconds'],cap_seconds=cap,peak_rss_bytes=rec['peak_rss_bytes'],nodes=got.get('nodes'),input=pin(ip),output=pin(op),receipt=rec,progress=got.get('progress',{}));rows.append(row)
            write(R/'DEVELOPMENT1159.json',dict(status='IN_PROGRESS',rows=rows,source=source,implementation=pin(ROOT/'scripts/tc1159_e1.cpp'),information='Full plaintext always supplied; actions/naming hidden as declared. Exposed TRAIN case, zero fresh recovery credit.'))
            print('DEVELOPMENT',name,got['status'],got['seconds'],rec['peak_rss_bytes']/2**20,flush=True)
            if got['status'] in ('UNSAT','ERROR'):raise RuntimeError(('WRONG_VERDICT_OR_IMPLEMENTATION_ERROR',row))
            clock('stage1_development_call_checkpoint',component=name,status=got['status'])
            if got['status']!='CAPPED':break
    write(R/'DEVELOPMENT1159.json',dict(status='COMPLETE',rows=rows,source=source,implementation=pin(ROOT/'scripts/tc1159_e1.cpp'),information='Allplaintext supplied throughout. TRAIN reused, no fresh gate credit. All caps remain UNKNOWN; no control failure from a cap.'))
    clock('stage1_checkpoint')

if __name__=='__main__':main()
