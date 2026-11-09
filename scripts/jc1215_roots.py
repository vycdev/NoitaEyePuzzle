"""Locate parent root failures; compare only existing Eye counters."""
from jc1215_engine import *
FIELDS=['status','global_settings','alias_skips','prefilter_tested','prefilter_rejected','relaxation_survivors','nodes','branches','memo_hits']
def roots(name='M1_BEATTY17'):
    clock('stage2_roots_'+name);watch(True);publication()
    cfg=next(x for x in read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json')['runtime']['designs'] if x['name']==name)
    old=read(JOB/f'calls/eye_{name}.json');rows=[]
    parents=read(JOB/f'calls/parent_{name}.json');assert parents['status']=='PASS' and len(parents['parents'])==4
    for i,p in enumerate(parents['parents']):
        frozen=read(JOB/f'calls/eye_{name}_null{i}.json')
        tag='ROOT_'+name+'_PARENT'+str(i)
        o=call(dict(config=cfg,ct=p['ct']),420,tag,True)
        same={f:o.get(f)==frozen.get(f) for f in FIELDS}
        rows.append(dict(parent=i,tag=tag,frozen=frozen,instrumented=o,same_frozen_counters=same,exact_counter_agreement=all(same.values())))
        dump('ROOT_LOCATION1215_'+name,dict(utc=utc(),Eye_existing_receipt=old,parents=rows,Eye_bytes_opened=0,Eye_first_empty_constraint='NOT_OBSERVED: frozen Eye receipt has no cell-level trace, and this step forbids Eye-byte replay',Eye_stage='offset domain/Hall pruning before exact plaintext DFS' if old['branches']==0 and old['nodes']>0 else 'see counters',same_counts_as_parents=all(all(old.get(f)==r['frozen'].get(f) for f in FIELDS) for r in rows),same_stage_as_parents=all(r['frozen']['branches']==0 and r['frozen']['nodes']>0 for r in rows),root_depth_definition='Offset search nodes are not plaintext DFS branches or certified first-death cells.'))
    clock('stage2_roots_complete_'+name);checkpoint('root location '+name+' Eye metadata and four parent traces')
    summaries={}
    for p in R.glob('ROOT_LOCATION1215_M1_*.json'):
        a=read(p);summaries[p.stem]=dict(receipt=pin(p),same_stage=a['same_stage_as_parents'],same_counts=a['same_counts_as_parents'],parent_replays=len(a['parents']),exact_counter_agreement=sum(r['exact_counter_agreement'] for r in a['parents']))
    dump('ROOT_LOCATION1215',dict(utc=utc(),designs=summaries,Eye_bytes_opened=0))
if __name__=='__main__':roots(sys.argv[1] if len(sys.argv)>1 else 'M1_BEATTY17')
