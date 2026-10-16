"""Check89's saved two-position witnesses without a cipher/search implementation."""
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/tier1_anycopy_chaocipher_20261016'
PACK=ROOT/'results/tier1_tablet_affine_20261016/generated/MODELS.json'
OLD=ROOT/'results/tier1_homophonic_right_20261016/generated/GRAPHS_READINGS.json.gz'


def main():
    raw=PACK.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86'
    sources={r['id']:r['text'] for r in json.loads(raw)}
    raw=OLD.read_bytes()
    assert hashlib.sha256(raw).hexdigest()=='2a9ee999a4f3e5eae2e253f6c18808a38faf2f900d13b9edefa33af05b2392a6'
    old=json.loads(gzip.decompress(raw))
    records=json.loads(gzip.decompress((OUT/'generated/TOKEN_TRACES.json.gz').read_bytes()))
    routes={(r['corpus'],r['LEFT_word']):r['traces'] for r in records}
    words=['LUMIKKI','KOLMISILMÄ','NOITA','SAMPO','KALEVALA','VÄINÄMÖINEN','ILMARINEN','LOUHI']
    oldroutes={r['left']:r['routes'] for r in old['graphs']}
    names=['east1','west1','east2','west2','east3','west3','east4','west4','east5']
    reused_events=0
    for i,word in enumerate(words,1):
        for name,route in zip(names,routes[('EYE',word)],strict=True):
            assert route['tokens']==oldroutes[f'L{i:02d}'][name]
            reused_events+=len(route['tokens'])
    trials=json.loads((OUT/'TRIALS.json').read_bytes()); new=transferred=0; per_corpus=Counter(); endpoints=[]
    assert len(trials)==960
    for row in trials:
        assert row['status']=='ONE_TOKEN_TWO_FACES'
        c=row['conflict']; assert c['kind']=='ONE_TOKEN_TWO_FACES'
        a,b=c['source_positions']; assert 1<=a<b<=98
        route=routes[(row['corpus'],row['LEFT_word'])][0]['tokens']; text=sources[row['source']]
        assert route[a-1]==route[b-1]==c['token']
        assert text[a-1]!=text[b-1] and [text[a-1],text[b-1]]==c['faces']
        per_corpus[row['corpus']]+=1
        if row['corpus']=='EYE':
            endpoints.append(b)
            transferred+=row['provenance']=='TRANSFER64'; new+=row['provenance']=='NEW89'
    assert new==105 and transferred==87
    assert per_corpus==Counter(dict.fromkeys(['EYE','N0','N1','N2','N3'],192))
    assert json.loads((OUT/'READING_SPANS.json').read_bytes())==[]
    assert json.loads(gzip.decompress((OUT/'generated/PROJECTIONS.json.gz').read_bytes()))==[]
    p=OUT/'ROOT_CHECK.json'; assert not p.exists()
    result={'status':'PASS_SAVED_WITNESSES','two_position_certificates':len(trials),
            'new_Eye_certificates':new,'inherited_Eye_certificates':transferred,
            'old_token_events_verified_unchanged':reused_events,'per_corpus':dict(per_corpus),
            'Eye_conflict_second_position_min':min(endpoints),'Eye_conflict_second_position_max':max(endpoints),
            'nullable_arrays_and_reading_spans':0,'new_canonical_payload_accesses':0,
            'cipher_module_imports_or_search_reruns':0}
    p.write_bytes((json.dumps(result,ensure_ascii=False,indent=2)+'\n').encode())
    print(json.dumps(result))


if __name__=='__main__': main()
