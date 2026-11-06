"""Reproduce the sealed synthetic pilot/gate in a fresh owned destination.

No Eye input or output is opened, and reused seeds earn no fresh gate credit.
"""
import argparse, shutil, datetime as dt, os, urllib.request, unicodedata, re, hashlib
import kc1152_common as c
def main():
    parser=argparse.ArgumentParser();parser.add_argument('--destination',required=True);args=parser.parse_args()
    destination=(c.ROOT/args.destination).resolve()
    assert destination.is_relative_to(c.ROOT/'generated') and not destination.exists()
    original_G,original_R=c.G,c.R
    now=dt.datetime.now(dt.timezone.utc);deadline=now+dt.timedelta(minutes=10)
    if now<c.DEADLINE:deadline=min(c.DEADLINE,deadline)
    # This wrapper is an explicit replay IO binding, never a change to the
    # historical frozen source files or scientific settings.
    c.G=destination;c.R=destination/'receipts';c.START=dt.datetime.now(dt.timezone.utc);c.DEADLINE=deadline
    for p in (c.G,c.R,c.G/'tmp',c.G/'cache',c.G/'books',c.G/'inputs',c.G/'answers',c.G/'outputs'):p.mkdir(parents=True,exist_ok=True)
    (c.G/'.gitignore').write_text('*\n')
    os.environ.update(TMPDIR=str(c.G/'tmp'),TMP=str(c.G/'tmp'),TEMP=str(c.G/'tmp'),XDG_CACHE_HOME=str(c.G/'cache'))
    for name in ('DECODER_FREEZE1152.json','RESERVATIONS1152.json'):
        shutil.copyfile(original_R/name,c.R/name)
    res=c.read(original_R/'RESERVATIONS1152.json')
    for book in res['books']:
        bid=book['book'];source=original_G/f'books/A27_{bid}.txt';target=c.G/f'books/A27_{bid}.txt'
        if source.exists():shutil.copyfile(source,target)
        else:
            raw=urllib.request.urlopen(book['url'],timeout=30).read()
            assert hashlib.sha256(raw).hexdigest()==book['raw_sha256']
            text=raw.decode('utf-8-sig');lo=re.search(r'\*\*\* START OF .*?\*\*\*',text);hi=re.search(r'\*\*\* END OF .*?\*\*\*',text)
            assert lo and hi
            body=unicodedata.normalize('NFC',text[lo.end():hi.start()].lower())
            target.write_text(''.join(x for x in body if x in c.ABC))
        assert hashlib.sha256(target.read_bytes()).hexdigest()==book['normalized_sha256']
    from kc1152_campaign import build_null_library,pilot,gate
    build_null_library();pilot();assert c.read(c.R/'PILOT1152.json')['status']=='FULL_POWERED'
    gate();new=c.read(c.R/'OWNER_GATE1152.json');old=c.read(original_R/'OWNER_GATE1152.json')
    assert new['status']==old['status']=='PASS'
    for i in range(4):
        assert new['grades'][i]['correct']==old['grades'][i]['correct']==1027
        assert c.read(c.G/f'inputs/gate{i}.json')==c.read(original_G/f'inputs/gate{i}.json')
        assert c.read(c.G/f'inputs/pilot{i}.json')==c.read(original_G/f'inputs/pilot{i}.json')
        assert c.read(c.G/f'outputs/gate{i}.json')['keys']==c.read(original_G/f'outputs/gate{i}.json')['keys']
        assert c.read(c.G/f'outputs/pilot{i}.json')['keys']==c.read(original_G/f'outputs/pilot{i}.json')['keys']
    c.write(c.R/'REPRODUCE1152.json',dict(status='PASS',destination=str(destination.relative_to(c.ROOT)),exact_input_packets=8,identical_selected_keys_and_plaintexts=8,strict_nulls_UNSAT=8,Eye_reads=0,fresh_gate_credit=0,original_freeze=c.pin(original_R/'DECODER_FREEZE1152.json')))
    c.clock('synthetic_reproduction_checkpoint',exact_inputs=8,identical_selections=8,strict_nulls=8)
if __name__=='__main__':main()
