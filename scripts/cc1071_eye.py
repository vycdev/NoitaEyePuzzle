"""One diagnostic application to the public 933-framed packet; no decoder."""
from cc1071_rule import *
def conflict_components(hits):
    adj=collections.defaultdict(set)
    for a,b in itertools.combinations(hits,2):
        if incompatible(a,b):adj[a['original_id']].add(b['original_id']);adj[b['original_id']].add(a['original_id'])
    groups=[];seen=set()
    for a in sorted(adj):
        if a in seen:continue
        todo=[a];seen.add(a)
        for b in todo:
            for c in sorted(adj[b]-seen):seen.add(c);todo.append(c)
        groups.append(sorted(todo))
    return groups
def main():
    clock('stage3_before');result=read(R/'FRESH_RESULT1071.json');freeze=read(R/'CERTRULE1071.json');assert freeze['status']=='FROZEN'
    assert not (R/'CORES1071.json').exists(),'One Eye core-rule application only'
    paths=[ROOT/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json',LANE2/'results/c1k1_eye_run_20261102/generated/EYE_INPUT.json',LANE2/'results/redteam_invariant_1065_20261105/generated/packet1065.json']
    source=next(p for p in paths if p.is_file())
    # Sole public-packet content read. All following operations share this object.
    raw=source.read_bytes();assert hashlib.sha256(raw).hexdigest()==PACKET_SHA
    packet=json.loads(raw)['ciphertext'];assert list(map(len,packet))==L
    assert len(set(sum(packet,[])))==83 and all(x!=y for b in packet for x,y in zip(b,b[1:]))
    hits=detect(packet);assert hits==independent_detect(packet);assert len(hits)==18
    historical=read(OLD/'MAPS1065.json')
    assert [{k:v for k,v in h.items() if k!='original_id'} for h in hits]==historical
    output=certify(packet,hits,freeze['selected']['rule']);byid={h['original_id']:h for h in output['cores']};dropped={h['original_id']:h['reason'] for h in output['dropped']};rows=[]
    for h in hits:
        k=h['original_id'];q=byid.get(k)
        row=dict(passage=k,status='TRIMMED' if q else 'DROPPED',original={v:h[v] for v in FIELDS},core=q,reason=dropped.get(k,'fixed_four_each_end'),quality='DIAGNOSTIC_ONLY: fresh whole-window criterion failed; source equality unproved')
        if q:
            # Independent binary-equality verification of the accepted slices.
            x=packet[q['i']][q['s']:q['t']];y=packet[q['j']][q['u']:q['v']]
            assert all((x[a]==x[b])==(y[a]==y[b]) for a in range(len(x)) for b in range(a))
            assert dict(q['arrows'])==dict(zip(x,y))
        rows.append(row)
    rawgroups=conflict_components(hits)
    choices=[dict(original_clique=g,surviving_members=[i for i in g if i in byid],dropped_members=[i for i in g if i not in byid],note='Trimming may remove an original conflict; raw clique is not an independent proof of copy truth.') for g in rawgroups]
    write(R/'CORES1071.json',dict(status='DIAGNOSTIC_ONLY' if result['verdict']!='CORES_SOUND' else 'CORES_SOUND',rule_sha256=sha(R/'CERTRULE1071.json'),packet=dict(source_path=str(source),sha256=PACKET_SHA,bytes=len(raw),source_content_reads=1,lengths=L,labels=83,adjacent_doubles=0),rule_applications=1,passages=rows,detected=18,surviving=len(byid),dropped=18-len(byid),clique_choices=choices,post_trim_conflict_components=output['conflict_components'],post_trim_conflict_edges=output['conflict_edges'],critical={str(i):rows[i] for i in [0,10,17]},independent_equality_matrix_checks=len(byid),readable_eye_text=False,key_or_language_fit=False,scope='Empirically calibrated ciphertext core candidates, never logical plaintext-copy certificates. CORES_WEAK forbids hard downstream use.'))
    if result['verdict']!='CORES_SOUND':
        names=['AQ82','AT82','ABIT82','AQ41','DTRI','S3C7C41','W13C5','SD_TRIT','FOLDMOB','RAILRING','SD_TRIPLE','WALL9','ADDITIVE_Z83']
        write(R/'SCREEN_ON_CORES1071.json',dict(status='SKIPPED_CORES_WEAK',reason='Only5/12fresh plants are free of false whole windows; required10/12. No Stage3b computation is authorized under the frozen branch.',models=[dict(machine=m,label='STILL_CONDITIONAL',recomputed=False) for m in names],components=None,closure_cycles=None,noncommuting=None,exact_census1070='Independent finite-machine censuses are unaffected by this failed copy-premise validation; no equivalence of algebra premise tests and finite recipe censuses is claimed.'))
        write(R/'JOINT_PRICE1071.json',dict(verdict='NOT_ADMITTED_CORES_WEAK',stage4_calls=0,plants_generated=0,nulls_generated=0,reason='Fresh whole-window soundness entry criterion failed. No pricing or new request permitted.',request_draft_ready=False,existing962964='Historical cap results preserved; no long-job tree read or modified.'))
    clock('stage3_complete',surviving=len(byid),critical={str(i):rows[i]['status'] for i in [0,10,17]},screen_admitted=result['verdict']=='CORES_SOUND')
if __name__=='__main__':main()
