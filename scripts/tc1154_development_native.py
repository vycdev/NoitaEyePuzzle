"""TRAIN-book mechanism diagnostics, never fresh ladder/gate credit."""
from tc1154_campaign import *

def main():
    clock('stage1_incremental_development_before');truth=read(G/'answers/development0.json');base=read(G/'inputs/development0.json')
    base['crib']=truth['source']['plaintext'];rows=[]
    modes=[('knownkey',60,dict(fixed_key=truth['key'])),('unknownkey',300,{}),('known_actions',60,dict(fixed_T=truth['key']['T'])),('known_naming',120,dict(fixed_q=truth['key']['q']))]
    for name,cap,extra in modes:
        clock('stage1_development_component_before',component=name)
        p=dict(base,cap=cap,**extra);ip=G/f'inputs/development_native1_{name}.json';op=G/f'outputs/development_native1_{name}.json';assert not ip.exists();write(ip,p)
        r,receipt=child('tc1154_native',[ip,op],cap+5,op,f'development_native1_{name}')
        row=dict(component=name,status=r['status'],seconds=r['seconds'],nodes=r.get('nodes',r.get('progress',{}).get('nodes')),progress=r.get('progress',{}),input=pin(ip),output=pin(op),receipt=receipt)
        rows.append(row);write(R/'DEVELOPMENT_NATIVE1154.json',dict(status='IN_PROGRESS',rows=rows,implementation=pin(ROOT/'scripts/tc1154_native.cpp')))
        print('DEVELOPMENT',name,r['status'],r['seconds'],row['nodes'],flush=True)
        if name=='knownkey':
            assert r['status']=='SAT','SUPPLIED_KEY_CONTROL_FAILED'
            write(R/'DEVELOPMENT_KNOWNKEY1154.json',row)
        assert r['status'] not in ('UNSAT','ERROR'),('FAILED_CONTROL_DEVELOPMENT_POSITIVE',name,r['status'])
        clock('stage1_development_component_checkpoint',component=name,status=r['status'])
    write(R/'DEVELOPMENT_NATIVE1154.json',dict(status='COMPLETE',rows=rows,implementation=pin(ROOT/'scripts/tc1154_native.cpp'),source='TRAINrolebookonly; one exposed development packet, reused components earn no fresh recovery credit.'))
    clock('stage1_incremental_development_checkpoint')

if __name__=='__main__':main()
