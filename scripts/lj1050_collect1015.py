"""Terminal-only, independent recount of the frozen tolerant Noita puzzle job."""
import sys
sys.dont_write_bytecode = True
import collections
import hashlib
import importlib.util
import json
from pathlib import Path
from lj1050_common import ROOT, OUT, OLD, read, sha, status, utc, write
from lj1050_recount import parse, ABC, L, S
from lj1050_canonical import canonical_sha256, split

JOB = 'tt1015_remainder_1050'
SOURCE = Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-'+JOB)/'results'/JOB/'generated'
FROZEN = ROOT/'results/tolerant_windows_1015_20261104'

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def raw_rows(path):
    rows=[]
    for line in path.read_text().splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            break
    return rows

def paid(a,b,A):
    groups=['vw','ck']+(['aäå','oö'] if A==30 else [])
    return int(a!=b and not any(ABC[A][a] in g and ABC[A][b] in g for g in groups))

def main():
    observation=status('before_collect1015')
    assert ('long job: '+JOB+' ') in observation
    assert any(' '+s+',' in observation for s in ('finished','failed','expired','stopped')), 'No running-copy read before terminal status'
    final=read(SOURCE/'RESULT.json')
    frozen_hashes=read(OLD/'HASHES1015.json')
    assert all(sha(ROOT/x['path'])==x['expected'] for x in frozen_hashes['files'])
    spec=importlib.util.spec_from_file_location('physical_collect1050',ROOT/'scripts/tol1001_physical.py')
    physical=importlib.util.module_from_spec(spec);spec.loader.exec_module(physical)
    draft=read(FROZEN/'REQUEST_DRAFT_1015.json')
    bulk=read(ROOT/draft['bulk_path'])
    ct=read(ROOT/draft['eye_packet_path'])['ciphertext']
    jobs=[]
    menus={a['id']:read(ROOT/a['menu_path']) for a in bulk}
    for arm in bulk:
        for item in arm['remaining']:
            jobs.append(dict(name=f'EYE1015_{arm["id"]}_r{item["rank"]:05d}',
                             arm=arm['id'],A=arm['A'],**item))
    assert len(jobs)==3904
    groups=collections.defaultdict(collections.Counter)
    manifest=[]; candidates=[]; independent=[]; completed=set(); attempts=0; interrupted=0
    timing_path=OUT/'generated/COLLECTED_TIMINGS1015.jsonl'
    timing_path.parent.mkdir(parents=True,exist_ok=True)
    timing_path.write_text('')
    timing_rows=0
    for index,job in enumerate(jobs):
        path=SOURCE/'calls'/f'{index:06d}.json'
        entry=menus[job['arm']][job['kind']][job['index']]
        crib=[[ABC[job['A']].index(c) for c in text[:n]] for text,n in zip(entry['prefixes'],S)]
        for start in sorted((SOURCE/'attempts').glob(f'{index:06d}_*.start.json')):
            attempts+=1
            meta=read(start)
            ip=start.with_name(start.name.replace('.start.json','.in'));op=SOURCE/meta['output_path']
            assert sha(ip)==meta['input_sha256']
            A,act,acr=parse(ip)
            assert A==job['A'] and act==ct and acr==crib
            rows=raw_rows(op)
            removed=split(rows)[1]
            with timing_path.open('a') as timing_file:
                timing_file.write(json.dumps(dict(call=job['name'],attempt=start.name,
                    removed_measurements=removed),separators=(',',':'))+'\n')
            timing_rows+=len(removed)
            interrupted+=not(rows and rows[-1].get('summary'))
            for number,h in enumerate(row for row in rows if 'q' in row):
                assert sorted(h['q'])==list(range(83)) and len(h['w'])==4
                assert h['w'][2:]==[0,0] and all(0<=x<A for x in h['w'][:2])
                assert list(map(len,h['text']))==L
                assert physical.encrypt('M61_A4',h['w'],h['q'],h['text'],A)==ct
                assert physical.decode('M61_A4',h['w'],h['q'],ct,A)==h['text']
                corrections=[[b,t,a,h['text'][b][t],paid(a,h['text'][b][t],A)]
                    for b,row in enumerate(crib) for t,a in enumerate(row) if a!=h['text'][b][t]]
                errors=[sum(c[4] for c in corrections if c[0]==b) for b in range(9)]
                assert corrections==h['corrections'] and errors==h['errors'] and max(errors)<=1
                candidates.append(dict(call=job['name'],arm=job['arm'],kind=job['kind'],
                    rank=job['rank'],attempt=start.name,witness_index=number,
                    w=h['w'],q=h['q'],text=[''.join(ABC[A][v] for v in body) for body in h['text']],
                    corrections=corrections,paid_totals=errors,independent_nine_body_reencryption=True,
                    rule='Every legal emitted key is a Tier2 candidate; decoy keys fail negative control',
                    readable='REQUIRES_EXPLICIT_TEXT_REVIEW'))
            manifest.extend(dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p)) for p in (start,ip,op))
        if not path.exists():
            continue
        completed.add(index);row=read(path);op=SOURCE/row['output_path'];rows=raw_rows(op);summary=rows[-1]
        assert row['name']==job['name'] and row['arm']==job['arm'] and row['kind']==job['kind']
        assert sha(op)==row['output_sha256']
        assert summary.get('summary') and row['status']==summary['status']
        assert row['hits']==summary['hits']==sum('q' in h for h in rows)
        assert row['exhaustive']==summary['exhaustive']
        assert row['semantic_output_sha256']==canonical_sha256(rows)
        if row['exhaustive']:
            assert summary['words']==job['A']**2
        group=groups[job['arm']+':'+job['kind']]
        group.update(done=1,keys=row['hits'],caps=int(not row['exhaustive']),
                     exhaustive_empty=int(row['exhaustive'] and row['status']=='EMPTY' and not row['hits']))
        group['engine_seconds']+=float(summary.get('seconds',0))
        independent.append(dict(name=job['name'],status=row['status'],exhaustive=row['exhaustive'],
                                keys=digest([h for h in rows if 'q' in h]),output=canonical_sha256(rows)))
        manifest.append(dict(path=str(path),bytes=path.stat().st_size,sha256=sha(path)))
    assert final['done']==len(completed) and final['remaining']==3904-len(completed)
    assert final['caps']==sum(g['caps'] for g in groups.values())
    assert final['final_state_sha256']==digest(independent)
    nulls=read(OUT/'HISTORICAL_NULLS1050.json')
    assert nulls['status']=='PASS' and nulls['calls']==800 and nulls['all_exhaustive_empty']
    write(OUT/'generated/COLLECTED_MANIFEST1015.json',manifest)
    write(OUT/'generated/CANDIDATES1015.json',candidates)
    result=dict(utc=utc(),source=str(SOURCE),terminal_observation=observation,
        frozen_eye_protocol_sha256=sha(FROZEN/'EYE_RUN1015.json'),
        result_sha256=sha(SOURCE/'RESULT.json'),status=final['status'],
        calls=len(completed),remaining=3904-len(completed),attempts=attempts,
        interrupted_attempts=interrupted,by_arm_and_kind={k:dict(v) for k,v in groups.items()},
        keys=sum(g['keys'] for g in groups.values()),emitted_including_partial=len(candidates),
        candidates_sha256=sha(OUT/'generated/CANDIDATES1015.json'),
        candidates_path=str((OUT/'generated/CANDIDATES1015.json').relative_to(ROOT)),
        removed_timings_path=str(timing_path.relative_to(ROOT)),
        removed_timings_sha256=sha(timing_path),
        removed_timing_rows=timing_rows,
        eye_parent_nulls=dict(calls=800,exhaustive_empty=800,new_calls=0,
                             receipt_sha256=sha(OUT/'HISTORICAL_NULLS1050.json')),
        decoy_keys=sum(g['keys'] for k,g in groups.items() if not k.endswith(':real')),
        physical_witnesses=len(candidates),physical_characters=1027*len(candidates),
        independent_final_state_sha256=digest(independent),
        manifest_sha256=sha(OUT/'generated/COLLECTED_MANIFEST1015.json'),
        readable='REVIEW_REQUIRED' if candidates else 'NO_EMITTED_TEXT',
        exclusion='Finite frozen menu only; capped or unrun calls UNKNOWN, no family exclusion')
    write(OUT/'COLLECTED1015.json',result)
    write(OUT/'RECOUNT_COLLECTED1015.json',dict(result,independent=True))
    print(json.dumps(result),flush=True)

if __name__=='__main__':
    main()
