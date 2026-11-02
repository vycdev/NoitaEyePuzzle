"""Rebuild Finnish counters from serialized packets and annotate the fixed result."""
from runtime903 import *
def run():
    clock('FI_AUDIT_BEFORE');t=time.monotonic();f=json.loads((P/'FINNISH_DIAG.json').read_text());assert f['status']=='COMPLETE';audits={};parents=0;examples=[]
    import finnish903 as D
    for name,r in f['cells'].items():
        folder=G/('FI_'+r['name']+'_'+r['cell']);counts=collections.Counter();omitted=0;hist=collections.Counter();replay=0
        for i,line in enumerate((folder/'packets.jsonl').open()):
            p=json.loads(line);s=p['source'];row=p['row'];assert p['index']==i
            assert row['joint']==bool(row['MAPW']and row['LATE5'])and not row['doubles']
            counts.update(x for x in ['MAPW','LATE5','joint']if row[x]);assert len(s['pt'])==9 and list(map(len,s['pt']))==L
            if r['original894_source_functions']:
                missing=14-len(s['placements']);assert missing>=0;omitted+=missing
                per=collections.Counter(q['body']for q in s['placements'])
                for body in [0,1,2,4,6,7,8]:hist[per[body]]+=1
                if missing and len(examples)<4:examples.append(dict(cell=r['cell'],index=i,missing_objects=missing,per_body={str(b):per[b]for b in [0,1,2,4,6,7,8]},source_trial=s['trial']))
                if i in [0,341,682,1023]:
                    law='RW_HEADER_W9_H32'if r['cell']=='HDR_I'else'RW_HEADER_W12_H24';q=D.ORIGINAL(law,seed(f"903|FI|own894|{r['cell']}|source|{i}"),2*i+1);assert q==s;replay+=1
            else:omitted+=s['omitted_objects']
        assert i+1==1024 and all(counts[e]==r['events'][e]for e in ['MAPW','LATE5','joint'])
        for e in ['MAPW','LATE5']:assert r['tests'][e]['p']==prop(counts[e],1024,r['tests'][e]['reference'],1024)
        assert r['restores']==all(x['p']>=.01 for x in r['tests'].values())
        r['omitted_objects']=omitted;r['mean_omitted_per_parent']=omitted/1024
        if hist:r['original_frontier_body_object_count_histogram']=dict(hist)
        save('FI_'+r['name'].upper()+'_'+r['cell']+'.json',r)
        audits[name]=dict(n=1024,events_rebuilt=True,omitted_objects=omitted,exact_original_source_seed_replays=replay);parents+=1024
    assert f['own894_reproduces']
    singles=[n for n in f['single_swaps_restoring']]
    if singles==['reading3_capacity']:
        f['cause']='Reading 3: the inherited forward-capacity admission silently omits a phrase object when the preceding 1..3-word gap and object exceed a body’s remaining capacity. 894 then packs only the admitted placements backwards. 901 instead requires both complete five-word objects in every frontier body. The capacity-only swap restores both Finnish MAPW and LATE5 on both machines under the fixed .01 rule.'
        f['prose_status']='The decisive omission is code-only: diagnostic894/law894.py:49–53 returns False for an over-capacity add, and its callers at 71–73 ignore that return; source894.py:11–20 moves only the surviving placements. 894 LAWS.md does not disclose this, and inherited 891 PROPOSALS/PROTOCOL describe two reused objects and whole-proposal rejection for appendix fit failure. The source-field, distinct-marker, alphabet-order and framing differences are separate code readings; normalization already agrees and 894 does not ASCII-fold Finnish letters. See DIFFERENCES.md.'
        q=f['cells']['reading3_capacity/HDR_K'];f['interpretation']=f"The restored capacity arm has I 63/170 and K 77/164 MAPW/LATE5 of 1,024. Against 894 I 78/202 and K 87/207, p values are .190502/.0666495 and .415561/{q['tests']['LATE5']['p']:.8f}. K LATE5 remains lower by 43/1024 and is close to the .01 cutoff. Passing this agreement rule does not prove distributional equivalence or explain every residual difference. All other individual arms fail at least one card on at least one machine. ASCII folding is counterfactual, not 894’s behavior. Finnish remains report-only; English MAIN bytes and labels are unchanged."
        f['interpretation']+=f" The original accepted parents omit a mean of {f['cells']['own894/HDR_I']['mean_omitted_per_parent']:.3f} of 14 nominal object placements on I and {f['cells']['own894/HDR_K']['mean_omitted_per_parent']:.3f} on K; the capacity-only arms omit {f['cells']['reading3_capacity/HDR_I']['mean_omitted_per_parent']:.3f} and {f['cells']['reading3_capacity/HDR_K']['mean_omitted_per_parent']:.3f}."
        f['next_task']='Freeze an explicit forward-capacity omission contract and independently replicate the Finnish restoration, resolving the remaining K_N1 LATE5 deficit.'
    else:
        f['cause']='Restoring single swaps: '+', '.join(singles)+'; restoring combinations: '+', '.join(f['combinations_restoring'])
        f['prose_status']='DIFFERENCES.md distinguishes prose requirements from code-only choices.'
        f['next_task']='Independently replicate the identified Finnish source-contract differences under a complete frozen specification.'
    dt=charge('Finnish serialized audit and source seed replays',t);f['experiment_machine_seconds']=f['machine_seconds'];f['audit_machine_seconds']=dt;f['machine_seconds']+=dt;assert f['machine_seconds']<=900
    f['original_omission_examples']=examples;f['original_omission_counter_note']='Original constructors have no explicit omitted_objects field. The audit computes14 minus retained placement count; the interim default-zero metadata was corrected without altering packets, counts, tests or labels.'
    save('FINNISH_DIAG.json',f);save('FI_VERIFICATION.json',dict(status='PASS',scope_line=SCOPE,cohorts=audits,parents_rebuilt=parents,source_seed_replays=8,main_sha_unchanged=sha(P/'MAIN.json')==json.loads((P/'STAGE4_COMMIT.json').read_text())['MAIN_sha256'],FI_total_machine_seconds=f['machine_seconds']))
    clock('FI_AUDIT_CHECKPOINT',parents=parents,label=f['label'],FI_seconds=f['machine_seconds'])
    print(canonical(dict(label=f['label'],singles=singles,FI_minutes=f['machine_seconds']/60)))
if __name__=='__main__':run()
