"""Independent receipt audits; never reruns a consumed Eye decoder."""
from rt1065_common import *
from rt1065_decode import physical

def tiny_partitions(n,b):
    def recurse(left):
        if not left:yield [];return
        a=min(left)
        for rest in itertools.combinations(sorted(left-{a}),b-1):
            block=[a,*rest]
            for tail in recurse(left-set(block)):yield [block]+tail
    return list(recurse(set(range(n))))
def mini_sat(maps,n,b):
    from pysat.solvers import Solver
    from pysat.card import CardEnc,EncType
    pairs={p:k+1 for k,p in enumerate(itertools.combinations(range(n),2))};top=len(pairs);clauses=[]
    def e(a,c):return pairs[tuple(sorted((a,c)))]
    for a in range(n):
        enc=CardEnc.equals([e(a,c) for c in range(n) if c!=a],bound=b-1,top_id=top,encoding=EncType.seqcounter);top=enc.nv;clauses.extend(enc.clauses)
    for a,c,d in itertools.combinations(range(n),3):
        x,y,z=e(a,c),e(a,d),e(c,d);clauses.extend([[-x,-y,z],[-x,-z,y],[-y,-z,x]])
    for f in maps:
        for a,c in itertools.combinations(f,2):
            x,y=e(a,c),e(f[a],f[c]);clauses.extend([[-x,y],[x,-y]])
    with Solver(name='g4',bootstrap_with=clauses) as solver:
        yes=solver.solve();witness=None
        if yes:
            values={x for x in solver.get_model() if x>0};parts=[];used=set()
            for a in range(n):
                if a in used:continue
                block=[a]+[c for c in range(n) if c!=a and e(a,c) in values];assert len(block)==b;used.update(block);parts.append(block)
            witness=parts
    return dict(sat=yes,blocks=witness,clauses=len(clauses))
