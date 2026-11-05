"""Independent terminal-only M69 collector. No production driver imports.

The collector never changes the source tree. A missing key seal is reconstructed
in the collector's owned output, from the durable key chunk, never in the job.
Synthetic fixtures can use a small domain; production uses only the frozen plan.
"""
from jp1088_common import *
import argparse
IDS = ['M69-03','M69-10','M69-04']
def require_terminal(message):
    m = re.fullmatch(r'long job: m69_queue_1082 (finished|failed|expired)(?:,.*)?', message.strip())
    if not m: raise ValueError('REFUSE_NONTERMINAL_OR_WRONG_JOB')
    return m.group(1)
def safe_file(base, rel):
    p = base/rel
    if p.is_symlink() or not p.resolve().is_relative_to(base.resolve()):
        raise ValueError('SOURCE_ALIAS_REFUSED')
    return p
def intervals(records, windows):
    """Each requested interval has exactly one retained prefix, never islands."""
    used=set();covered=[];remaining=[]
    for lo,hi in windows:
        cursor=lo
        for i,(p,z) in enumerate(records):
            if not lo<=z['begin']<hi: continue
            assert i not in used;used.add(i)
            assert z['begin']==cursor and cursor<z['end']<=hi, 'RANGE_GAP_OR_OVERLAP'
            cursor=z['end']
        covered.append([lo,cursor])
        if cursor<hi:remaining.append([cursor,hi])
    assert len(used)==len(records), 'OUTSIDE_REQUESTED_RANGE'
    return covered,remaining
