"""Authenticate and inventory first; reconstruct outcomes only in a later stage."""
from common_253 import *
import argparse

SOURCES=[(2,'tc_late_onset','confirm'),(4,'tc_be3_redteam','confirm'),(14,'tc_leak_m_screen','screen'),(2,'marathon13','screen'),(2,'marathon13','confirm'),(6,'tb3_fresh_shape_marginals','main')]

def sourcepath(lane,source,phase,kind):
    return Path('/Users/vycdev/code/NoitaEyePuzzle'+('-lane'+str(lane) if lane!=1 else ''))/f'results/{source}_20261029/generated/{phase}_{kind}.jsonl'

def load_packets():
    closure=read(OUT/'INPUT_CLOSURE.json')
    for x in closure['files']:check_pin(x)
    result={}
    cohorts={x['cohort']:x for x in read(CAN/'COHORT_INVENTORY.json')}
    for lane,source,phase in SOURCES:
        scores={identity(s):s for s in lines(sourcepath(lane,source,phase,'scores'))}
        for q in lines(sourcepath(lane,source,phase,'packets')):
            if source=='tb3_fresh_shape_marginals':q['stage']='fresh'
            c=cid(source,q)
            if c not in cohorts:continue
            uid=c+'|'+str(q['trial']);assert uid not in result
            s=scores[identity(q)];assert s['book']==q['book'] and s['language']==q['language']
            result[uid]=(q,s)
    for q in lines(TB/'generated/main_v2_packets.jsonl'):
        if q['id']!='TB3':continue
        assert q['stage']=='main_v2';uid=TBID+'|'+str(q['trial']);assert uid not in result
        result[uid]=(q,None)
    # Companions live in the same sealed container but are discarded before all analysis.
    scores={s['trial']:s for s in lines(TB/'generated/main_v2_scores.jsonl') if s['id']=='TB3'}
    for uid,(q,s) in list(result.items()):
        if uid.startswith(TBID):result[uid]=(q,scores[q['trial']])
    assert len(result)==3456
    return result

