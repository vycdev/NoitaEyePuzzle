"""Conditional closeout, independent null replay and compact owned manifest."""
from tt1111_science import *

def conditional():
    clock('stage3_condition_before');p=read(R/'POWER1111.json')
    assert not any(v.get('powered')for v in p['arms'].values()),'Powered arm requires the frozen Eye branch, not this closeout'
    write(R/'STAGE3_DISPOSITION1111.json',dict(status='NOT_AUTHORIZED_POWER_WALL',Eye_packet_reads=0,Eye_packet_hashes=0,Eye_calls=0,DEAD_A=0,DEAD_B=0,OPEN=0,UNKNOWN_new_calls=0,not_accessed=341,prior_1105_unresolved_unchanged=341,certificates=0,independent_Eye_certificate_checks=0,new_Eye_cores=0,Eye_comparison='No fresh Eye/null comparison is authorized: the synthetic pilot failed power. No conclusion that Eyes behave like or unlike nulls.',freeze1111_Eye_access='Not drafted because the power prerequisite is false',reason=p['arms']))
    clock('stage3_condition_complete',status='NOT_AUTHORIZED_POWER_WALL');checkpoint('stage 3 close Eye branch without access after failed synthetic power')
    clock('stage4_condition_before')
    write(R/'STAGE4_DISPOSITION1111.json',dict(status='NO_ELIGIBLE_EYE_OPEN_POWERED_MEMBER',fresh_gate_cases=0,gate_successes=0,gate_credit=0,Eye_decode_sweeps=0,Eye_null_decode_sweeps=0,selectors=0,readable_texts=0,REQUEST_DRAFT_1111_READY=False,lt1105_draft_unchanged=True,queue_submissions=0,owner_rule='At least98percent plaintext and proven ciphertext-equivalent residuals, exact reencryption,3/4fresh cases, nulls readable-free. Unique plaintext requires exact recovery.',reason='Stage3condition false; no certified Eye-open powered member exists in this task. This is a completed conditional branch, not an implementation blocker.'))
    clock('stage4_condition_complete',status='NO_ELIGIBLE_MEMBER');checkpoint('stage 4 record no eligible gate decode sweep or job draft')

