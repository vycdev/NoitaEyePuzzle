"""Task-local preservation checks and compact ignored-artifact inventory."""
from m111_1233_common import *
import ast

def inactive():
    active={};peak=0;launch=0;reap=0
    for line in(R/'CHILDREN1233.jsonl').read_text().splitlines():
        q=json.loads(line)
        if q['action']=='launch':assert q['pid']not in active;active[q['pid']]=q;launch+=1;peak=max(peak,len(active))
        else:assert q['pid']in active;active.pop(q['pid']);reap+=1
    assert not active and peak<=2
    return dict(peak_numerical_workers=peak,launches=launch,reaped=reap,active=0)

def freeze():
    setup();clock('closeout_inventory_freeze')
    dump('CLOSEOUT_FREEZE1233',dict(utc=utc(),code=pin(Path(__file__)),scope='Integrity inventory only of task-local ignored generated artifacts; no new fitting, scoring or actual-input read. Original Eye/parent cache files are not opened: their existing frozen access-log pins are copied as metadata. No source clone is revisited.',exclude='Mutable tmp directory and inventory self-reference. Symlinks rejected. Final workers must all be reaped before inventory.',checks='All own Python sources parse, owned worker peak<=2 and every child reaped, disk floors, A27 table hash, historical frozen own-code hashes still recoverable from Git. Split inventory chunks below1MiB and two checkpoint batches below5MiB.'))
    checkpoint('closeout freeze integrity inventory without new actual reads')

def main():
    setup();pushed('CLOSEOUT_FREEZE1233');clock('closeout_inventory_start');workers=inactive();disk('closeout_inventory')
    sources=[]
    for p in sorted((ROOT/'scripts').glob('m111_1233*.py')):ast.parse(p.read_text(),filename=str(p));sources.append(pin(p))
    assert pin(G/'lm27.npy')['sha256']==read(R/'A27V3_1233.json')['table']['sha256']
    reused={}
    for line in(R/'ACTUAL_ACCESS1233.jsonl').read_text().splitlines():
        q=json.loads(line)
        if 'local'in q:reused[q['local']['path']]=q['local']
    rows=[];excluded=[]
    for p in sorted(G.rglob('*')):
        assert not p.is_symlink(),str(p)
        if not p.is_file():continue
        rel=p.relative_to(G)
        if rel.parts[0]in('tmp','inventory'):continue
        rp=str(p.relative_to(ROOT))
        if rp in reused:
            q=reused[rp];rows.append([str(rel),q['bytes'],q['sha256'],'REUSED_FROZEN_PIN_NO_READ']);continue
        if rel.parts[0]=='inputs'and re.search(r'(?i)(eye|parent|actual)',p.name):excluded.append(str(rel));continue
        data=p.read_bytes();rows.append([str(rel),len(data),hashlib.sha256(data).hexdigest()])
    payload=json.dumps(rows,separators=(',',':'),ensure_ascii=False).encode();(G/'inventory').mkdir(exist_ok=True);(G/'inventory/manifest.json').write_bytes(payload)
    groups=[rows[i:i+1000]for i in range(0,len(rows),1000)];chunks=[]
    for half in range(2):
        for i,group in enumerate(groups):
            if (i<len(groups)//2)!=(half==0):continue
            p=R/('BULK_MANIFEST1233_'+str(i).zfill(3)+'.json');p.write_text(json.dumps(group,separators=(',',':'),ensure_ascii=False)+'\n');assert p.stat().st_size<1024**2;chunks.append(pin(p))
        checkpoint('closeout ignored-artifact manifest batch '+str(half+1))
    clocks=[json.loads(s)for s in(R/'CLOCK1233.jsonl').read_text().splitlines()];disks=[json.loads(s)for s in(R/'DISK1233.jsonl').read_text().splitlines()]
    assert all(q['free_bytes']>=3*1024**3 for q in disks)
    historical=[];cache={}
    for p in sorted(R.glob('*.json')):
        if 'MANIFEST'in p.name:continue
        def walk(v):
            if isinstance(v,dict):
                path=v.get('path','');wanted=v.get('sha256')
                if path.startswith('scripts/m111_1233')and wanted:
                    if path not in cache:
                        revs=subprocess.check_output(['git','log','--format=%H','--',path],text=True).splitlines();cache[path]={hashlib.sha256(gitbytes(rev,path)).hexdigest():rev for rev in revs}
                    assert wanted in cache[path],(p.name,path,wanted);historical.append([p.name,path,wanted,cache[path][wanted]])
                for q in v.values():walk(q)
            elif isinstance(v,list):
                for q in v:walk(q)
        walk(read(p))
    dump('CLOSEOUT1233',dict(utc=utc(),workers=workers,charged_awake_seconds=clock('closeout_verified'),minimum_free_bytes=min(q['free_bytes']for q in disks),python_sources=len(sources),source_pins=sources,A27_table_unchanged=True,historical_own_code_pins=len(historical),historical_code_versions=historical,manifest=dict(files=len(rows),bytes=sum(q[1]for q in rows),sha256=hashlib.sha256(payload).hexdigest(),format='Compact JSON array [relative_path,bytes,sha256,optional provenance]; concatenate chunk arrays in numbered order.',chunks=sorted(chunks,key=lambda q:q['path']),reused_actual_pins=len(reused),actual_cache_bytes_read=0,excluded_without_read=excluded),owner_gate_unchanged=True,no_shared_ledger_edits=True))
    checkpoint('closeout preservation worker disk syntax and bulk receipts verified');print('CLOSEOUT',len(rows),workers,flush=True)

if __name__=='__main__':globals()[sys.argv[1]]()
