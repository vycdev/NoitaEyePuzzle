"""Rebuild frozen scientific bulk from seeds without reading the old packets."""
from sg1328_common import *
from sg1328_run import verify,unchecked

def child(limit=0):
    p=verify();manifest=read(R/'BULK_MANIFEST.json');out=G/'replayed'
    (out/'packets').mkdir(parents=True,exist_ok=True);(out/'metrics').mkdir(exist_ok=True)
    groups=collections.defaultdict(list);raw=collections.defaultdict(list);total=0
    entries=[x for x in manifest['files'] if '/packets/' in x['path']]
    for row in entries[:limit or None]:
        stem=Path(row['path']).stem;parts=stem.split('_')
        tag,lang,law=parts[:3];i=int(parts[-1]);li=('en','fi').index(lang)
        phase=0 if tag=='diag' else int(tag)
        hi=int(parts[3][1:]) if len(parts)==5 else None
        seed=seed_for(phase,li,law,i)
        spacing=random.Random(seed+17*10**12).choice(testable(hi)) if hi and law!='GENERIC' else None
        pp=plant(lang,law,seed,i,s=spacing,phase='dev' if phase in (0,1,2) else 'fresh')
        path=out/'packets'/(stem+'.json');write(path,pp)
        actual=pin(path)
        assert (actual['bytes'],actual['sha256'])==(row['bytes'],row['sha256']),stem
        key=stem.rsplit('_',1)[0]
        groups[key].append((i,dict(language=lang,law=law,seed=seed,book=pp['book'],spacing=pp['spacing'],**vector(pp['ciphertext']))))
        if tag=='diag':raw[key].append((i,vector(unchecked(pp))))
        total+=1
        if total%100==0:print(json.dumps(dict(rebuilt_packets=total,utc=utc())),flush=True)
    if not limit:
        expected={Path(x['path']).name:x for x in manifest['files'] if '/metrics/' in x['path']}
        for tag,items in groups.items():
            rows=[x for _,x in sorted(items)]
            obj=dict(conditioned=rows,unconditioned=[x for _,x in sorted(raw[tag])]) if tag.startswith('diag_') else rows
            path=out/'metrics'/(tag+'.json');write(path,obj);actual=pin(path);ref=expected[path.name]
            assert (actual['bytes'],actual['sha256'])==(ref['bytes'],ref['sha256']),path.name
    write(out/'REPLAY.json',dict(status='PASS',packets=total,full=not bool(limit),
        exact_packet_hashes=True,all_metric_hashes=not bool(limit),raw_eye_reads=0))
    print(json.dumps(dict(status='PASS',rebuilt_packets=total,full=not bool(limit))),flush=True)

def main():
    if len(sys.argv)>1 and sys.argv[1]=='child':child(int(sys.argv[2]));return
    limit=int(sys.argv[1]) if len(sys.argv)>1 else 0
    assert shutil.disk_usage(ROOT).free>=6*1024**3
    with (G/'replay.log').open('w') as log:
        proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__)),'child',str(limit)],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
        try:rc=proc.wait(timeout=1800)
        except subprocess.TimeoutExpired:
            proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait()
            raise
    print((G/'replay.log').read_text()[-3000:]);assert rc==0

if __name__=='__main__':main()
