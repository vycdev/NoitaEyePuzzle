import json,pathlib,numpy as np
D=pathlib.Path(__file__).resolve().parent
rows=json.loads((D/'generated/main.json').read_text());rng=np.random.default_rng(606006);out={}
for lang in ('en','fi'):
 for law in ('WORD4','PHRASE'):
  r=[x for x in rows if x['lang']==lang and x['law']==law and 'results' in x and all(x['results'][a]['eligible'] for a in ('lexical','character'))]; d={}
  for metric in ('Lmax','N4','N8','RF','postLmax'):
   z=[x for x in r if all(x['results'][a][metric] is not None for a in ('lexical','character'))];v=np.array([x['results']['lexical'][metric]-x['results']['character'][metric] for x in z]);boot=rng.choice(v,(20000,len(v)),replace=True).mean(axis=1) if len(v) else []
   d[metric]={'paired_n':len(v),'mean_lexical_minus_character':float(v.mean()) if len(v) else None,'whole_group_bootstrap95':np.quantile(boot,[.025,.975]).tolist() if len(v) else None}
  out[lang+'_'+law]=d
(D/'DIFFERENCES.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
