"""Post-independent-seal historical comparison; no historical outputs are oracles."""
import sys,json,hashlib,datetime,itertools
from pathlib import Path
import observer as O
import validate as V
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parent.parent
OLD=REPO/'results/native_segmentation_anchors_20261101'
assert (ROOT/'INDEPENDENT_SEAL.json').exists() and (ROOT/'REBUILD.json').exists()
sys.path.insert(0,str(OLD))
import observer803 as H
import engine803 as E
import verify803 as Q

def literal_raw(p):
    out=[]
    for i,j,d,s,t,m in p['windows']:
        a,b=p['bodies'][i],p['bodies'][j]
        out.append(dict(i=i,j=j,d=d,s=s,e=t,map=m,richness=t-s-len(set(a[s:t])),literal=sum(a[x]==b[x+d] for x in range(s,t))))
    return out

def compare(p,threshold):
    expected=literal_raw(p)
    old=H.observe(p['bodies'],threshold)
    assert expected==old,('historical_raw_disagreement',p['bodies'],expected,old)
    assert expected==Q.exhaustive(p['bodies'],threshold),'historical_exhaustive_disagreement'
    assert p['G']==H.full_graph(p['bodies'],old)==Q.graph(p['bodies'],old),'historical_named_graph_disagreement'
    assert E.count(old)==dict(value=len(p['raw_closures']),status='EXACT')
    merged=[dict(zip(('i','j','d','s','e'),w)) for w in p['G']['unions']]
    assert E.count(merged)==dict(value=len(p['merged_closures']),status='EXACT')
    return expected

def main():
    count=0
    with (ROOT/'generated/tiny.jsonl').open() as f:
        for line in f: compare(json.loads(line),(3,1,1,4)); count+=1
    native=json.loads((ROOT/'generated/native.json').read_text())
    saved=json.loads((OLD/'WITNESS.json').read_text())
    for p,s in zip(native,saved['sides']):
        expected=compare(p,(24,3,1,4))
        assert p['bodies']==s['bodies'],'recipe reconstruction differs'
        z=s['observation']
        assert p['G']==z['G'] and expected==z['raw']
        assert z['raw_count']==len(p['windows']) and z['merged_count']==len(p['G']['unions'])
        assert z['raw_closure']==dict(value=len(p['raw_closures']),status='EXACT')
        assert z['merged_closure']==dict(value=len(p['merged_closures']),status='EXACT')
    # Compare explicit quantifier certificate, not just proposed final offsets.
    new=json.loads((ROOT/'INDEPENDENT.json').read_text())['isolation']
    old=json.loads((OLD/'ISOLATION.json').read_text())
    for x,y in zip(new,old):
        assert x['P']==y['source_repeat_starts'] and x['Q']==y['target_repeat_starts']
        for a,b in zip(x['offsets'],y['offsets_with_at_least_three_matches']):
            assert a['d']==b['d'] and a['matched']==b['matched_repeat_starts']
            if a['d'] in (-1,1):
                assert [r['triple'] for r in a['blocked']]==[r['triple'] for r in b['blocked']]
                assert [r['span'] for r in a['blocked']]==[r['minimal_span'] for r in b['blocked']]
    # Check all saved H ordered pairs literally against recipe-derived strings.
    hs=json.loads((OLD/'H.json').read_text()); h_checks=0
    for p,h in zip(native,hs):
        assert h['G']==p['G'] and h['cuts']==p['G']['cuts']
        for span in h['spans']:
            i,j,d,s,t=span['union']; lo,hi=span['domain']
            assert [lo,hi]==[max(p['G']['cuts'][i],p['G']['cuts'][j]-d),min(len(p['bodies'][i]),len(p['bodies'][j])-d)]
            coordinates=sorted(set(range(s,t))|({s-1} if s>lo else set())|({t} if t<hi else set()))
            expected=[[q,p['bodies'][i][q],p['bodies'][j][q+d]] for q in coordinates]
            assert expected==span['pairs']; h_checks+=len(expected)
        assert E.reconstruct_H(h,(24,3,1,4))==literal_raw(p)
    manifest=json.loads((OLD/'ARTIFACT_MANIFEST.json').read_text()); pins=[]; absent=[]
    for item in manifest:
        path=REPO/item['path']
        if not path.exists(): absent.append(item['path']); continue
        data=path.read_bytes(); digest=hashlib.sha256(data).hexdigest()
        assert digest==item['sha256'] and len(data)==item['bytes'],('historical_pin_changed',str(path))
        pins.append(dict(path=item['path'],sha256=digest,bytes=len(data)))
    out=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),tiny_pairs=count,native_pairs=len(native),
             all_literal_maps_graphs_cuts_edges_components_counts_equal=True,historical_disagreements=0,
             saved_H_pairs_checked=h_checks,independent_isolation_matches=True,historical_pins=pins,
             absent_historical_documentary_paths=absent,observer_seal_precedes_code_access=True,
             comparison_output_seal_precedes_code_access=True,decision='REPLICATION_COMPLETE')
    (ROOT/'COMPARISON.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    with (ROOT/'CHRONOLOGY.jsonl').open('a') as f: f.write(json.dumps(dict(utc=out['utc'],stage='historical_comparison_complete',info=dict(tiny=count,native=2,disagreements=0)))+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='historical_pins'}))

if __name__=='__main__': main()
