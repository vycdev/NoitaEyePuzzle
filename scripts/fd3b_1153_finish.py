"""Owned seed replays, complete key reencryption, manifests and lane handoff."""
from fd3b_1153_screen import *
from fd3b_1153_admin import before,bounded,OLD_R
from fd3b_1153_sources import prose
from fd3b_1153_campaign import make_null

def replay_screen():
    rows=[]
    for block in read(G/'screen_records.json'):
        name=block['codec'];layer=block['layer']
        for i in [0,5,23]:
            old=read(ROOT/block['rows'][i]['artifact']['path']);pt=source_uniform(1150020000+i);key=draw_key(layer,1150020000+i);raw=raw_encode(name,pt)
            assert old['plaintext']==pt and old['key']==key and old['raw']==raw
            defined=all(x<83 for x in flat(raw));assert old['defined']==defined
            if defined:assert layer_encode(raw,layer,key)==old['ciphertext']
            rows.append(dict(codec=name,layer=layer,case=i,retained=block['rows'][i].get('retained',False),emission_replayed=True))
    write(R/'SCREEN_SEED_REPLAY1153.json',dict(status='PASS',rows=rows,packets=len(rows),qualification='120selected source/key/emission seed replays, not a second960packet scientific screen; no isomorph recount. Both677retained and283new records are sampled.'))

def replay_pilot():
    seal=read(R/'PILOT_INPUT_SEAL1153.json');books=read(R/'SOURCES1153.json')['books'];rows=[]
    for i in range(4):
        pt,prov=prose(1150100000+i,books[i])
        for r in seal['rows']:
            if r['case']!=i:continue
            a=read(ROOT/r['answer']['path']);assert a['plaintext']==pt and a['source']==prov
            key=draw_key(r['layer'],1150100000+i);assert a['key']==key
            raw=raw_encode(a['actual_codec'],pt);assert raw==a['raw']
            rec=dict(codec=r['codec'],layer=r['layer'],case=i,source_key_raw_replayed=True,defined=r['defined'])
            if r['defined']:
                parent=encode(a['actual_codec'],pt,r['layer'],key);assert parent==read(ROOT/r['input']['path'])['ciphertext']
                child,cert=make_null(parent,1150150000+i);assert child==read(ROOT/r['null_input']['path'])['ciphertext'];assert cert==read(ROOT/r['null_certificate']['path']);rec['strict_null_replayed']=True
            rows.append(rec)
    write(R/'PILOT_SEED_REPLAY1153.json',dict(status='PASS',rows=rows,source_cases=4,arm_cases=20,strict_nulls=4,gate_books_and_seeds_unused=True))

def transport():
    passage=[(7*i+i*i)%27 for i in range(64)];rows=[]
    for name in CODECS:
        packets=[]
        for i in range(6):
            rng=random.Random(1150040000+i);packets.append([rng.randrange(27) for _ in range(21+i)]+passage+[rng.randrange(27) for _ in range(31)])
        raw=raw_encode(name,packets);hits=0
        for i,j in itertools.combinations(range(6),2):
            found=False
            for s in range(max(0,len(raw[i])-23)):
                a=raw[i][s:s+24]
                if len(set(a))>21:continue
                for t in range(max(0,len(raw[j])-23)):
                    if s!=t and pattern(a)==pattern(raw[j][t:t+24]):found=True;break
                if found:break
            hits+=found
        p=G/f'controls/copy_{name}.json';write(p,dict(source=packets,raw=raw,copied_plaintext=passage))
        rows.append(dict(codec=name,paired_bodies=15,detected_offset24_isomorph_pairs=hits,legal83_domain=all(x<83 for x in flat(raw)),artifact=pin(p),cell_label='STATISTICAL_FIXED_EXAMPLES',scope='Exact counts on frozen1150copied-passage examples, not a universal transport statement. Raw quinary domain failures are retained. No family refutation or new admission follows.'))
    write(R/'TRANSPORT_AUDIT1153.json',dict(status='COMPLETE_FROZEN_EXAMPLE_REPLAY',rows=rows,timing='Closeout supplement of the unchanged1150copied-passage diagnostic. It did not select models, keys, Eye routes or scores. The frozen Stage1logical1085scope remains unchanged.',universal_scope='Finite partial isomorphs cannot be substituted for a universal offset-only continuation-equivariance premise. Huffman coding preserves digit substrings before reblocking; LZ state and arithmetic global intervals need not preserve them.'))

