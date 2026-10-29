import json,pathlib,sys,collections,time,hashlib,datetime,shutil
sys.dont_write_bytecode=True
import rebuild as r
R=r.R;G=r.G
r.clock('comparison_validation_start')
rows=r.read('main'); independent=[json.loads(x) for x in (G/'main_independent.jsonl').read_text().splitlines()]; selected={r.key(x) for x in rows}; src=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029/generated/main_closed.jsonl')
producer=[]
for line in src.open():
 x=json.loads(line)['row']
 if r.key(x) in selected:
  h=[]
  for p in x['H']:
   assert p['end']==p['start']+p['length'] and p['other_end']==p['other_start']+p['length'] and p['offset']==p['other_start']-p['start']
   h.append([p['i'],p['j'],p['start'],p['other_start'],p['length'],sorted(p['arrows'])])
  producer.append({'trial':x['trial'],'arm':x['arm'],'control':x['control'],'language':x['language'],'spans':sorted(h)})
assert len(producer)==128
out=r.report(independent,producer); b={r.key(x):x for x in producer}; inp={r.key(x):x for x in rows};group=collections.defaultdict(lambda:{'records':0,'independent_spans':0,'producer_spans':0,'different_records':0,'missing':0,'extra':0});examples=[]
for x in independent:
 k=r.key(x); y=b[k];S=inp[k]['S'];a={json.dumps(z,separators=(',',':')) for z in x['spans']};p={json.dumps(z,separators=(',',':')) for z in y['spans']};g=group[(x['language'],x['arm'],'null' if x['control'] else 'original')];g['records']+=1;g['independent_spans']+=len(a);g['producer_spans']+=len(p);g['different_records']+=a!=p;g['missing']+=len(p-a);g['extra']+=len(a-p)
 if a!=p and len(examples)<5:examples.append({'identity':k,'producer_only':[json.loads(z) for z in sorted(p-a)[:1]],'independent_only':[json.loads(z) for z in sorted(a-p)[:1]]})
 for i,j,u,v,n,ar in x['spans']:
  A=S[i][u:u+n];B=S[j][v:v+n];assert len(A)==len(B)==n and r.valid(A,B) and ar==[list(z) for z in sorted(set(zip(A,B)))]
  assert all((A[t]==A[q])==(B[t]==B[q]) for t in range(n) for q in range(t))
summary={'status':'AGREEMENT' if not out.get('error') and not out['differences'] else 'DISAGREEMENT','comparison':out,'by_cell':{'/'.join(k):v for k,v in sorted(group.items())},'examples':examples,'kernel_witnesses':sum(len(x['spans']) for x in independent),'null_invariants':r.nullcheck(rows,independent)}
(R/'COMPARISON.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
# Rebuild report from independently serialized complete sets in an empty owned directory.
d=G/'clean_rebuild';shutil.rmtree(d,ignore_errors=True);d.mkdir();(d/'independent.json').write_text(json.dumps(independent,sort_keys=True));(d/'producer.json').write_text(json.dumps(producer,sort_keys=True));rebuilt=r.report(json.loads((d/'independent.json').read_text()),json.loads((d/'producer.json').read_text()));assert rebuilt==out
(R/'REBUILD.json').write_text(json.dumps({'empty_directory':str(d),'report_equal':True,'records':len(independent),'producer_adapter':'post-seal conversion of H endpoints/arrows to frozen tuple schema'},indent=2)+'\n')
count=r.replay(rows);assert count==64
(R/'PHYSICAL.json').write_text(json.dumps({'originals':count,'characters':sum(sum(map(len,x['S'])) for x in rows if not x['control'])},indent=2)+'\n')
r.clock('comparison_validation_checkpoint')
