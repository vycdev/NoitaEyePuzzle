"""Final consistency checks on W534 receipts and portable models, with primary rescore."""
import hashlib
import json
import time
from packets import OUT, BULK, LANG, save
import profiles
import check
import five_means


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def digest(path,info):
    assert path.stat().st_size==info['bytes']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==info['sha256']


def compare(name,result):
    old = read(name)
    if 'seconds' in old:
        old.pop('seconds')
        result.pop('seconds')
    assert result==old,name


def main():
    start = time.perf_counter()
    for module in (profiles,check,five_means):
        module.save = compare
    profiles.main()
    check.main()
    # five_means.export imports save locally.
    import packets
    packets.save = compare
    try:
        five_means.export()
    finally:
        packets.save = save
    for name in ('generation','independent'):
        for tag,info in read(name)['cells'].items():
            digest(BULK/tag,info)
    for lang in LANG:
        name = 'composite-'+lang
        model = read(name+'-model')
        primary = read(name)
        replay = read(name+'-replay')
        assert primary['cells']==replay['cells']
        for mode,info in primary['results'].items():
            digest(BULK/(name+'-'+mode+'.bin'),info)
            assert info['calls']==replay['results'][mode]['calls']
            if mode=='means':
                assert info['threshold']==model[lang]['cut']
                assert info['calls']==model['audit']['calls']
                assert info['calls'][0]>=3277 and max(info['calls'][1:])<=204
    save('verify',dict(primary_rescore=True,bulk_checks=24,composite_models=2,seconds=time.perf_counter()-start))
    sizes = [f.stat().st_size for f in OUT.glob('*.json')]
    assert max(sizes)<2**20 and sum(sizes)<5*2**20
    print('Verified',len(sizes),'receipts, bytes',sum(sizes),'largest',max(sizes))


if __name__=='__main__':
    main()
