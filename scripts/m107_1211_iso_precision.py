"""Audit exact isomorph/border erasure against the parent-preserved superset."""
from m107_1211_common import *
from m107_1211_contrast import detect
from m107_1211_stage1 import data_text
from m107_1211_models import designs,draw,encode

def main():
 began=time.monotonic();clock('iso_precision_start');pack=read(G/'inputs/core_packets.json');ct=pack['packets']['Eye_PFXWORD7']['ct'];hits=detect(ct);assert len(hits)==18;exact=[set()for _ in L]
 for h in hits:
  for b,s in[(h['i'],h['s']),(h['j'],h['u'])]:exact[b].update(t for t in range(max(49,s-1),min(L[b],s+h['n']+1)))
 coarse=[set(v)for v in pack['skip_isomorph_border']];assert all(a<=b for a,b in zip(exact,coarse));extras=[sorted(b-a)for a,b in zip(exact,coarse)];skip=[sorted(v)for v in exact];write(G/'inputs/exact_iso_mask.json',dict(hits=hits,exact=skip,coarse_extra_short_fragments=extras))
 meta=dict(utc=utc(),detected_windows=len(hits),exact_mask=skip,coarse_extra_short_fragments=extras,extra_cells=sum(map(len,extras)),coarse_is_a_relaxation_of_exact=True,proof='The parent constructor records only unlocked runs of length>=5. Their complement includes explicit fixed isomorph/border cells plus any shorter nonpermutable unlocked fragments. Erasing the superset is weaker than erasing only exact isomorph/border cells. A rejection under the weaker filter implies rejection under the exact erasure; a legal key surviving the full filter also survives every erasure. All actual target accesses here use only the already exposed1209packet/parents and their frozen18window detector, with no key/plaintext fit.')
 if not any(extras):dump('EXACT_ISOMORPH_ABLATION1211',meta|dict(status='IDENTICAL_MASK_ALREADY_EXHAUSTED',rows=[r for r in read(R/'CORE1211.json')['rows']if r['mode']==8]));return
 # Run the exact requested component in addition to the proved monotone bound.
 # The fresh source-free control cohort is the same200host seeds used in the
 # primary variant audit; no packet/source/solver is selected by these outcomes.
 cfg=designs(2)[0];batch=[]
 for i in range(200):
  seed=1211000000+i;rng=random.Random(seed);pt=[[rng.randrange(27)for _ in range(n)]for n in L];key,sig=draw(seed+100000,cfg);cc=encode(cfg,key,sig,pt);batch.append('8\n'+data_text(dict(config=cfg,ct=cc,supplied=key,sigma=sig),30,skip))
 ip=G/'inputs/exact_iso_positive.txt';ip.write_text('200\n'+''.join(batch));jobs=[('exact_iso_positive',[str(G/'core'),str(ip),str(G/'outputs/exact_iso_positive.jsonl'),'-1'],90)]
 for n,spec in pack['packets'].items():
  tag='exact_iso_'+n;p=G/f'inputs/{tag}.txt';p.write_text(data_text(spec,165,skip));jobs.append((tag,[str(G/'core'),str(p),str(G/f'outputs/{tag}.json'),'8'],170))
 resources=wave(jobs,'exact_isomorph_only_ablation');positive=[json.loads(v)for v in(G/'outputs/exact_iso_positive.jsonl').read_text().splitlines()];assert len(positive)==200 and all(x['status']=='SURVIVES'for x in positive);rows=[];retry=[]
 for tag,cmd,cap in jobs[1:]:
  o=read(Path(cmd[2]));rows.append(dict(tag=tag,**o))
  if o['status']=='CAPPED':
   assert o['reject']+o['cache']==o['trials']-1;spec=pack['packets'][tag[len('exact_iso_'):]];p=G/f'inputs/{tag}_resume.txt';p.write_text(data_text(spec,50,skip));retry.append((tag+'_resume',[str(G/'core_resume'),str(p),str(G/f'outputs/{tag}_resume.json'),'8',str(o['trials']-1)],55))
 if retry:
  resources.update(wave(retry,'exact_iso_remaining_certified_tuples'))
  for tag,cmd,cap in retry:
   r=next(r for r in rows if r['tag']+'_resume'==tag);out=read(Path(cmd[2]));initial=dict(r);assert out['status']=='REJECTS_ALL';assert out['resume_skip']==initial['trials']-1;assert out['reject']+out['cache']+initial['reject']+initial['cache']==6533760;r.update(out);r['seconds']=initial['seconds']+out['seconds'];r['initial_capped']=initial
 assert all(r['status']=='REJECTS_ALL'and r['trials']==6533760 for r in rows)
 events=[json.loads(v)for v in(R/'CLOCK1211.jsonl').read_text().splitlines()];start=next(e['awake_seconds']for e in events if e['stage']=='stage1');end=next(e['awake_seconds']for e in events if e['stage']=='stage1_complete');extra=time.monotonic()-began;assert end-start+extra<3600,'CUMULATIVE_STAGE1_TIME_LIMIT'
 dump('EXACT_ISOMORPH_ABLATION1211',meta|dict(status='EXACT_COMPONENT_EXHAUSTED',rows=rows,positive_cases=200,positive_all_survive=True,late_verification=True,original_stage1_seconds=end-start,additional_seconds=extra,cumulative_stage1_seconds=end-start+extra,resources=resources,scientific_effect='The earlier superset-erasure result already implied this rejection by monotonicity. The exact component-only execution now also completes. No core label, selected design, gate, decoder, budget or actual-input call changes. Original coarse receipts remain preserved.'))
 clock('iso_precision_complete');checkpoint('exact isomorph-only component verification preserving coarse receipts')
if __name__=='__main__':main()
