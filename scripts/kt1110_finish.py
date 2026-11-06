"""Seed replay, recount, manifest, lane1ledger/map and final delivery."""
from kt1110_synthetic import *
from kt1110_catalogue import recipe
from kt1110_stage0 import fold

def main():
    clock('stage5_before');init_null();native=Native();controls=read(R/'CONTROLS1110.json');power=read(R/'POWER1110.json');replays=[];null_replays=[];reduced=[]
    for r in controls['reduced']:
        x=read(ROOT/r['artifact']['path']);M=x['model'];rng=random.Random(x['seed']);naming=list(range(M['n']));rng.shuffle(naming);h=[rng.randrange(M['K']) for _ in range(M['A'])];text=[[rng.randrange(M['A']) for _ in range(8+b)] for b in range(2)];packet=encrypt(M,text,naming,h)
        if r['case'] in [3,6,9]:packet[1][-1]=rng.randrange(M['n'])
        assert packet==x['ciphertext'];assert sha(ROOT/r['artifact']['path'])==r['artifact']['sha256'];reduced.append(dict(K=M['K'],seed=x['seed'],exact_packet=True))
    for r in controls['full']:
        p=ROOT/r['input']['path'];x=read(p);fresh=synthetic(x['model'],x['seed']);assert fresh==x
        assert decode(x['model'],x['ciphertext'],x['naming'],x['h'])==x['plaintext'];assert not native.check(x['model'],x['ciphertext'])['tier']
        replays.append(dict(path=str(p.relative_to(ROOT)),seed=x['seed'],characters=sum(map(len,x['plaintext'])),exact=True))
    for family in power['subfamilies']:
        for arm,a in family['arms'].items():
            for r in a['plants']:
                p=ROOT/r['input']['path'];x=read(p);assert synthetic(x['model'],x['seed'])==x;assert decode(x['model'],x['ciphertext'],x['naming'],x['h'])==x['plaintext'];replays.append(dict(path=str(p.relative_to(ROOT)),seed=x['seed'],characters=sum(map(len,x['plaintext'])),exact=True))
            for r in a['nulls']:
                parent=read(ROOT/a['plants'][r['parent_index']]['input']['path'])['ciphertext'];x=read(ROOT/r['input']['path']);null,cert=strict_null(parent,r['seed']);assert (ROOT/r['input']['path']).read_bytes()==(json.dumps(dict(ciphertext=null,certificate=cert),indent=2,sort_keys=True)+'\n').encode()
                null_replays.append(dict(seed=r['seed'],exact_packet_and_history=True,changes=cert['changes']))
    if (R/'DECODER_PRICE1110.json').exists():
        for r in read(R/'DECODER_PRICE1110.json')['rows']:
            x=read(ROOT/r['input']['path']);assert synthetic(x['model'],x['seed'])==x;replays.append(dict(path=r['input']['path'],seed=x['seed'],characters=sum(map(len,x['plaintext'])),exact=True,role='decoder price only'))
    prices=read(R/'PRICE_FINAL1110.json' if (R/'PRICE_FINAL1110.json').exists() else R/'PRICE1110.json');plan={v['name']:v for v in read(R/'PILOT_FREEZE1110.json')['subfamilies']};price_recount=[]
    for row in prices['rows']:
        if 'binary_results' not in row:continue
        word=np.memmap(ROOT/row['binary_results']['path'],dtype='<u8',mode='r');assert len(word)==row['completed_to'];tot=np.zeros(5,dtype=np.int64)
        for start in range(0,len(word),131072):
            chunk=word[start:start+131072];rank=np.arange(start,start+len(chunk),dtype=np.int64);expected=(plan[row['name']]['sample_phase']+(rank*row['N'])//row['S'])%row['N'];assert np.array_equal(chunk>>3,expected);tiers=(chunk&7).astype(np.int64);assert np.all(tiers<5);tot+=np.bincount(tiers,minlength=5)
        assert list(map(int,tot))==row['counts'];price_recount.append(dict(name=row['name'],calls=len(word),counts=list(map(int,tot)),all_sample_ids_exact=True))
    saturation=[]
    for f in power['subfamilies']:
        for arm,a in f['arms'].items():
            for i,r in enumerate(a['plants']):
                M=r['model'];B=unary(M,2*83+1);sizes=[b.bit_count() for b in B]
                saturation.append(dict(subfamily=f['name'],arm=arm,plant=i,K=M['K'],at0=sizes[0],at24=sizes[24],at49=sizes[49],at82=sizes[82],at100=sizes[100],at135=sizes[135],at166=sizes[166],first_full=next((t for t,s in enumerate(sizes) if s==83),None),scope='ArmP table is the common Uover-approximation overallpublicactions, not parity-restricted origin reachability.'))
    for K in [2,3,4]:
        x=read(G/f'controls/full_K{K}_0.json');B=unary(x['model'],167);sizes=[b.bit_count() for b in B]
        saturation.append(dict(subfamily='TOPDECK implementation control',arm='U',plant=0,K=K,at0=sizes[0],at24=sizes[24],at49=sizes[49],at82=sizes[82],at100=sizes[100],at135=sizes[135],at166=sizes[166],first_full=next((t for t,s in enumerate(sizes) if s==83),None),scope='Synthetic model-only diagnostic. K4 has implementation controls but no activated power or Eye campaign.'))
    if (R/'EYE_INPUT_SEAL1110.json').exists():
        seal=read(R/'EYE_INPUT_SEAL1110.json');packet=read(G/'sweep/Eye.json')['ciphertext']
        for r in seal['nulls']:
            null,cert=strict_null(packet,r['seed']);assert read(ROOT/r['input']['path'])==dict(ciphertext=null);assert (ROOT/r['certificate']['path']).read_bytes()==(json.dumps(cert,indent=2,sort_keys=True)+'\n').encode()
            null_replays.append(dict(seed=r['seed'],Eye_parent=True,exact_packet_and_history=True,changes=cert['changes']))
    core_witnesses=[]
    if (R/'MINCORE_ATLAS1110.json').exists():
        atlas=read(G/'sweep/mincores/atlas.json')
        for row in atlas['certified']:
            core=read(ROOT/row['artifact']['path']);M=core['model'];acc=(1<<83)-1
            for value in core['unary_origin_sets']:acc&=int(value)
            assert not acc and core['all_single_deletions_witnessed']
            for proof in core['deletions']:
                w=proof['witness'];assert sorted(w['naming'])==list(range(83)) and len(w['h'])==27 and all(0<=c<M['K'] for c in w['h']);ct=encrypt(M,w['plaintext'],w['naming'],w['h']);assert all(ct[b][t]==g for b,t,g in proof['retained_facts']);b,t,g=proof['removed_fact'];assert ct[b][t]!=g
                assert hashlib.sha256(json.dumps(ct,sort_keys=True).encode()).hexdigest()==w['ciphertext_sha256']
                core_witnesses.append(dict(core_id=row['id'],removed_fact=proof['removed_fact'],exact_physical_reencryption=True,scope='Partial-core satisfiability only; not an Eye decode or recovery.'))
    write(R/'SEED_REPLAY1110.json',dict(status='PASS',plants=replays,plant_characters=sum(v['characters'] for v in replays),reduced=reduced,price_sample_recount=price_recount,strict_nulls=null_replays,saturation=saturation,partial_core_witnesses=core_witnesses,readable_Eye_text=False))
    sweep=read(R/'SWEEP1110.json') if (R/'SWEEP1110.json').exists() else None
    if sweep:
        rows=__import__('kt1110_sweep').load_csv(G/'sweep/Eye.csv');members=read(G/'sweep_members.json');assert len(rows)==len(members)==sweep['selected_arm_calls'];assert len({r['id'] for r in rows})==len(rows)
        counts=collections.Counter(r['tier'] for r in rows);assert {str(t):counts[t] for t in range(5)}==sweep['tier_counts'];assert sweep['DEAD']+sweep['OPEN']+sweep['UNKNOWN']==len(rows)
        checks=read(G/'sweep/certificate_checks.json');assert len(checks)==sweep['independent_certificates'];assert len(read(G/'sweep/OPEN_checks.json'))==sweep['OPEN']
        write(R/'RECOUNT1110.json',dict(status='PASS',distinct_member_arm_ids=len(rows),counts=dict(counts),independent_certificates=len(checks),every_OPEN_rechecked=True,owner_gate_credit=0))
    subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);folded=fold()
    # All science helpers have completed before hashing the owned generated tree.
    generated=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    write(R/'GENERATED_MANIFEST1110.json',dict(files=generated,file_count=len(generated),total_bytes=sum(v['bytes'] for v in generated),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_stage0.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_catalogue.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_controls.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_power.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_core_replay.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_price_complete.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_inherited_controls.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_preeye.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_freeze.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_sweep.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_decode_price.py','/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_mincores.py'],current_archive_verification='/Users/vycdev/eyeloop/venv/bin/python -B scripts/kt1110_verify.py',dependencies='Python3.12,numpy,OR-Tools only if decoder branch,clang++17,node; one worker, library threads1, all caches/temp under generated/kt1110. No installs.',seeds='Exact source/key/null/sample seeds are in KTIER1110,PILOT_FREEZE1110,POWER1110,FREEZE1110andMINCORE_FREEZE1110.',replay_caution='Historical launch commands include the original UTC accounting and Git checkpoints. Never rerun them over this completed campaign. For a new timed synthetic reproduction use an isolated copy and a new administrative START clock, retaining every scientific cap, model and seed. Verify the existing archived bytes with kt1110_verify.py at any UTC date; it never opens the raw Eye source. Timings are observed metadata, not bit-reproducible outputs of a new timed run. Reuse the sealed Eye packet for permitted replay, never repeat the original raw-read adapter.'))
    gate=read(R/'GATE1110.json') if (R/'GATE1110.json').exists() else dict(status='NOT_RUN')
    elapsed=clock('stage5_science_verified',generated_files=len(generated),folded=len(folded))
    write(R/'FINAL_VALIDATION1110.json',dict(status='SCIENCE_VERIFIED_MAP_AND_STAGING_CHECKS_PENDING',awake_seconds=elapsed,generated_files=len(generated),replayed_plants=len(replays),replayed_nulls=len(null_replays),gate=gate['status'],Eye_readable=False,workers=1,helpers_finished=True))
    print('READY_FOR_NOTE_LEDGER_MAP',flush=True)
if __name__=='__main__':main()