def inventory():
    checkpoint('authentication_and_unit_inventory_before')
    pins=[]
    # Exact task-named receipts, definitions actually inspected, and completed status only.
    paths=[CAN/n for n in ['COHORT_INVENTORY.json','INPUT_PINS.json','GENERATED_MANIFEST.json','REUSE_SUMMARY.json','DEFINITIONS.md','counters.py','run.py']]
    paths += [ROOT/'notes/CANONICAL_SAVED_CARD_CENSUS_20261029.md',ROOT/'notes/TB3_FRESH_ONSET_BASELINE_20261029.md']
    paths += [TB/n for n in ['GENERATED_MANIFEST_V2.json','CLOSED_OUTPUT_SEAL_V2.json','PROTOCOL_V2.json','PIPELINE_SEAL_V2.json','FINAL_STATUS_V2.json']]
    for p in paths:pins.append(digest(p))
    manifest=read(CAN/'GENERATED_MANIFEST.json')['files']
    for name in ['RESCORED.jsonl','ROW_INVENTORY.json','REUSE_GROUPS.json']:
        x=next(x for x in manifest if x['path'].endswith('/'+name));actual=digest(CANB/name)
        assert (x['bytes'],x['sha256'])==(actual['bytes'],actual['sha256']);pins.append(actual)
    original={x['path']:x for x in read(CAN/'INPUT_PINS.json')}
    for lane,source,phase in SOURCES:
        for kind in ('packets','scores'):pins.append(check_pin(original[str(sourcepath(lane,source,phase,kind))]))
    seal=read(TB/'CLOSED_OUTPUT_SEAL_V2.json')['files'];gm=read(TB/'GENERATED_MANIFEST_V2.json')['files']
    for name in ['main_v2_jobs.json','main_v2_packets.jsonl','main_v2_scores.jsonl']:
        x=next(x for x in seal if x['path'].endswith('/'+name));actual=check_pin(x)
        alt=next(x for x in gm if x['path'].endswith('/'+name));assert (alt['sha256'],alt['bytes'])==(actual['sha256'],actual['bytes']);pins.append(actual)
    assert read(TB/'FINAL_STATUS_V2.json')['status']=='COMPLETE_WITH_QUALIFICATIONS'
    proto_pin=next(x for x in read(TB/'PIPELINE_SEAL_V2.json')['files'] if x['path'].endswith('/PROTOCOL_V2.json'));check_pin(proto_pin)
    closure=dict(files=pins,bytes=sum(x['bytes'] for x in pins),read_scope='exact named completed inputs; manifests parsed without opening their other entries; shared T0 containers filtered on id TB3')
    dump(OUT/'INPUT_CLOSURE.json',closure)
    packets=load_packets();old=read(CANB/'ROW_INVENTORY.json');byid={r['uid']:r for r in old}
    assert len(byid)==3200
    cohorts=read(CAN/'COHORT_INVENTORY.json');jobs=read(TB/'generated/main_v2_jobs.json');protocol=read(TB/'PROTOCOL_V2.json')
    jobs=[q for q in jobs if q['id']=='TB3'];p_jobs=[q for q in protocol['main_jobs'] if q['id']=='TB3'];assert jobs==p_jobs and len(jobs)==256
    jobmap={q['trial']:q for q in jobs};rows=[]
    for uid,(q,_) in sorted(packets.items()):
        c='|'.join(uid.split('|')[:-1]);book=q['book']['id'];lang=q['language']
        assert q['book']['language']==lang and BOOKLANG[book]==lang
        ph=texthash(q);kh=keyhash(q)
        r=dict(uid=uid,cohort=c,trial=q['trial'],book=book,language=lang,key_semantic_sha256=kh,plaintext_sha256=ph,baseline_sha256=q.get('baseline_source_hash'),producer_key_sha256=q.get('key_hash'),producer_source_sha256=q.get('source_hash'))
        if uid in byid:
            prev=byid[uid]
            for k,v in dict(book=book,language=lang,key_semantic_sha256=kh,plaintext_sha256=ph).items():assert prev[k]==v,(uid,k)
            r['step']=prev['step']
        else:
            r['step']=234;j=jobmap[q['trial']]
            for k in ['source_trial','key_trial','stage']:assert q[k]==j[k]
            r.update(source_trial=q['source_trial'],key_trial=q['key_trial'])
        rows.append(r)
    assert len(rows)==3456 and len([r for r in rows if r['step']==234])==256
    for c in cohorts:
        rr=[r for r in rows if r['cohort']==c['cohort']]
        assert len(rr)==c['n'] and {r['trial'] for r in rr}==set(c['trials'])
        assert dict(collections.Counter(str(r['book']) for r in rr))==c['books']
        assert dict(collections.Counter(r['language'] for r in rr))==c['languages']
    # Preserve all three documented reuse identities; union source OR key reuse within cohort.
    reuse=[]
    for kind in ['key_semantic_sha256','plaintext_sha256','baseline_sha256','source_trial','key_trial']:
        groups=collections.defaultdict(list)
        for r in rows:
            if r.get(kind) is not None:groups[str(r[kind])].append(r['uid'])
        reuse += [dict(kind=kind,identity=h,ids=ids,n=len(ids),cohorts=dict(collections.Counter('|'.join(i.split('|')[:-1]) for i in ids))) for h,ids in groups.items() if len(ids)>1]
    historical=read(CANB/'REUSE_GROUPS.json')
    for g in historical:
        kind={'key':'key_semantic_sha256','plaintext':'plaintext_sha256','baseline':'baseline_sha256'}[g['kind']]
        actual=next(x for x in reuse if x['kind']==kind and x['identity']==g['hash']);assert actual['ids']==g['ids']
    units=[];summary=[]
    for c in sorted({r['cohort'] for r in rows}):
        rr=[r for r in rows if r['cohort']==c];parent={r['uid']:r['uid'] for r in rr}
        def find(i):
            while parent[i]!=i:i=parent[i]
            return i
        for kind in ['key_semantic_sha256','plaintext_sha256','baseline_sha256','source_trial','key_trial']:
            seen={}
            for r in rr:
                v=r.get(kind)
                if v is None:continue
                if v in seen:parent[find(r['uid'])]=find(seen[v])
                else:seen[v]=r['uid']
        groups=collections.defaultdict(list)
        for r in rr:groups[find(r['uid'])].append(r['uid'])
        for ids in groups.values():units.append(dict(cohort=c,ids=ids,n=len(ids)))
        summary.append(dict(cohort=c,step=rr[0]['step'],n=len(rr),units=len(groups),max_unit_size=max(map(len,groups.values())),design=designs(rr)))
    singleton=all(u['n']==1 for u in units)
    write_lines(GEN/'IDENTITIES.jsonl',rows);dump(GEN/'REUSE_IDENTITIES.json',reuse);dump(GEN/'UNITS.json',units)
    dump(OUT/'DESIGN_INVENTORY.json',summary)
    dump(OUT/'UNIT_RECEIPT.json',dict(status='PASS',canonical_rows=3200,new_TB3_rows=256,cohorts=len(summary),within_cohort_units=len(units),singleton_every_cohort=singleton,reuse_summary=[dict(kind=k,groups=sum(g['kind']==k for g in reuse),rows=sum(g['n'] for g in reuse if g['kind']==k)) for k in sorted({g['kind'] for g in reuse})],historical_reuse_groups_verified=len(historical),null='exchangeability of whole joint outcome vectors across authenticated book slots within cohort and language, conditional on book margins and event totals; cross-cohort dependence retained and addressed by Holm40',book_assignment_not_randomized=True))
    checkpoint('authentication_and_unit_inventory_checkpoint',rows=3456,units=len(units),singleton=singleton)
    assert singleton,'Non-singleton units require a new pre-outcome valid block-vector null; current engine rejects.'

