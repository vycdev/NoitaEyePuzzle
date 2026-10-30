"""Export compact real rejection witnesses, then replay literal consumers."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import pathlib,json,collections
import literal601 as V
P=pathlib.Path(__file__).resolve().parent
out=[];counts={}
for stage in ['pilot','main']:
 stats=collections.Counter()
 with (P/'generated'/stage/'raw.jsonl').open() as f:
  for line in f:
   q=json.loads(line)
   if q.get('family')!='K0' or not q['arm'].startswith('KINP-U-'):continue
   ref=q['kin_reference'];planning=q.get('planning',{});stats[q['arm']+'_accepted']+=1;stats[q['arm']+'_proposals']+=planning.get('attempts',1)
   for reject in planning.get('rejected',[]):
    ee,nn,ff=V.constraints(ref,reject['entries']);c={'equality':[{'a':a,'b':b} for a,b in ee],'inequality':[{'a':a,'b':b} for a,b in nn],'fixed':[{'at':a,'value':v} for a,v in ff.items()]};cert=reject['certificate'];assert V.certificate(c,cert);stats[q['arm']+'_certified_rejections']+=1
    # Keep every short certificate with only the equality edges it actually cites.
    ix=sorted({s['equality_index'] for key in ['path','left_path','right_path'] for s in cert.get(key,[])});mapping={v:i for i,v in enumerate(ix)};cc=json.loads(json.dumps(cert))
    for key in ['path','left_path','right_path']:
     for s in cc.get(key,[]):s['equality_index']=mapping[s['equality_index']]
    small={'equality':[c['equality'][i] for i in ix],'inequality':[],'fixed':[]}
    if 'inequality_index' in cc:small['inequality']=[c['inequality'][cc['inequality_index']]];cc['inequality_index']=0
    for key in ['left','right']:
     if key in cc:small['fixed'].append(cc[key])
    assert V.certificate(small,cc)
    out.append(dict(stage=stage,trial=q['trial'],arm=q['arm'],proposal=reject['attempt'],constraints=small,certificate=cc))
 counts[stage]=dict(stats)
p=P/'LAYOUT_REJECTION_CERTIFICATES.json';p.write_text(json.dumps({'status':'PASS','counts':counts,'witnesses':out},sort_keys=True,separators=(',',':'))+'\n')
# Parse actual export and consume again, without importing any producer implementation.
x=json.loads(p.read_text());assert all(V.certificate(z['constraints'],z['certificate']) for z in x['witnesses']);print(json.dumps({'certificates':len(out),'counts':counts}))
