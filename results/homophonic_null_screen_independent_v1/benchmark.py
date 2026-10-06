"""Independent full-source benchmark and, after explicit dispatch, Eye cases."""
from __future__ import annotations
import hashlib, json, sys, time
from pathlib import Path
from matcher import match, normalize_pg_text, UnknownCap

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
SOURCES={
 'english':('data/reference_texts/kalevala_english_pg5186.txt','e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017'),
 'finnish':('data/reference_texts/kalevala_finnish_pg7000.txt','23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631'),
}
INPUT='scratch/luna_first_eight_input_v1.json'
CAPS={'seconds':60,'local_matches':5000,'join_nodes':2000000,'witnesses':1000}

def sha(data): return hashlib.sha256(data).hexdigest()
def readj(p): return json.loads(p.read_text(encoding='utf-8-sig'))

def run(kind, language, direction='forward'):
    started_path=HERE/f'{kind}_{language}_{direction}_STARTED.json'
    started=readj(started_path)
    if sha((HERE/'matcher.py').read_bytes())!=started['matcher_sha256'] or sha(Path(__file__).read_bytes())!=started['driver_sha256']:
        raise RuntimeError('frozen source hash mismatch')
    if started['caps']!=CAPS: raise RuntimeError('cap menu mismatch')
    begun=time.monotonic(); deadline=begun+CAPS['seconds']
    source_rel,expected_source_sha=SOURCES[language]
    source_bytes=(ROOT/source_rel).read_bytes()
    source_sha=sha(source_bytes)
    if source_sha!=expected_source_sha: raise ValueError('public-source SHA mismatch')
    source=normalize_pg_text(source_bytes.decode('utf-8-sig'))
    if kind=='calibration':
        fixture=readj(ROOT/'results/homophonic_null_natural_v1/attempt_06'/f'{language}_result.json')
        bodies=fixture['ciphertexts']
        q=fixture['planted_null_label']
        planted_key=tuple(sorted((int(k),v) for k,v in fixture['planted_key'].items()))
        starts=tuple(fixture['source_offsets'])
        expected=(q,starts,planted_key)
        result=match(bodies,source,deadline=deadline,**{'max_local':CAPS['local_matches'],'max_joins':CAPS['join_nodes'],'max_witnesses':CAPS['witnesses']})
        passed=expected in result['witnesses']
        out={'status':'PASS_PLANTED_WITNESS' if passed else 'FAIL_PLANTED_WITNESS','kind':kind,'language':language,
             'source_sha256':source_sha,'normalized_source_length':len(source),'expected_planted_witness':{'q':q,'offsets':starts,'key':planted_key},
             'planted_witness_found':passed,'candidate_nulls':[w[0] for w in result['witnesses']],
             'complete_witness_count':len(result['witnesses']),'all_complete_witnesses':result['witnesses'],
             'join_nodes':result['join_nodes'],'dynamic_max_gap':result['max_gap'],'elapsed_seconds':time.monotonic()-begun,
             'actual_input_access':False,'private_fixture_access':False}
    elif kind=='case':
        # The expected digest must already be literal in the exclusive STARTED record.
        raw=(ROOT/INPUT).read_bytes()
        if sha(raw)!=started['input_sha256_from_brief']: raise ValueError('input SHA differs from brief')
        rows=readj(ROOT/INPUT)['body_rows']
        bodies=[body for _,body in rows]
        if direction=='reverse': bodies=[list(reversed(body)) for body in bodies]
        if len(bodies)!=8 or sum(map(len,bodies))!=914 or any(type(x) is not int for b in bodies for x in b) or {x for b in bodies for x in b}!=set(range(83)):
            raise ValueError('expected eight bodies, 914 events, labels 0..82')
        result=match(bodies,source,deadline=deadline,**{'max_local':CAPS['local_matches'],'max_joins':CAPS['join_nodes'],'max_witnesses':CAPS['witnesses']})
        out={'status':'COMPLETE_WITH_WITNESSES' if result['witnesses'] else 'EXHAUSTED_NO_WITNESS','kind':kind,'language':language,'direction':direction,
             'source_sha256':source_sha,'normalized_source_length':len(source),'input_sha256':started['input_sha256_from_brief'],
             'body_names':[name for name,_ in rows],'body_lengths':[len(x) for x in bodies],'label_domain':sorted({x for b in bodies for x in b}),
             'candidate_nulls':sorted({w[0] for w in result['witnesses']}),'complete_witness_count':len(result['witnesses']),
             'all_complete_witnesses':result['witnesses'],'join_nodes':result['join_nodes'],'dynamic_max_gap':result['max_gap'],
             'elapsed_seconds':time.monotonic()-begun,'actual_input_access':True,'private_fixture_access':False,
             'scope':'fixed one-null shared-character model, selected public source and ciphertext direction'}
    else: raise ValueError('kind must be calibration or case')
    out_path=HERE/f'{kind}_{language}_{direction}_result.json'
    out_path.write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return out

if __name__=='__main__':
    kind=sys.argv[1]; language=sys.argv[2]; direction=sys.argv[3] if len(sys.argv)>3 else 'forward'
    try:
        record=run(kind,language,direction)
    except UnknownCap as exc:
        record={'status':'UNKNOWN_CAP','kind':kind,'language':language,'direction':direction,'reason':str(exc),
                'actual_input_access':kind=='case','private_fixture_access':False}
        (HERE/f'{kind}_{language}_{direction}_result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    except Exception as exc:
        record={'status':'UNKNOWN_ERROR','kind':kind,'language':language,'direction':direction,'error_type':type(exc).__name__,'reason':str(exc),
                'actual_input_access':kind=='case','private_fixture_access':False}
        (HERE/f'{kind}_{language}_{direction}_result.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(record,ensure_ascii=False))