def reencrypt():
    records=[]
    for name in CODECS:
        for i in range(6):
            p=G/f'controls/full_{name}_{i}.json';a=read(p)
            for kind,key,pt in [('planted',a['key'],a['plaintext']),('selected',a['output']['key'],a['output']['plaintext'])]:
                assert independent_encode(name,pt,a['layer'],key)==a['ciphertext']
                records.append(dict(kind='control_'+kind,codec=name,characters=sum(map(len,a['ciphertext']))))
    for c in read(R/'PILOT_OUTPUT_SEAL1153.json')['calls']:
        o=read(ROOT/c['output']['path'])
        if o['status']!='SAT':continue
        ct=read(ROOT/c['input']['path'])['ciphertext'];assert independent_encode(o['selected_codec'],o['plaintext'],c['layer'],o['key'])==ct
        records.append(dict(kind='pilot_selected',codec=o['selected_codec'],characters=sum(map(len,ct))))
    for job in read(R/'EYE_OUTPUT_SEAL1153.json')['jobs']:
        for arm in read(R/'FREEZE1153.json')['arms']:
            p=G/f'outputs/legal_{arm["codec"]}_{arm["layer"]}_{job["kind"]}_{job["case"]}.json'
            if not p.exists():continue
            o=read(p)
            if o['status']!='SAT':continue
            ct=read(ROOT/job['input']['path'])['ciphertext'];assert independent_encode(arm['codec'],o['plaintext'],arm['layer'],o['key'])==ct
            records.append(dict(kind=job['kind']+'_legality',codec=arm['codec'],characters=sum(map(len,ct))))
    from fd3b_1153_rotor_draft import literal,classes
    rotor=read(R/'ROTOR_DRAFT1153.json') if (R/'ROTOR_DRAFT1153.json').exists() else dict(diagnostics=[])
    for block in rotor['diagnostics']:
        cl=next(c for c in classes() if c['id']==block['id'])
        for row in block['rows']:
            a=read(ROOT/row['artifact']['path']);o=a['output']
            if o['status']=='SAT':assert literal(cl,o['key'],o['plaintext'])==a['ciphertext'];records.append(dict(kind='rotor_iid_prefix',codec=cl['id'],characters=49))
    inline=sum(row['SAT'] for p in rotor.get('controls',[]) for row in read(ROOT/p['path'])['rows'])
    write(R/'REENCRYPTION1153.json',dict(status='PASS',returned_or_planted_stored_key_uses=len(records),printed_characters=sum(r['characters'] for r in records),reduced_rotor_SAT_keys_reencrypted_inline=inline,rows=records,qualification='Every stored SATkey is independently re-encrypted. Reduced rotor SATkeys are independently re-encrypted inline before their image census is accepted; those transient witnesses are reported separately, not double-counted as stored outputs.'))

def random_replay():
    from fd3b_1153_count import random_packet,menu_solve
    rows=[]
    for i in range(64):
        for cond in [False,True]:
            p=G/f'inputs/random_{i}_{int(cond)}.json';assert read(p)['ciphertext']==random_packet(1150260000+i,cond);rows.append(pin(p))
    settled=[];deadline=time.monotonic()+45
    for block in read(R/'COUNT_HORIZONS1153.json')['rows']:
        row=block['rows'][0]
        if not isinstance(row['unconditioned'],int):continue
        b=next(b for b in range(1,10) if sum(L[:b])==row['unconditioned'])
        remain=deadline-time.monotonic();assert remain>0,'REPLAY_BUDGET'
        o=menu_solve(block['codec'],random_packet(row['seed'])[:b],block['layer'],min(8,remain));assert o['status']=='UNSAT'
        settled.append(dict(codec=block['codec'],layer=block['layer'],seed=row['seed'],certified_horizon=row['unconditioned'],status='UNSAT'))
    write(R/'RANDOM_SEED_REPLAY1153.json',dict(status='PASS',calibration_packets=rows,COUNT_settled_decision_replays=settled,scope='All128paired calibration inputs replay;24settled COUNTseed0decisions replay. The64previously capped CPcalls are not regraded or retried.'))