def collect(base, plan, terminal, output):
    # This gate precedes even base.resolve/stat/listing.
    terminal_state=require_terminal(terminal)
    base=Path(base);output=Path(output)
    assert output.resolve().is_relative_to(G.resolve()), 'OUTPUT_MUST_BE_OWNED'
    assert not output.resolve().is_relative_to(base.resolve()), 'READ_ONLY_SOURCE'
    assert plan['ids']==IDS and plan['domain']==[0,2*plan['split']]
    assert read(safe_file(base,'STATE.json'))==plan['state'], 'STATE_FINGERPRINT'
    seals=[];records={};machines={};hits=[];seal_events=[]
    for id in IDS:
        expected=plan['machines'][id]
        ip=safe_file(base,f'{id}/INPUTS.json')
        # A terminal early failure may precede a later machine's prepare.
        if not ip.exists():
            assert not any((base/id).glob('*/chunk_*.json')), 'CHUNKS_WITHOUT_INPUT'
            machines[id]=dict(prepared=False,nulls=[],eye_coverage=[[0,0],[plan['split'],plan['split']]],
                              eye_seeds=0,eye_complete=False,remainder=[plan['domain']])
            continue
        assert sha(ip)==expected['input_sha256'], 'INPUT_CHANGED'
        inp=read(ip);assert inp['proposal']==expected['proposal']
        assert digest(inp['eye'])==inp['parent_sha256']
        assert len(inp['nulls'])==4
        nulls=[];eye=[];eye_rows=[]
        for ni,pkt in enumerate(inp['nulls']):
            assert pkt['seed']==expected['nulls'][ni]['seed']
            assert pkt['ranges']==expected['nulls'][ni]['ranges']
            assert pkt['input_sha256']==digest(pkt['ciphertext'])
            assert pkt['independent']['label']=='NULL_CERTIFIED', 'NULL_NOT_CERTIFIED'
        for kind in [f'null{i}' for i in range(4)]+['eye0','eye1']:
            folder=base/id/kind
            assert not folder.is_symlink(), 'SOURCE_ALIAS_REFUSED'
            rr=[]
            for p in sorted(folder.glob('chunk_*.json')):
                p=safe_file(base,p.relative_to(base))
                z=read(p);assert z['machine']==id and z['kind']==kind
                assert p.name==f'chunk_{z["begin"]:010d}.json', 'CHUNK_NAME'
                assert isinstance(z['begin'],int) and isinstance(z['end'],int)
                assert z['begin']<z['end']<=z['requested_end']<=plan['domain'][1]
                assert z['seed_count']==z['end']-z['begin']==sum(z['depth_histogram'].values())
                assert all(isinstance(v,int) and v>=0 for v in z['depth_histogram'].values())
                assert z['complete']==(z['end']==z['requested_end'])
                assert math.isfinite(z['seconds']) and z['seconds']>=0
                ct=inp['nulls'][int(kind[4:])]['ciphertext'] if kind.startswith('null') else inp['eye']
                assert z['input_sha256']==digest(ct), 'CHUNK_INPUT_CHANGED'
                for key in z['hits']:
                    assert isinstance(key,int) and z['begin']<=key<z['end'], 'KEY_OUTSIDE_CHUNK'
                    hits.append(dict(id=id,kind=kind,key=key,chunk=str(p.relative_to(base))))
                rr.append((p,z));seals.append(pin(p))
                records[str(p.relative_to(base))]=(p,z)
            if kind.startswith('null'):
                item=inp['nulls'][int(kind[4:])];windows=item['ranges']
                cov,rem=intervals(rr,windows)
                nulls.append(dict(seed=item['seed'],covered=cov,requested=windows,complete=not rem,
                                  seeds=sum(z['seed_count'] for _,z in rr),keys=sum(len(z['hits']) for _,z in rr)))
            else:
                part=int(kind[3:]);windows=[[part*plan['split'],(part+1)*plan['split']]]
                cov,rem=intervals(rr,windows);eye+=cov;eye_rows+=rr
        nullseal=base/id/'NULL_SEAL.json'
        if eye_rows:
            assert all(n['complete'] and not n['keys'] for n in nulls), 'EYE_BEFORE_EMPTY_NULLS'
            assert nullseal.is_file(), 'MISSING_NULL_SEAL'
            nt=[dt.datetime.fromisoformat(z['utc']) for p,z in records.values()
                if z['machine']==id and z['kind'].startswith('null')]
            et=[dt.datetime.fromisoformat(z['utc']) for p,z in eye_rows]
            assert max(nt)<=min(et), 'NULL_CHRONOLOGY'
        if nullseal.exists():
            s=read(safe_file(base,f'{id}/NULL_SEAL.json'))
            assert s['before_eye'] and s['input']['sha256']==sha(ip), 'BAD_NULL_SEAL'
            assert s['nulls']==nulls, 'NULL_SEAL_COVERAGE'
            wanted={str(p.relative_to(base)):sha(p) for k,(p,z) in records.items()
                    if z['machine']==id and z['kind'].startswith('null')}
            got={}
            for x in s['chunks']:
                pp=Path(x['path']);rel=f'{id}/{pp.parts[-2]}/{pp.name}'
                assert rel not in got;got[rel]=x['sha256']
            assert got==wanted, 'NULL_CHUNK_SEAL_MISMATCH'
        count=sum(b-a for a,b in eye)
        remainder=[[b,(i+1)*plan['split']] for i,(a,b) in enumerate(eye) if b<(i+1)*plan['split']]
        machines[id]=dict(prepared=True,nulls=nulls,eye_coverage=eye,eye_seeds=count,
                          eye_complete=count==plan['domain'][1],remainder=remainder)
    # Every retained adopted chunk must still exist unchanged, including prefixes.
    for rel,h in plan['retained'].items():
        assert sha(safe_file(base,rel))==h, ('RETAINED_PREFIX_CHANGED',rel)
    keyseal_files=sorted(base.glob('KEY_SEAL_*.json'));sealed_keys=[]
    for p in keyseal_files:
        s=read(safe_file(base,p.name));assert s['before_decoding']
        pp=Path(s['chunk']['path']);rel=f'{s["machine"]}/{s["kind"]}/{pp.name}'
        assert rel in records, 'KEY_CHUNK_MISSING'
        cp,z=records[rel]
        assert s['chunk']['sha256']==sha(cp) and s['keys']==z['hits'] and s['input_sha256']==z['input_sha256']
        assert z['hits'];sealed_keys.extend((s['machine'],s['kind'],canon(k)) for k in s['keys'])
        seal_events.append(dict(source=pin(p),recovered=False))
    for rel,(p,z) in records.items():
        if not z['hits']:continue
        missing=[k for k in z['hits'] if (z['machine'],z['kind'],canon(k)) not in sealed_keys]
        if missing:
            recovery=dict(before_decoding=True,recovered_from_durable_chunk=True,machine=z['machine'],
                          kind=z['kind'],chunk=pin(p),keys=z['hits'],input_sha256=z['input_sha256'])
            rp=output.parent/f'RECOVERED_KEY_SEAL_{z["machine"]}_{z["kind"]}.json';write(rp,recovery)
            seal_events.append(dict(recovery=pin(rp),recovered=True))
    # Verify persisted controller result against independently reconstructed fields.
    result=read(safe_file(base,'RESULT.json'))
    remaining=sum(plan['domain'][1]-v['eye_seeds'] for v in machines.values())
    if result['status']=='KEY_SEALED_REQUIRES_REVIEW':
        assert hits and keyseal_files, 'KEY_RESULT_SEALS'
        assert {(Path(x['path']).name,x['sha256'],x['bytes']) for x in result['seals']}=={
            (p.name,sha(p),p.stat().st_size) for p in keyseal_files}, 'KEY_RESULT_SEALS'
    else:
        assert result['scope_end']==plan['domain'][1], 'RESULT_SCOPE'
        assert result['remaining_eye_seeds']==remaining, 'RESULT_REMAINDER'
        assert result['keys']==[dict(id=h['id'],kind=h['kind'],key=h['key']) for h in hits], 'RESULT_KEYS'
        assert set(result['machines'])=={id for id,m in machines.items() if m['prepared']}, 'RESULT_MACHINE_SET'
        for id,v in result['machines'].items():
            expected={k:machines[id][k] for k in ('nulls','eye_coverage','eye_seeds','eye_complete')}
            assert v==expected, 'RESULT_COVERAGE'
        if result['status']=='EYE_EMPTY':assert remaining==0 and not hits
    null_hits=[h for h in hits if h['kind'].startswith('null')]
    grade='FAILED_CONTROL_NULL_KEY' if null_hits else 'KEY' if hits else 'EYE_EMPTY' if remaining==0 else 'EYE_PARTIAL'
    out=dict(passed=True,verdict=grade,scheduler_terminal=terminal_state,machines=machines,
             remaining_eye_seeds=remaining,keys=hits,key_seals=seal_events,
             chunk_count=len(records),chunk_manifest_sha256=digest(seals),chunks=seals,
             source_read_only=True,retained_prefixes_verified=len(plan['retained']),
             limits='Chunk hashes seal observed bytes; schema, input, histogram and exact interval coverage are checked. They do not independently replay every searched seed. KEY is a sealed puzzle-key candidate, not a readable-text or gate claim.')
    write(output,out);return out
