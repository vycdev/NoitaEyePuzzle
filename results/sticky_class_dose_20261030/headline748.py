import pathlib,json
P=pathlib.Path(__file__).resolve().parent
z=json.loads((P/'MAIN.json').read_text());out={'label':z['label'],'arms':{}}
for a in z['row_order']:
 if a.endswith('_NULL') or a+'/all' not in z['groups']:continue
 r=z['groups'][a+'/all'];d={f:[r[f]['median'],r[f]['median_exact95']] for f in ('S2','E8','R','J','M','mean_class','classes_above5')};d['mean_total']=r['total']['mean'];d['C5']=r['C5'];d['C5_b']=r['C5_b'];d['E']=r['E'];d['Omega']=[r['Omega']['median'],r['Omega_band']];d['bins']=[[x['median'],x['median_exact95']] for x in r['occupancy']];d['floors']={f:r['floors'][f]['hit'] for f in r['floors']};d['runs13']=r['runs13']
 if a in z['arms']:
  t=z['arms'][a]['all'];d['paired_J']=t['paired_J'];d['C5_vsK0']=t['paired_C5_K0'];d['C5_vsnull']=t['paired_C5_own_null'];d['lower95']=t['primitives']['difference_lower95'];n=z['groups'][a+'_NULL/all'];d['null_C5']=n['C5'];d['null_E']=n['E'];d['T_overshoot']=r['overshoot_within_corner']
 out['arms'][a]=d
print(json.dumps(out,indent=2))
