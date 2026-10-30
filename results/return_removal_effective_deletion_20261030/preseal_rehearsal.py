#!/usr/bin/env python3
"""Exercise a mask-first fixture and complete inference/table/report rebuild.

This is a fixture rehearsal only. It cannot retrospectively seal pilot masks.
"""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import hashlib, importlib.util, json, pathlib, tempfile, datetime, time
P=pathlib.Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('frozen376',P/'run.py'); x=importlib.util.module_from_spec(spec); spec.loader.exec_module(x)
G=P/'generated'/'preseal_fixture'; G.mkdir(parents=True,exist_ok=False)
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def render(result,summary):
 if result['status']=='undefined': branch='undefined'
 elif result['pass']: branch='PASS'
 else: branch='STOP'
 return {'branch':branch,'n':result.get('n'), 'p_mw':result.get('mw_p'), 'p_sign':result.get('sign_p'), 'detection':result.get('detections'), 'table':summary}
def fake(v,iv):return {'score':{'status':'ok','A':[v,v/2], 'ratio':[None,None]},'intervention':{'status':'ok','A':[iv,iv/2], 'ratio':[None,None]}}
def main():
 t=time.monotonic(); x.clock('preseal fixture before stage')
 # Synthetic small unequal arrays with nine full-shaped messages, no actual cohort scores.
 S=[[0]+[(i+7*j)%83 for i in range(1,x.OPEN[j]+5+j)] for j in range(9)]
 fixture={'trial':376000001,'S':S}; R,U,E=x.sets(S)
 masks=x.masks(U,E,376010000); frozen={'fixture_hash':digest(fixture),'opening':x.OPEN,'R':[sorted(a) for a in R],'U':[sorted(a) for a in U],'E':[sorted(a) for a in E],'masks':masks,'seed':376010000}
 x.dump(G/'fixture.json',fixture); x.dump(G/'masks.json',frozen)
 seal={'fixture':x.sha(G/'fixture.json'),'masks':x.sha(G/'masks.json'),'frozen_scorer':x.sha(P/'run.py'),'helper':x.sha(P/'preseal_rehearsal.py'),'sealed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()}
 x.dump(G/'SEAL.json',seal)
 # The scorer only receives mask records that have already been serialized and sealed.
 f=json.loads((G/'fixture.json').read_text()); m=json.loads((G/'masks.json').read_text()); assert digest(f)==m['fixture_hash'] and x.sha(G/'masks.json')==seal['masks']
 assert (m['R'],m['U'],m['E'])==tuple([[sorted(z) for z in w] for w in x.independent_sets(f['S'])])
 assert m['masks']==x.masks([set(z) for z in m['U']],[set(z) for z in m['E']],m['seed'])
 value=x.score(f['S'],[set(z) for z in m['E']],m['masks'],True); assert value['status']=='ok'
 x.dump(G/'fixture_score.json',value)
 # Rehashing a mutated mask cannot bypass comparison against deterministic generation.
 bad=json.loads(json.dumps(m)); bad['masks'][0][0]=[999]; bad_hash=digest(bad)
 assert bad_hash!=digest(m) and bad['masks']!=x.masks([set(z) for z in bad['U']],[set(z) for z in bad['E']],bad['seed'])
 a=[fake(10+i/100,0) for i in range(64)]; b=[fake(i/100,0) for i in range(64)]
 # Scores deliberately constructed to cover report branches; these are not pilot observations.
 with tempfile.TemporaryDirectory(dir=G) as td:
  td=pathlib.Path(td); outputs={}
  for branch,aa,bb in [('PASS',a,b),('STOP',a,a),('undefined',[dict(r) for r in a],b)]:
   if branch=='undefined': aa[0]={'score':{'status':'undefined'},'intervention':{'status':'undefined'}}
   inf=x.inference(aa,bb,None,1000,1); table=None if branch=='undefined' else x.summaries([aa,bb]); report=render(inf,table); assert report['branch']==branch
   x.dump(G/(branch+'.json'),{'inference':inf,'report':report})
   record=json.loads((G/(branch+'.json')).read_text()); assert render(record['inference'],record['report']['table'])==record['report']
   x.dump(td/(branch+'.json'),record); assert json.loads((td/(branch+'.json')).read_text())==record; outputs[branch]=x.sha(td/(branch+'.json'))
 x.dump(P/'PRESEAL_REHEARSAL.json',{'status':'PASS','scope':'artificial fixture only; no pilot or main packet scored','pre_score_fixture_and_masks_sealed':True,'all_200_fixture_scores_pair_oracle':True,'rehashed_mask_rejected':True,'full_n_report_branches_rebuilt':outputs,'seconds':time.monotonic()-t,'binding_limit':'pilot scores existed before actual pilot mask records were sealed; cannot repair temporal order'})
 x.clock('preseal fixture after stage')
if __name__=='__main__':main()
