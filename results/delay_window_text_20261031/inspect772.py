print('772_TABLE_INSPECTION_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import json,time,pathlib
D=pathlib.Path(__file__).resolve().parent;z=json.loads((D/'MAIN_TABLES.json').read_text());out={}
for a in['R63_B3','K0_W1','K0_F1','R63_B3_NULL','R63_W2','K0_B3']:
 g=z['groups'][a+'/all'];out[a]=dict(n=g['n'],largest=g['scalar']['largest'],n5=g['scalar']['n5'],short_survival=g['short_survival'],MF=g['events']['MF'],CMm5=g['events']['CMm5'])
print(json.dumps(out,sort_keys=True),flush=True)
print(json.dumps(dict(event='772_TABLE_INSPECTION_DONE',own_cpu_seconds=time.process_time())),flush=True)