def make_plan():
    d=read(ROOT/'results/queue_run_1082_20261105/REQUEST_DRAFT_1082_READY.json')
    fr=read(ROOT/'results/m69c_989_20261103/FREEZE989.json')
    queue=read(ROOT/'results/tail_pilot_1078_20261105/JOBQUEUE1078.json')
    prefix='results/m69_queue_1082/generated/'
    retained={p[len(prefix):]:h for p,h in d['hashes'].items() if p.startswith(prefix)}
    machines={}
    for id in IDS:
        q=next(q for q in fr['proposals'] if q['id']==id)
        j=next(q for q in queue['items'] if q['id']==id);nulls=[]
        for seed in j['nulls']['seeds']:
            lo,hi=q['domain'];s=random.Random(seed).randrange(lo,hi);end=s+q['W']
            rr=[[s,min(end,hi)]]+([[lo,lo+end-hi]] if end>hi else [])
            nulls.append(dict(seed=seed,ranges=rr))
        machines[id]=dict(proposal=q,input_sha256=retained[id+'/INPUTS.json'],nulls=nulls)
    return dict(ids=IDS,domain=[0,2**32],split=2**31,machines=machines,retained=retained,
                state=dict(program_sha256=d['hashes']['scripts/jq1082_m69.py'],
                           freeze_sha256=d['hashes']['results/m69c_989_20261103/FREEZE989.json'],
                           gate_sha256=d['hashes']['results/m69c_989_20261103/GATE_RESULTS989.json'],
                           domain=[0,2**32],split=2**31,chunk_cap_seconds=40,max_chunk=2**24))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--base',required=True,type=Path)
    ap.add_argument('--output',required=True,type=Path);a=ap.parse_args()
    # No fixture status override is exposed by the production CLI.
    terminal=status('collector_guard');require_terminal(terminal)
    plan=read(R/'COLLECT_PLAN1088.json')
    result=collect(a.base,plan,terminal,a.output)
    print(canon({k:result[k] for k in ('verdict','remaining_eye_seeds','chunk_count')}))
if __name__=='__main__':main()
