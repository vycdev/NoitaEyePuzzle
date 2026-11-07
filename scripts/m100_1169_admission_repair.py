"""Implementation repair replay; retain initial receipts and keys/seeds."""
from m100_1169_common import *
from m100_1169_stage1 import run_control

def main():
    clock('stage1_serialization_repair_start');x=read(R/'KILL_TABLE1169.json')
    for i,row in enumerate(x['rows']):
        if row['id'] not in ('TRIADIC17','CUTEX13'):continue
        name=row['id'];p=G/f'admission/{name}_result_repair.json';m=run_control('scripts/m100_1169_admission.py',[name,p],'admission_repair_'+name)
        assert m['final']['reason']=='EXIT',m
        x['rows'][i]=read(p)
    x['admitted']=[r['id'] for r in x['rows'] if r['status']=='ADMITTED'];x['deaths']=dict(collections.Counter(r['first_death'] for r in x['rows'] if r.get('first_death')))
    write(R/'KILL_TABLE1169.json',x);clock('stage1_repair_complete',admitted=x['admitted']);checkpoint('stage1 catalogue serialization repair and same-seed admission replay')
if __name__=='__main__':main()