def preservation():
    original=read(R/'PINS1153.json');checks=[]
    for p in original['receipts']+original['drafts']:
        assert pin(ROOT/p['path'])==p;checks.append(p)
    assert sha(R/'CLASSDEF1153.json')=='c7591ab1b1beaed53346584bfc1cdc561fb7794e3fa066877ad8daa5ff5a3d0a'
    for p in read(R/'FREEZE1153.json')['runtime']:assert pin(ROOT/p['path'])==p
    owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0]
    old_owner=subprocess.check_output(['git','show','cb954793a:AGENTS.md'],cwd=ROOT,text=True,timeout=10).split('# Superseded:')[0]
    assert owner==old_owner and 'at least 98%' in owner
    for p in read(R/'ROTOR83_CLASSDEF1153.json')['runtime']:assert pin(ROOT/p['path'])==p
    if (R/'ROTOR_COUNTGATE1153.json').exists():
        p=read(R/'ROTOR_COUNTGATE1153.json')['runtime'];assert pin(ROOT/p['path'])==p
    write(R/'PRESERVATION1153.json',dict(status='PASS',historical_pins_unchanged=len(checks),class_definition_unchanged=True,Eye_frozen_runtime_unchanged=True,rotor_frozen_runtime_unchanged=True,owner_98percent_plus_equivalence_unchanged=True,owner_section_sha256=hashlib.sha256(owner.encode()).hexdigest(),protected_inputs='No private fixture, historical puzzle answer, kc1152/k0count,sd1151/srcdec,longjob,queue,game,Steam,saves,settings,power/eventlogs or otherclone writes. No contact or research post. Git delivery only.',process_inventory=pin(R/'PROCESS1153.jsonl')))

def manifest():
    files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file()]
    parts=[]
    for i in range(0,len(files),800):
        p=R/f'GENERATED_MANIFEST1153_PART{i//800:02}.json';write(p,dict(files=files[i:i+800]));parts.append(pin(p))
    write(R/'GENERATED_MANIFEST1153.json',dict(status='OWNED_SNAPSHOT',files_count=len(files),parts=parts,total_bytes=sum(p['bytes'] for p in files),regenerate='In a fresh isolated checkout with the pinned1150generated677receipts/books and framed cache present: run venv Python scripts/fd3b_1153_admin.py stage0; fd3b_1153_stage1.py run; fd3b_1153_stage2.py run; fd3b_1153_stage3.py run; fd3b_1153_stage4.py run; fd3b_1153_rotor.py run; fd3b_1153_rotor_draft.py run; fd3b_1153_finish.py run. All numerical descendants are foreground,bounded,serial and reaped. Existing sealed runs must not be overwritten.',dependencies='Python3.12,numpy,scipy,ortools,clang++; suppliedeyeloopvenv, one numericalworker/thread. No package installs or source downloads in1153.',historical_dependencies=[pin(OLD_R/'CLASSDEF1150.json'),pin(OLD_R/'FAMILY_SCREEN_PARTIAL1150.json'),pin(OLD_R/'SOURCES1150.json')],seeds='All frozen seeds and budgets in CLASSDEF1153, RESERVATIONS1153, POWER_PROTOCOL1153, FREEZE1153 and ROTOR_COUNTGATE1153.'))

def run():
    before('stage5_close_before')
    for name in ['replay_screen','replay_pilot','transport','reencrypt','random_replay']:
        c=bounded('fd3b_1153_finish.py',[name]);assert c['status']=='DONE',c
    preservation();manifest();before('stage5_checks_complete')
    checkpoint('stage5 seed replays every returned key reencryption and generated manifest')

if __name__=='__main__':globals()[sys.argv[1]]()
