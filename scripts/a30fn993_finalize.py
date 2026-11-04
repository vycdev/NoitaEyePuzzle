"""Post-run stable bulk inventory and delivery accounting; no scientific calls.

Run after every generated-log writer has exited, without redirecting this helper
into generated/. The inventory excludes itself to avoid a self-referential hash.
The frozen scientific scripts and all plant/gate/Eye verdicts remain untouched.
"""
from a30fn993_common import *
def main():
    full=G/'GENERATED_INVENTORY993.json';files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file()and p!=full:
            files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
    write(full,dict(files=files,files_count=len(files),self_excluded=True,final_logs_closed=True))
    write(R/'GENERATED_MANIFEST993.json',dict(inventory_path=str(full.relative_to(ROOT)),sha256=sha(full),bytes=full.stat().st_size,files=len(files),bulk_bytes=sum(x['bytes']for x in files),self_excluded=True))
    clock('final_delivery_inventory_checkpoint',bulk_files=len(files),scientific_helpers_finished=True)
    a=read(R/'ACCOUNT993.json')
    a.update(checkpoint_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_minutes=elapsed()/60,conservative_machine_minutes=used()/60)
    write(R/'ACCOUNT993.json',a)
    p=ROOT/'notes/A30_FREE_NAMING_20261104.md';s=p.read_text()
    s=re.sub(r'Checkpoint \*\*[0-9.]+/240 awake minutes\*\*, \*\*[0-9.]+/300 conservative machine minutes\*\*',f"Checkpoint **{a['awake_minutes']:.3f}/240 awake minutes**, **{a['conservative_machine_minutes']:.3f}/300 conservative machine minutes**",s)
    p.write_text(s)
    print(canon(dict(awake_minutes=a['awake_minutes'],machine_minutes=a['conservative_machine_minutes'],files=len(files))))
if __name__=='__main__':main()
