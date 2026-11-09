"""Reproduce a frozen synthetic admission panel, without reading an Eye packet.

Examples (requires the hash-pinned public corpus bodies in generated/m110_1228):
  python scripts/m110_1228_replay.py primary 0 FI
  python scripts/m110_1228_replay.py fi-recheck 0 FI
  python scripts/m110_1228_replay.py tail 0 FI
  python scripts/m110_1228_replay.py tail 3 FI

Only generated/m110_1228/replay is written. Historical receipts are compared,
never replaced. This is deterministic replay, with no fresh research credit.
"""
from m110_1228_stage2 import feats,mask
import m110_1228_sources as original
import m110_1228_repair_sources as corrected
import m110_1228_models as base
import m110_1228_tail_models as tail
from m110_1228_common import *
def restore_public_corpora():
    import urllib.request,html
    records=[]
    for name in ('SOURCES1228.json','SOURCES_REPAIR1228.json'):
        records+=read(R/name)['books']
    done=set();out=[]
    for b in records:
        raw=ROOT/b['raw']['path'];body=ROOT/b['body']['path']
        assert raw.is_relative_to(G/'books') and body.is_relative_to(G/'books')
        if str(raw) in done:continue
        done.add(str(raw))
        if not raw.exists():
            url=b['url'] if isinstance(b['book'],int) else 'https://runeberg.org/download.pl?mode=ocrtext&work='+b['book'][3:]
            data=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'NoitaPuzzle1228 frozen public corpus replay'}),timeout=30).read()
            assert hashlib.sha256(data).hexdigest()==b['raw']['sha256'],'UPSTREAM_SNAPSHOT_CHANGED'
            raw.parent.mkdir(parents=True,exist_ok=True);raw.write_bytes(data)
        assert all(pin(raw)[k]==b['raw'][k] for k in ('bytes','sha256'))
        if not body.exists():
            s=raw.read_bytes().decode('utf-8-sig')
            if isinstance(b['book'],int):
                a=re.search(r'\*\*\* START OF .*?\*\*\*',s);z=re.search(r'\*\*\* END OF .*?\*\*\*',s);assert a and z;text=s[a.end():z.start()]
            else:text=html.unescape(re.sub('<[^>]+>',' ',s))
            assert hashlib.sha256(text.encode()).hexdigest()==b['body']['sha256'],'BODY_SNAPSHOT_MISMATCH'
            body.write_text(text)
        assert all(pin(body)[k]==b['body'][k] for k in ('bytes','sha256'))
        out.append(dict(book=b['book'],raw=pin(raw),body=pin(body)))
    return dict(public_corpus_snapshots=len(out),records=out,Eye_reads=0)
def replay_panel(scope,i,lang):
    assert lang in ('EN','FI');li=('EN','FI').index(lang)
    src=corrected if scope=='fi-recheck' or (scope=='tail' and i>=3) else original
    model=tail if scope=='tail' else base;d=tail.proposal(i) if scope=='tail' else base.designs()[i]
    # Require the exact corpus snapshots named by the frozen source version.
    spec=read(R/('SOURCES_REPAIR1228.json' if src is corrected else 'SOURCES1228.json'))
    for b in spec['books']:
        if b['language']==lang and b['role']=='panel':
            actual=pin(ROOT/b['body']['path']);assert all(actual[k]==b['body'][k] for k in ('bytes','sha256'))
    vv=[];mm=[]
    for j in range(200):
        if scope=='primary':seed=1228000000+i*1000+li*200+j;keyseed=seed+500000
        elif scope=='fi-recheck':
            assert lang=='FI';seed=1228800000+i*1000+j;keyseed=f'1228FIrecheck:{i}:{j}'
        elif scope=='tail':seed=1228500000+i*1000+li*200+j;keyseed=f'1228tailkey:{i}:admission:{li}:{j}'
        else:raise ValueError(scope)
        pt,_=src.source_packet(lang,seed,book=src.book(lang,'panel',j))
        if scope!='tail':original.checksums(d,pt)
        k,sigma=base.draw(keyseed,d);ct=model.encode(d,k,sigma,pt);assert model.replay(d,k,sigma,pt)==ct
        vv.append(feats(ct));mm.append(mask(ct))
    p=G/'replay'/f'{scope}_{i:03d}_{lang}.json';write(p,dict(features=vv,masks=mm))
    if scope=='primary':expected=read(R/'ADMISSION1228.json')['rows'][i]['languages'][lang]['bulk']
    elif scope=='fi-recheck':expected=read(R/'FI_RECHECK1228.json')['rows'][i]['bulk']
    else:
        result=read(R/f'TAIL_RESULT1228_{i:03d}.json')
        if result.get('status')=='CANCELLED_SOURCE_REUSE':expected=next(x for x in result['partial_bulk'] if x['path'].endswith('_'+lang+'.json'))
        else:expected=result['languages'][lang]['bulk']
    actual=pin(p);assert all(actual[k]==expected[k] for k in ('bytes','sha256')),(expected,actual)
    return dict(scope=scope,index=i,language=lang,plants=200,characters=205400,exact_bytes=True,expected=expected,replay=actual,Eye_reads=0)
if __name__=='__main__':
    setup();result=restore_public_corpora() if sys.argv[1]=='--restore-public-corpora' else replay_panel(sys.argv[1],int(sys.argv[2]),sys.argv[3]);print(json.dumps(result,indent=2))
