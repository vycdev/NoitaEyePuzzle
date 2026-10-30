import json,pathlib,os
D=pathlib.Path(os.environ.get('CENSUS729_REBUILD_ROOT',pathlib.Path(__file__).resolve().parent));z=json.loads((D/'CENSUS.json').read_text());roles=['K0','PAIR_CAGE','PAIR_HINGE'];out=['|Role|n|joint|corner|E|floor failures P/X/C/NC/T|S2 below/inside/above|early / next failures|first failures|','|---|---:|---:|---:|---:|---|---|---|---|']
def line(role,x):
 f=x['fail'];return '|'+ '|'.join(map(str,[role,x['n'],x['joint'],x['corner'],x['E'],'/'.join(str(f.get(k,0)) for k in ['passages','extras','closures','noncommuting','triangle_agreements']),'/'.join(map(str,x['s2'])),str(f.get('early',0))+'/'+str(f.get('next',0)),json.dumps(x['first'],sort_keys=True,separators=(',',':'))]))+'|'
for a in roles:out.append(line(a+' full',z['full'][a]))
for a in roles:
 for role in (a,a+'_NULL'):out.append(line(role+' matched',z['matched']['all'][role]))
out+=['','|Role|Event|00|01|10|11|Original minus null; block bootstrap 95%|','|---|---|---:|---:|---:|---:|---|']
for a in roles:
 for ev in ('joint','corner','early','next'):
  t=z['transitions']['all'][a][ev];b=z['bootstrap']['all'][a][ev];out.append('|'+ '|'.join(map(str,[a,ev,*[t[f'{i}{j}'] for i in (0,1) for j in (0,1)],str(b['difference'])+' '+str(b['percentile95'])]))+'|')
(D/'TABLES.md').write_text('\n'.join(out)+'\n')
