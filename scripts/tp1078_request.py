"""Price-based range draft; no scheduler request, alias, or submission."""
from tp1078_common import *
def main():
    clock('stage2_request_before');p=read(R/'PRICE1078.json');cp=read(R/'PILOT_CHECKPOINT1078.json');rows=read(G/'ROWS1078.json')
    if p['any_eye_or_null_key']or not cp['power_pass']or p['classes']['nulls']['caps']:
        write(R/'REQUEST_STATUS1078.json',dict(status='BLOCKED_CANDIDATE_OR_NULL_CONTROL',request_created=False));return
    done={f'{x["phase"]}:{x["source_kind"]}:{x["rank"]}':{k:x[k]for k in ['input_sha256','output_sha256','exhaustive','hits','status']}for x in rows if x['phase']!='control'}
    index=G/'PILOT_DONE_INDEX1078.json';write(index,done)
    old=read(TAIL/'REQUEST_DRAFT_1059_READY.json');manifest=read(TAIL/'generated/tail_package/SHARDS.json');price=p['two_worker_hours'];upper=p['two_worker_hours_bootstrap95'][1]
    if price is None:return
    parts=1 if p['verdict']=='TAIL_FITS'else min(4,max(2,math.ceil(price/44)))
    # Largest whole-shard prefix fitting44h, priced at the bootstrap upper.
    # Keep rank order and preserve all1059D2allocations exactly.
    n=len(manifest['shards'])if parts==1 else max(1,int(len(manifest['shards'])*44/max(upper,price)))
    end=manifest['shards'][n-1]['ranks'][1];real=end-1002;fraction=real/485718
    hashes=dict(old['hashes']);hashes.update({str((ROOT/'scripts'/n).relative_to(ROOT)):sha(ROOT/'scripts'/n)for n in ['tp1078_common.py','tp1078_future.py']});hashes[str(index.relative_to(ROOT))]=sha(index)
    own=[dict(path=k,sha256=v,bytes=(ROOT/k).stat().st_size)for k,v in hashes.items()if '/generated/'in k or k.startswith('generated/')]
    name='english_kalevala_r0_a27_1078_part1';production=G/'future_part1'
    ready=dict(name=name,job_id=name,step=1078,status='READY',unsubmitted=True,no_scheduler_request_written=True,request_allowed=True,workers=2,max_hours=44,command=[PY,'-B','scripts/tp1078_future.py','--request',str((R/'REQUEST_DRAFT_1078_READY.json').relative_to(ROOT)),'--run'],purpose='Frozen1059exact A4/A27 positional-crib tail, first priced consecutive rank range; reuse1059nulls and skip all completed1078calls by exact input hash.',real_rank_range_inclusive=[1003,end],real=real,resume_next_rank=end+1 if end<486720 else None,resume_tail_inclusive=[end+1,486720]if end<486720 else None,full_tail_requests_estimate=math.ceil(price/44),full_tail_verdict=p['verdict'],two_worker_hours=price*fraction,two_worker_hours_bootstrap95=[v*fraction for v in p['two_worker_hours_bootstrap95']],price_qualification=p['price_basis'],completed_index=pin(index),completed_call_policy='Every durable completed call skipped, including capped calls; no rerun credit. Four full1059null passes for this rank range before its remaining parent calls.',null_plan=pin(TAIL/'TAIL_NULL_PLAN1059.json'),controls=pin(TAIL/'TAIL_CONTROLS1059.json'),pilot_controls=pin(R/'POWER1078.json'),production_directory=str(production.relative_to(ROOT)),production_directory_absent=not production.exists(),hashes=hashes,required_ignored_inputs=own,submission_rule='Do not submit while1009runs. After terminal collection, owner/orchestrator chooses a free-slot request. Interrupt/resume at44h preserves exact durable completed calls.',model_framing_caps_engine_unchanged=True,copy_dependence='COPY_FREE key acceptance; explicit natural-crib prior.')
    assert ready['production_directory_absent'];write(R/'REQUEST_DRAFT_1078_READY.json',ready)
    write(R/'REQUEST_STATUS1078.json',dict(status='READY_UNSUBMITTED',first_range=[1003,end],resume_range=ready['resume_tail_inclusive'],two_worker_hours=ready['two_worker_hours'],changed='Only sampled-call skip, consecutive range filter, output storage and2-worker orchestration. Original1059Runner and numerical engine unchanged. No production call or scheduler request.'))
    clock('stage2_request_checkpoint',first_range=[1003,end],two_worker_hours=ready['two_worker_hours'])
if __name__=='__main__':main()
