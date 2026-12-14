"""Final W665 cross-checks, artifact sizes, and regeneration manifest."""
from hashlib import sha256
import json
import sys
import primary as p


def check():
    assert sys.argv[1:] in ([],['write'],['compact'])
    compact = sys.argv[1:]==['compact']
    dest = p.OUT/'bulk.json'
    known = json.loads(dest.read_text()) if compact else {}
    artifacts = ['replayH.txt','paths.in','paths0.txt','paths1.txt']
    results = ['paired','replay','census','blocks','finite','joint','memo_tiny',
               'memo','paths','short','moves','lower','negative']
    for n in p.N:
        results.extend(f'{name}{n}' for name in ('bank','distance','exchange','triples',
                                                 'tails_training','tails_uniform'))
    data = {stem:json.loads((p.OUT/f'{stem}.json').read_text()) for stem in results}
    fixed = data['paired']
    assert data['replay']['texts']==5120
    assert data['memo_tiny']==dict(word_count=65536,positive=0)
    assert data['short']['report']['complete']==256
    nintervals = 0
    for n in p.N:
        k = str(n)
        row = fixed[k]
        cells = row['cells']
        assert len(cells)==16
        for key,z in cells.items():
            nintervals += 1
            assert z['w']+z['l']+z['t']==256 and z['rate']==(z['w']+z['t']/2)/256
            assert 0<=z['ci'][0]<=z['ci'][1]<=1
            if key.endswith('tetragram'):
                assert z['w']==256
            elif key.startswith(('shuffle','euler')):
                assert z['t']==256
        if n>=96:
            assert cells['euler_tetragram']['ci'][0]>.75
        assert data['distance'+k]['checked']==1024
        for stem,ext,meta in [('pairs','json',row),('bank','json',data['bank'+k]),
                              ('exchange','txt',data['exchange'+k])]:
            name = f'{stem}{n}.{ext}'
            artifacts.append(name)
            if compact:
                assert known[name]=={key:meta[key] for key in ('sha256','size')}
            else:
                item = p.BULK/name
                assert p.digest(item)==meta['sha256'] and item.stat().st_size==meta['size']
        c = data['exchange'+k]
        d = data['census'][k]
        for law,W in [('uniform',26),('training',sum(fixed['training_histogram']))]:
            raw = data['tails_'+law+k]
            assert raw['denominator']==W**n
            for metric,hist in zip(('max','E','MFL'),d['test']):
                tail = raw[metric]
                assert len(tail)==n+2 and tail[0]==W**n and tail[-1]==0
                assert all(a>=b for a,b in zip(tail,tail[1:]))
                score = d['cells'][metric]
                assert tail[score['minimum']]/W**n==score[law]['pass_rate']
                twice = sum(m*(2*tail[0]-tail[i]-tail[i+1]) for i,m in enumerate(hist))
                assert twice/(2*tail[0]*sum(hist))==score[law]['win']
        assert row['starts']==c['all']==sum(d['test'][0])
        assert data['bank'+k]['operating']['cal'][1]+data['bank'+k]['operating']['test'][1]==c['all']
        for values in data['joint']['training'][k].values():
            assert values['oracle']['over_half']
        j = data['memo']['combined'][k]
        assert sum(j.values())==c['all'] and j.get('Y',0)<=c['cells'][5]
        assert data['blocks'][k]['counts'][2]<=j.get('Y',0)+j.get('?',0)
        audit = data['negative'][k]
        assert audit.get('witness',0)==j.get('Y',0)
        assert j.get('?',0)==0 and j['N']==sum(audit.get(x,0) for x in ('arithmetic','prior_memo','fresh_memo'))
        print(n,c['all'],j)
    assert sum(v['w']==256 for n in p.N for v in fixed[str(n)]['cells'].values())==20
    assert 1280*972**256<1000**256<1280*973**256
    manifest = known.copy()
    for name in ([] if compact else sorted(artifacts)):
        buf = (p.BULK/name).read_bytes()
        manifest[name] = dict(size=len(buf),sha256=sha256(buf).hexdigest())
    assert set(artifacts)==set(manifest)
    if sys.argv[1:]==['write']:
        p.save(dest,manifest)
    assert manifest==json.loads(dest.read_text())
    sizes = [dest.stat().st_size]+[(p.OUT/f'{stem}.json').stat().st_size for stem in results]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print(nintervals,'intervals',len(sizes),'receipts',sum(sizes),'bytes, max',max(sizes))
    print(len(manifest),'regenerable bulk files',sum(v['size'] for v in manifest.values()),'bytes')


if __name__=='__main__':
    check()
