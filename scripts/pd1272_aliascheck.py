"""Recheck work reservations against latest committed metadata before controls."""
from pd1272_sources import *

def run():
    clock('stage2_final_alias_before');subprocess.run(['git','fetch','origin','main'],timeout=90,check=True)
    old=G/'source_audit.json';saved=G/'reservation_audit.json'
    if not saved.exists():saved.write_bytes(old.read_bytes())
    res=read(R/'RESERVATIONS.json');res['source_audit_bulk']=pin(saved);dump('RESERVATIONS',res)
    a=audit();src=read(R/'SOURCES.json');checks=[]
    for b in src['books']:
        assert available(b['title'],a),'CONCURRENT_TITLE_RESERVATION:'+b['title']
        ids=([int(b['id'][3:])] if b['id'].startswith('PG:') else [])+b.get('PG_aliases',[])
        assert not set(ids)&set(a['numeric']),'CONCURRENT_PROVIDER_RESERVATION:'+b['id']
        assert all(norm(u) not in a['strings'] for u in b.get('provider_links',[]))
        checks.append(dict(id=b['id'],title=b['title'],passed=True))
    dump('FINAL_ALIAS_CHECK',dict(passed=True,before_any_control=True,revision=a['revision'],audit_files=len(a['files']),audit_pin=pin(G/'source_audit.json'),books=checks,prior1264_included=any('retwidth_1264' in f['path'] for f in a['files']),prior1269_included=any('mapshape_1269' in f['path'] for f in a['files']),prior1271_included=any('fixedpts_1271' in f['path'] for f in a['files']),numeric_policy='Conservative original1264 audit retained, including overinclusive integer matches; the unused contextual diagnostic released no reservation.'))
    clock('stage2_final_alias_complete',passed=True)
if __name__=='__main__':run()
