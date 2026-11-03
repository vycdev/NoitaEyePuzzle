"""Sealed two-plant/two-null, one-symbol pilots for all84 frozen cells."""
from dnam961_native import *
from dnam961_sources import natural,BOOKS
from dnam961_parents import standin,structural
from dnam961_groups import physical_class,verify_groups
import concurrent.futures,multiprocessing

def worker(task):
 cell,kind,i=task;ident=cell['cell'];name=f'{ident}_{kind}{i}';inp=read(G/f'pilot/inputs/{name}.json');e=LayoutEngine(cell['A']);out=e.search(inp['ciphertext'],cell['rule'],cell['layout'],fixed=inp['fixed'],cap=12);p=G/f'pilot/outputs/{name}.json';write(p,out)
 return dict(cell=ident,kind=kind,index=i,input=str((G/f'pilot/inputs/{name}.json').relative_to(R)),answer=str((G/f'pilot/answers/{name}.json').relative_to(R)),output=str(p.relative_to(R)),output_sha256=sha(p),seconds=out['seconds'],production_calls=out['production_calls'])
def run():
 workers=clock('stage2_pilots_before');start=time.monotonic();assert read(R/'ENGINE_EQUIVALENCE.json')['label']=='PASS';cells=read(R/'CELLS.json')['cells'];ph=Physical();tasks=[]
 write(R/'PILOT_FREEZE.json',dict(cells_sha256=sha(R/'CELLS.json'),engine_equivalence_sha256=sha(R/'ENGINE_EQUIVALENCE.json'),seedbase=961100000,books_sha256=sha(R/'SOURCES.json'),cases='2 natural plants/2 independent synthetic-parent block-preserving nulls per cell; w[0] revealed only on plants, null w[0] uniform independent; 12s per search',selection='lexicographic q then word then multiplier/offset, no answer preference',pilot_tight='plants retained and selected >=98%; all alternatives certified equivalent by exact independent re-encryption; unique recovered plaintext requires exact; nulls have zero legal keys, exhaustive required',sealing='all336 outputs sealed before grading; input-only worker reads no answer files',frozen_utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 for ci,cell in enumerate(cells):
  A=cell['A'];rule=cell['rule'];layout=cell['layout'];ident=cell['cell']
  for kind in ['PLANT','NULL']:
   for i in range(2):
    seed=961100000+ci*1000+(0 if kind=='PLANT'else 200)+i*10;name=f'{ident}_{kind}{i}';rng=random.Random(seed);k=key(seed+1,A)
    if kind=='PLANT':
     pt,prov=natural(A,BOOKS[A][i],seed);q=rng.choice(parameters(layout));ct=ph.encrypt(A,rule,pt,k,layout,q);answer=dict(key=k,q=list(q),plaintext=pt,provenance=prov)
    else:parent=standin(seed,{});ct,cert=structural(parent,seed+1,{});answer=dict(parent=parent,certificate=cert)
    write(G/f'pilot/inputs/{name}.json',dict(ciphertext=ct,A=A,rule=rule,layout=layout,fixed=[k[0]]+[-1]*5,seed=seed));write(G/f'pilot/answers/{name}.json',answer);tasks.append((cell,kind,i))
 seals=[]
 with concurrent.futures.ProcessPoolExecutor(max_workers=workers,mp_context=multiprocessing.get_context('spawn'))as pool:
  for out in pool.map(worker,tasks):
   seals.append(out)
   if len(seals)%16==0:print(canon(dict(pilot_outputs_sealed=len(seals),of=len(tasks),elapsed_seconds=time.monotonic()-start)),flush=True)
 write(R/'PILOT_SEAL.json',dict(outputs=seals,all_outputs_sealed_before_grade=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 # Native measured durations + conservative setup/controller/worker init cost.
 charge('stage2_all_pilots',time.monotonic()-start,workers);clock('stage2_pilots_checkpoint',outputs=len(seals))

def grade():
 clock('stage2_pilot_grade_before');start=time.monotonic();ph=Physical();rows=[]
 for ci,cell in enumerate(read(R/'CELLS.json')['cells']):
  rr=[]
  for sr in read(R/'PILOT_SEAL.json')['outputs']:
   if sr['cell']!=cell['cell']:continue
   assert sha(R/sr['output'])==sr['output_sha256'];inp=read(R/sr['input']);ans=read(R/sr['answer']);out=read(R/sr['output']);hits=out['hits'];texts={digest(h['plaintext'])for h in hits}
   grouped={}
   for h in hits:
    sig=(tuple(h['q']),physical_class(cell['rule'],cell['layout'],h['q'],h['key']))
    if sig not in grouped:grouped[sig]=dict(h,group_keys=[])
    grouped[sig]['group_keys'].append(h['key'])
   verify_groups(dict(hits=list(grouped.values())),cell['A'],cell['rule'],cell['layout'],inp['ciphertext'],ph)
   if sr['kind']=='NULL':
    rebuilt,certificate=structural(ans['parent'],ans['certificate']['seed'],{})
    assert rebuilt==inp['ciphertext'],'NULL_CERTIFICATE_REPLAY'
   chosen=min(hits,key=lambda h:(h['q'],h['key']))if hits else None
   ratio=out['fulltotal']/out['total']if out['total']else cell['A'];forecast=(out['seconds']*out['total']/max(1,out['covered'])*ratio*1.5+2)if out['total']else out['seconds']*1.5+2
   r=dict(kind=sr['kind'],index=sr['index'],keys=len(hits),texts=len(texts),capped=out['capped'],seconds=out['seconds'],total=out['total'],covered=out['covered'],fulltotal=out['fulltotal'],forecast_seconds=forecast,output_sha256=sr['output_sha256'])
   if sr['kind']=='PLANT':
    right=sum(a==b for a,b in zip(sum(chosen['plaintext'],[]),sum(ans['plaintext'],[])))if chosen else 0
    # q aliases have canonical emitted q; key/text retain the planted physical deck.
    retained=any(h['key']==ans['key']and h['plaintext']==ans['plaintext']and deck(cell['layout'],h['key'][:6],h['q'],h['key'][6],h['key'][7])==deck(cell['layout'],ans['key'][:6],ans['q'],ans['key'][6],ans['key'][7])for h in hits)
    r.update(correct=right,planted_retained=retained,tight=right>=1007 and(len(texts)>1 or right==1027),equivalence_certified=bool(hits))
   rr.append(r)
  plants=[x for x in rr if x['kind']=='PLANT'];nulls=[x for x in rr if x['kind']=='NULL'];f=max(x['forecast_seconds']for x in rr)
  label='DEFERRED_TO_SLOT'if f>1500 else'NULL_ACCEPTS'if any(x['keys']for x in nulls)else'PILOT_FAILS'if not all(x['planted_retained']for x in plants)else'PILOT_LOOSE'if any(x['capped']for x in rr)or not all(x['tight']for x in plants)else'NEW'
  rows.append(dict(**{k:cell[k]for k in ['cell','rule','layout','A']},label=label,pilot_pass=label=='NEW',gate_search_forecast_seconds=f,eye_search_forecast_seconds=f,gate8_eye5_machine_seconds=13*f,rows=rr))
 write(R/'PILOTS.json',dict(cells=rows,seal_sha256=sha(R/'PILOT_SEAL.json'),all_outputs_sealed_before_grade=True,counts=dict(collections.Counter(x['label']for x in rows))))
 charge('stage2_grade',time.monotonic()-start);clock('stage2_pilot_grade_checkpoint',counts=dict(collections.Counter(x['label']for x in rows)))
if __name__=='__main__':{'run':run,'grade':grade}[sys.argv[1]]()