def kernel_controls():
    rows=[]
    for k in range(14):
        n,b=(9,3) if k<12 else (18,9);rng=random.Random(1065600000+k);allparts=tiny_partitions(n,b);maps=[]
        for j in range(3):
            if k%2==0:
                blocks=list(range(n//b));rng.shuffle(blocks);p=[]
                for g in blocks:
                    inside=list(range(b));rng.shuffle(inside);p.extend(b*g+x for x in inside)
            else:p=list(range(n));rng.shuffle(p)
            # Complete maps in the final two cases keep the18-point oracle cheap.
            f={a:p[a] for a in range(n) if k>=12 or rng.random()<.72};maps.append(f)
        expected=[]
        for parts in allparts:
            label={a:j for j,part in enumerate(parts) for a in part}
            if all((label[a]==label[c])==(label[f[a]]==label[f[c]]) for f in maps for a,c in itertools.combinations(f,2)):expected.append(parts)
        result=mini_sat(maps,n,b);assert result['sat']==bool(expected)
        if k%2==0:assert result['sat']
        rows.append(dict(seed=1065600000+k,n=n,block_size=b,enumerated_partitions=len(allparts),valid_partitions=len(expected),solver=result,maps=[sorted(f.items()) for f in maps]))
    write(R/'PARTITION_KERNEL_CONTROLS1065.json',dict(status='PASS',cases=rows,scope='Independent complete partition enumeration versus an unreduced Glucose4 equivalence-relation CNF. Covers triples and nines; these audit the algebra kernel, not detector copy truth.'))

def recount():
    clock('verification_start');pins=read(R/'PINS1065.json');upstream=[]
    original=next(h['head'] for h in read(G/'reservation_inventory.json')['heads'] if h['lane']==2 and h['ref']=='HEAD')
    for entry in pins['files']:
        current=sha(ROOT/entry['path'])
        if current!=entry['sha256']:
            assert entry['path']=='notes/TIED_FAITHFUL_20261105.md',('FROZEN_SCIENTIFIC_PIN_CHANGED',entry['path'])
            blob=subprocess.check_output(['git','show',original+':'+entry['path']]);assert hashlib.sha256(blob).hexdigest()==entry['sha256']
            upstream.append(dict(path=entry['path'],original_sha256=entry['sha256'],current_sha256=current,original_commit=original,history=subprocess.check_output(['git','log','-3','--format=%h %s','--',entry['path']],text=True).splitlines()))
    write(R/'PIN_UPSTREAM_DELTA1065.json',dict(upstream_changes=upstream,original_blobs_authenticated=True,all_machine_detector_packet_and_invariant_pins_preserved=True,scope='Required cross-lane pull/rebase updated one historical note. This task never edits it; original pinned committed blob remains authenticated. No scientific code, detector, raw packet or invariant receipt changed.'))
    hits=read(R/'MAPS1065.json');maps=[dict(h['arrows']) for h in hits];saved=read(R/'REBUILD1065.json');adj=[set() for _ in range(83)]
    for f in maps:
        for a,b in f.items():adj[a].add(b);adj[b].add(a)
    groups=[];seen=set()
    for a in range(83):
        if a in seen:continue
        queue=[a];seen.add(a)
        for x in queue:
            for y in adj[x]-seen:seen.add(y);queue.append(y)
        groups.append(sorted(queue))
    groups.sort(key=lambda c:(-len(c),c));assert groups==saved['components']
    certificates=[]
    for machine,row in read(R/'REFUTATIONS1065.json').items():
        c=row.get('certificate')
        if c and 'word' in c:
            current={x:x for x in range(83)}
            for code in c['word']:
                f=maps[code//2] if code%2==0 else {b:a for a,b in maps[code//2].items()};current={x:f[y] for x,y in current.items() if y in f}
            assert sorted(map(list,current.items()))==sorted(map(list,c['arrows']));assert all(current[x]==x for x in c['fixed_active']);assert len(c['fixed_active'])>c['bound'] and c['moved'];certificates.append(machine)
    for word in saved['closure']['words']:
        edges=[]
        for code in word:
            h=hits[code//2];edges.append((h['i'],h['j'],h['s'],h['t'],h['d']) if code%2==0 else (h['j'],h['i'],h['u'],h['v'],-h['d']))
        assert all(e[1]==edges[(j+1)%len(edges)][0] for j,e in enumerate(edges));delta=0;lo=-10000;hi=10000
        for a,b,s,t,d in edges:lo=max(lo,s-delta);hi=min(hi,t-delta);delta+=d
        assert delta==0 and lo<hi
    calls=0;witnesses=0;characters=0;mutants=0;production=0;nominal_covered=0;cap_receipts=[]
    for folder in [G,G/'v2',G/'v3']:
        ledger=folder/'decode_calls.jsonl'
        if not ledger.exists():continue
        for line in ledger.read_text().splitlines():
            call=json.loads(line);obj=read(ROOT/call['output']['path']);assert obj['status']=='COMPLETE';calls+=1
            data=(ROOT/call['input']['path']).read_text().split();index=1;cipher=[]
            for _ in range(int(data[0])):
                n=int(data[index]);index+=1;cipher.append(list(map(int,data[index:index+n])));index+=n
            fault=call['fault'];K=call['K'];A=call['A'];domain=call['domain'];nominal_covered+=obj['visits']
            ws=obj['witnesses'] if obj['witnesses'] else ([dict(key=obj['first_key'],text=obj['text'])] if obj['legal_keys'] else [])
            for w in ws:
                assert 0<=w['key']<domain;replay=physical(w['key'],w['text'],K,A,fault=0 if fault==3 else fault)
                expected=[r[:-1] for r in cipher] if fault==3 else cipher
                assert replay==expected,(folder,call['label'],w['key']);witnesses+=1;characters+=sum(map(len,w['text']));mutants+=bool(fault);production+=not fault
    for folder in [R,R/'v2']:
        p=folder/'PILOT_OUTPUT_SEAL1065.json'
        if p.exists():cap_receipts.extend([c for c in read(p)['calls'] if c['call'].get('status')=='UNKNOWN_TIME_CAP'])
    assert len(cap_receipts)==2
    from rt1065_safe_screen import safe_screen
    safe=[]
    controls=read(R/'INVARIANT_CONTROLS1065.json')['cases']
    for row in controls:
        packet=read(ROOT/row['packet']['path'])['ciphertext'];result=safe_screen(packet);assert result['status']=='CONDITIONAL_ONLY' and not result['machine_excluded'];safe.append(row['kind'])
    gate=read(R/'v3/GATE1065.json');assert gate['passed'] and gate['exact_successes']==4 and gate['null_emissions']==0
    eye=read(R/'v3/EYE1065.json');assert eye['legal_keys']==0 and eye['visits']==2**24 and all(n['legal_keys']==0 for n in eye['nulls'])
    write(R/'RECOUNT1065.json',dict(status='PASS',pinned_working_files_preserved=len(pins['files'])-len(upstream),original_pinned_blobs_authenticated=len(pins['files']),upstream_note_changes=len(upstream),component_sizes=list(map(len,groups)),word_certificates_replayed=certificates,coordinate_closure_certificates_replayed=len(saved['closure']['words']),decode_calls_completed=calls,nominal_keys_covered_across_calls=nominal_covered,emitted_witness_pairs_reencrypted=witnesses,characters_reencrypted=characters,lawful_witnesses=production,mutant_witnesses=mutants,initial_pilot_caps_preserved=len(cap_receipts),safe_adapter_checks=safe,eye_source_reopened=False,eye_decoder_repeated=False,eye_witnesses=0))
    kernel_controls();clock('verification_checkpoint',calls=calls,witnesses=witnesses,characters=characters)
if __name__=='__main__':recount()