def outcomes():
    checkpoint('predicate_reconstruction_before')
    assert read(OUT/'UNIT_RECEIPT.json')['singleton_every_cohort']
    meta={r['uid']:r for r in lines(GEN/'IDENTITIES.jsonl')};packets=load_packets();saved172={r['uid']:r for r in lines(CANB/'RESCORED.jsonl')}
    rows=[];direct=[];ties=[];history=collections.defaultdict(lambda:collections.Counter())
    for uid,(q,s) in sorted(packets.items()):
        v=recount(q['S']);r=dict(**meta[uid],**v)
        reference=saved172.get(uid,s)
        assert v['lag_counts']==reference['lag_counts'] and v['opportunities']==reference['opportunities'],(uid,'lag')
        assert v['S2']==reference['S2']
        assert abs(v['b_num']/v['b_den']-reference['b'])<1e-9 and abs(v['C6_num']/v['C6_den']-reference['C6'])<1e-9
        for k in ('corner','onset'):assert v[k]==reference[k],(uid,k)
        for k in ('corner','onset'):
            if k in s:history[r['cohort']]['producer_'+k]+=s[k]
        producer_corner=s['b']>=110.904 and s['S2']<=66
        producer_onset=producer_corner and s.get('E8') is not None and s['E8']<=(15/66 if r['step']==134 else .227)
        if r['step']!=134:producer_onset=producer_onset and s['C6']>=32.5091324
        history[r['cohort']]['producer_float_corner_count']+=producer_corner
        history[r['cohort']]['producer_historical_onset_count']+=producer_onset
        history[r['cohort']]['historical_134_no_C6_15_over_66']+=v['b_num']*125>=13863*v['b_den'] and v['S2']<=66 and v['S2']>0 and v['early']*66<=15*v['S2']
        r['authenticated_structure_hits']=reference.get('hits',{})
        tt=[]
        if v['b_num']*125==13863*v['b_den']:tt.append('b')
        if v['S2']==66:tt.append('S2')
        if v['C6_num']*2500000==81272831*v['C6_den']:tt.append('C6')
        if v['S2'] and v['early']*1000==227*v['S2']:tt.append('early/S2')
        if tt:ties.append(dict(uid=uid,thresholds=tt))
        rows.append(r)
    selected={t['uid'] for t in ties}
    for c in sorted({r['cohort'] for r in rows}):
        for lang in ('en','fi'):selected.add(min(r['uid'] for r in rows if r['cohort']==c and r['language']==lang))
    # Independent direct implementation is in audit_253.py; no producer imports.
    from audit_253 import direct_counter
    for uid in sorted(selected):
        alt=direct_counter(packets[uid][0]['S']);r=next(r for r in rows if r['uid']==uid)
        assert alt['b']==F(r['b_num'],r['b_den']) and alt['C6']==F(r['C6_num'],r['C6_den'])
        assert alt['lag_counts']==r['lag_counts'] and alt['opportunities']==r['opportunities']
        assert alt['corner']==r['corner'] and alt['onset']==r['onset'];direct.append(uid)
    write_lines(GEN/'rows.jsonl',rows);dump(OUT/'HISTORICAL_LABELLED_COUNTS.json',dict(history))
    dump(OUT/'PREDICATE_AUDIT.json',dict(status='PASS',rows=len(rows),exact_predicates=True,all_integer_lags_reconstructed=True,first_EN_FI_per_cohort=40,direct_rows=direct,threshold_ties=ties,structure='authenticated reused non-target fields; no full census rerun',rows_pin=digest(GEN/'rows.jsonl')))
    checkpoint('predicate_reconstruction_checkpoint',rows=len(rows),direct=len(direct),ties=len(ties))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['inventory','outcomes']);a=p.parse_args()
    try:globals()[a.stage]()
    except Exception as e:
        dump(OUT/('FAILED_'+a.stage+'.json'),dict(status='INCOMPLETE' if isinstance(e,(FileNotFoundError,TimeoutError)) else 'DISCREPANCY',error=repr(e)));raise
