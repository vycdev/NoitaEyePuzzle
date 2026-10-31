print('772_BRIEF_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import json,pathlib,time
D=pathlib.Path(__file__).resolve().parent
z=json.loads((D/'MAIN_TABLES.json').read_text())
for a in ['R63_B3','K0_W1','K0_F1','K0_B3','R63_W2','R63_B3_NULL']:
 g=z['groups'][a+'/all'];e=g['events'];print(a,g['n'],'PMRJ',[g['scalar'][f]['median']for f in ['passages','merged_windows','R','J']],'RUN/joint/bin1',[e['RUN5']['count'],e['joint']['count'],g['gates']['bin1']['count']],'events',{f:(e[f]['count'],e[f]['exact95'])for f in ['CM','CM5','CM5F','NOBIN5F']},flush=True)
for a in ['K0_W1','K0_F1','K0_B3','R63_W2','R63_B3_NULL']:
 p=z['comparisons']['R63_B3:'+a+'/all'];print('PAIRED',a,{f:{k:p[f][k]for k in ['n','n10','n01','p_R','p_K']}for f in ['CM','CM5','CM5F','NOBIN5F']},flush=True)
p=z['comparisons']['K0_W1:R63_W2/all'];print('FRESH_K0_R63',{f:{k:p[f][k]for k in ['n10','n01','p_R','p_K']}for f in ['RUN5','FS5','NOBIN5F','CM5F']},flush=True)
print(json.dumps(dict(event='772_BRIEF_DONE',own_cpu_seconds=time.process_time())),flush=True)
