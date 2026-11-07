"""Reproduce the stopped synthetic pilot in a new ignored destination only.

Uses committed recipes and public books; never reads ignored answers or Eyes.
"""
import argparse, hashlib, json, os, re, sys, unicodedata, urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ORIGINAL=ROOT/'results/marathon99_1163_20261107'
def books():
    from m99_1163_common import G,R,read,write
    source=read(ORIGINAL/'SOURCES1163.json')
    for row in source['books']:
        bid=row['book'];old=ROOT/row['raw']['path']
        raw=old.read_bytes() if old.exists() else urllib.request.urlopen(row['url'],timeout=15).read()
        assert hashlib.sha256(raw).hexdigest()==row['raw']['sha256']
        s=raw.decode('utf-8-sig');a=re.search(r'\*\*\* START OF .*?\*\*\*',s,re.I);z=re.search(r'\*\*\* END OF .*?\*\*\*',s,re.I);assert a and z
        normalized=unicodedata.normalize('NFKD',s[a.end():z.start()].lower()).encode('ascii','ignore').decode();normalized=re.sub('[^a-z]+',' ',normalized).strip()
        assert hashlib.sha256(normalized.encode()).hexdigest()==row['normalized']['sha256']
        (G/f'books/PG{bid}.raw.txt').write_bytes(raw);(G/f'books/PG{bid}.txt').write_text(normalized)
    write(R/'SOURCES1163.json',source)
def main():
    if len(sys.argv)>1 and sys.argv[1]=='--books-child':books();return
    p=argparse.ArgumentParser();p.add_argument('--destination',required=True);a=p.parse_args();dest=Path(a.destination).resolve()
    assert dest.is_relative_to(ROOT/'generated') and not dest.exists(),'Use a new destination inside repository generated/'
    os.environ['M99_GENERATED_ROOT']=str(dest);os.environ['M99_RESULTS_ROOT']=str(dest/'receipts')
    from m99_1163_common import G,R,child,read,write,pin
    for script,args,cap,tag in [('scripts/m99_1163_reproduce.py',['--books-child'],180,'books'),('scripts/m99_1163_admission.py',['build'],60,'build'),('scripts/m99_1163_admission.py',['pilot',G/'pilot_result.json',10],120,'pilot')]:
        result=child(script,args,cap,'reproduction_'+tag);assert result['final']['reason']=='EXIT',result
    actual=read(G/'pilot_result.json');expected=read(ORIGINAL/'COPYSTRUCT_PILOT1163.json')
    for x,y in zip(actual['rows'],expected['rows']):
        for key in ('seed','positive','null','margin','pass_positive','paired_win'):assert x[key]==y[key],(x['case'],key)
    assert actual['successes']==expected['successes']==3 and not actual['admitted']
    write(R/'COPYSTRUCT_PILOT1163.json',actual)
    result=child('scripts/m99_1163_replay.py',[],120,'reproduction_replay');assert result['final']['reason']=='EXIT'
    write(R/'REPRODUCTION1163.json',dict(status='PASS',source='Committed public-book hashes and source/key/window recipes; original ignored answers never read',pilot_successes=3,source_replays=8,physical_packets=16,expected=pin(ORIGINAL/'COPYSTRUCT_PILOT1163.json')))
    print(json.dumps(dict(status='PASS',destination=str(dest),pilot_successes=3,physical_packets=16)))
if __name__=='__main__':main()