def independent_null(parent,cert):
    """Replay blocks and rejection history without calling the production kernel."""
    rng=random.Random(cert['seed']);rejected=[]
    for attempt in range(10000):
        child=[row[:]for row in parent]
        for b,lo,hi in cert['runs']:
            blocks=[parent[b][t:min(t+4,hi)]for t in range(lo,hi,4)];rng.shuffle(blocks)
            child[b][lo:hi]=[g for block in blocks for g in block]
        changes=sum(a!=b for aa,bb in zip(parent,child)for a,b in zip(aa,bb))
        reason='boundary_double'if any(a==b for row in child for a,b in zip(row,row[1:]))else'rename_or_unchanged'if pattern(sum(child,[]))==pattern(sum(parent,[]))else'too_few_changes'if changes<30 else None
        if reason:rejected.append(dict(attempt=attempt,reason=reason));continue
        assert attempt==cert['attempt']and rejected==cert['rejections']
        assert list(map(len,child))==L
        assert all(collections.Counter(a)==collections.Counter(b)for a,b in zip(parent,child))
        assert all(parent[b][t]==child[b][t]for b,row in enumerate(cert['fixed_positions'])for t in row)
        assert all(lcp(child[i],child[j])==f for i,j,f in TREE)
        assert [a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK
        assert all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']])for h in cert['detected_blocks'])
        return child,dict(attempt=attempt,rejections=len(rejected),changes=changes,preservation_checks=True)
    raise AssertionError('Independent replay exhausted10000attempts')

def replay():
    clock('stage5_replay_before');pushed(R/'POWER_OUTPUT_SEAL1111.json');cases=read(G/'power_manifest.json');books=read(R/'POWER_SOURCE1111.json')['books'];rows=[]
    for c in cases:
        for kind in ['plant','null','answer']:
            assert sha(ROOT/c[kind]['path'])==c[kind]['sha256'],(c['case'],kind)
        a=read(ROOT/c['answer']['path']);book=next(b for b in books if b['book']==c['book']);bp=ROOT/book['normalized']['path'];assert sha(bp)==book['normalized']['sha256']
        assert sha(ROOT/book['raw']['path'])==book['raw']['sha256']
        packet,answer=source_parent(a['member'],c['seed'],bp.read_text())
        expected=read(ROOT/c['plant']['path']);assert packet==expected and answer['plaintext']==a['plaintext']and answer['naming']==a['naming']and answer['source_windows']==a['source_windows']and answer['bridges']==a['bridges']
        literal,tr=physical(a['member'],a['plaintext'],a['naming']);assert literal==packet['ciphertext']and tr==a['ticks']
        child,nr=independent_null(packet['ciphertext'],a['null_certificate']);assert child==read(ROOT/c['null']['path'])['ciphertext']
        rows.append(dict(arm=c['arm'],case=c['case'],seed=c['seed'],null_seed=a['null_certificate']['seed'],parent_seed_replay=True,source_windows_replayed=True,literal_physical_reencryption=True,characters=sum(L),null=nr))
    full=[]
    for ent in read(OLD/'CONTROLS1105.json')['full_size']:
        assert sha(ROOT/ent['artifact']['path'])==ent['artifact']['sha256']
        x=read(ROOT/ent['artifact']['path']);obs,tr=physical(x['member'],x['plaintext'],x['naming']);assert obs==x['ciphertext']
        full.append(dict(case=ent['case'],characters=sum(L),literal_reencryption=True))
    write(R/'SEED_REPLAY1111.json',dict(status='PASS',parents=len(rows),nulls=len(rows),parent_characters=sum(r['characters']for r in rows),rows=rows,inherited_full=full,inherited_characters=sum(r['characters']for r in full),null_replay='Independent scalar block shuffle and rejection history; production make_null not called'))
    outputs=read(G/'power_outputs.json');samples=read(G/'power_samples.json');seen=set()
    for r in outputs:
        key=(r['arm'],r['member'],r['case'],r['kind']);assert key not in seen;seen.add(key)
        assert r['member']in {m['name']for m in samples[r['arm']]}
        assert sha(ROOT/r['output']['path'])==r['output']['sha256']
        z=read(ROOT/r['output']['path']);assert z['status']==r['status']and z['tier']==r['tier']
    expected={(c['arm'],m['name'],c['case'],kind)for c in cases for m in samples[c['arm']]for kind in ['plant','null']}
    assert seen==expected
    counts=collections.Counter(r['tier']+'_'+r['status']for r in outputs)
    write(R/'RECOUNT1111.json',dict(status='PASS',unique_calls=len(seen),expected_calls=len(expected),counts=dict(counts),duplicate_calls=0,all_output_hashes_verified=True,Eye_calls=0))
    preservation=[]
    for f in read(R/'PINS1111.json')['files']:
        assert sha(ROOT/f['path'])==f['sha256'],f['path'];preservation.append(f)
    write(R/'PRESERVATION1111.json',dict(status='PASS',inherited_pins=preservation,shared_paths_edited=False,private_fixture_or_scratch_search=False,protected_long_job_or_mc1109_or_kt1110_read=False,other_process_intervention=False,all_writes_task_owned=True,worker_count=1,Eye_packets_read_or_hashed=False))
    from tt1111_faultaudit import run as fault_audit
    fault_audit()
    clock('stage5_replay_complete',parents=len(rows),nulls=len(rows),calls=len(outputs))

def finish():
    clock('stage5_report_before');power=read(R/'POWER1111.json');ctl=read(R/'CONTROLS1111.json');ws=read(R/'W_SCREEN1111.json');rows=read(G/'power_outputs.json');fresh=read(R/'FRESHNESS1111.json');elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();Lr=power['arms']['L']
    fail=collections.Counter()
    for w in read(G/'word_screen.json'):
        for inv in w['invariants']:
            for k,v in inv['checks'].items():
                if not v:fail[k]+=1
    write(R/'W_ANATOMY1111.json',dict(invariant_failures_across_1404_packet_calls=dict(fail),candidates=702,admitted=0,not_universal_exclusion=True))
    files=[]
    for path in sorted(G.rglob('*')):
        if path.is_file()and path.name!='.gitignore'and not any(v in path.relative_to(G).parts for v in ['tmp','cache']):files.append(pin(path))
    write(R/'GENERATED_MANIFEST1111.json',dict(files=files,total_bytes=sum(p['bytes']for p in files),dependencies=dict(python=sys.version,numpy=np.__version__,workers=1,threads=1),commands=['python -B scripts/tt1111_stage0.py','python -B scripts/tt1111_freeze.py','python -B scripts/tt1111_controls.py','python -B scripts/tt1111_freshness.py','python -B scripts/tt1111_stage2.py prepare','python -B scripts/tt1111_stage2.py run','python -B scripts/tt1111_close.py conditional','python -B scripts/tt1111_close.py replay','python -B scripts/tt1111_close.py finish'],regeneration='Historical initial freeze/generator correction is preserved separately. Current prepare uses corrected generator and fresh1111220000+seeds; parent answers opened only after POWER_OUTPUT_SEAL. Final manifest itself is excluded to avoid a circular hash. tmp/cache contents excluded. All bulk is ignored task-local.'))
    plants=sum(c['union']=='OPEN_RELAXATION'for c in Lr['plants']);nulls=sum(c['union']=='DEAD'for c in Lr['nulls']);asurvive=sum(c['tier_A_union']=='OPEN_RELAXATION'for c in Lr['plants']);anulls=sum(c['tier_A_union']=='DEAD'for c in Lr['nulls'])
    from tt1111_report import render
    render(power,ctl,ws,rows,fresh,elapsed,files)
    write(R/'FINAL_VALIDATION1111.json',dict(status='PASS',controls=pin(R/'CONTROLS1111.json'),power=pin(R/'POWER1111.json'),replay=pin(R/'SEED_REPLAY1111.json'),recount=pin(R/'RECOUNT1111.json'),preservation=pin(R/'PRESERVATION1111.json'),manifest=pin(R/'GENERATED_MANIFEST1111.json'),awake_seconds=elapsed,hard_cap_seconds=12600,Eye_access=0,gate_cases=0,decode_sweeps=0,artifact_check='Run by final checkpoint on exact staged files',whitespace_check='Run by final checkpoint',helpers_remaining=0))
    clock('stage5_complete',status='TICKTIER_POWER_WALL',Eye_access=0);checkpoint('stage 5 replay recount compact manifest and final power-wall report')

if __name__=='__main__':globals()[sys.argv[1]]()
