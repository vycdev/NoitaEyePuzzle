"""Compact only task resource metadata after its foreground driver has stopped.

No model, menu, decoder, budget, status or per-entry receipt is changed. Exact
original journal bytes and individual monitor files remain in ignored storage.
"""
from fg1179_common import *
if __name__=='__main__':
 assert sys.argv[1:]==['--driver-stopped'],'Call only after the driver has exited'
 p=R/'CHILDREN1179.jsonl';raw=p.read_bytes();rows=[json.loads(s)for s in raw.splitlines()];assert all(x['reaped']for x in rows)
 h=hashlib.sha256(raw).hexdigest();archive=G/f'logs/CHILDREN1179_full_{h[:16]}.jsonl'
 if archive.exists():assert archive.read_bytes()==raw
 else:archive.write_bytes(raw)
 keys=['tag','reason','returncode','reaped','seconds','cap_seconds','memory_cap_bytes','peak_rss_bytes','wait4_rss_bytes','wait4_ru_maxrss','successful_libproc_samples']
 compact=[{k:x[k]for k in keys if k in x}for x in rows]
 assert len(compact)==len(rows)and all(all(y[k]==x[k]for k in y)for x,y in zip(rows,compact))
 temp=G/'tmp/compact_resource_journal.jsonl';temp.write_text(''.join(canon(x)+'\n'for x in compact));os.replace(temp,p)
 meta=R/'RESOURCE_JOURNAL1179.json';obj=read(meta)if meta.exists()else dict(snapshots=[])
 obj['snapshots'].append(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),entries=len(rows),original_bytes=len(raw),full_original=pin(archive),compacted=pin(p),reason='Prospective1MiB results-blob budget. All resource measurements and row order retained; exact argv, sample details and log pins retained in the full journal and individual generated monitor files.'))
 write(meta,obj);print(canon(obj['snapshots'][-1]),flush=True)
