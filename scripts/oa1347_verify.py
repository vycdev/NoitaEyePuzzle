"""Independent ls-tree coverage replay and commit-message supplement, step 1347."""
import collections
import hashlib
import json
import time
import oa1347 as m


def main():
    m.checkpoint('coverage_verification_start')
    records=[json.loads(x) for x in (m.OUT/'checkpoints.jsonl').read_text().splitlines()]
    deadline=next(x['monotonic'] for x in records if x['stage']=='stage2_start')+4200
    census=json.loads((m.OUT/'repository_census.json').read_text())['repositories']
    checks=[]
    for row in census:
        name=row['repo'].split('/')[1]
        dest=m.BULK/'history'/name
        directory=m.BULK/'repos'/(name+'.git')
        manifest=json.loads((dest/'blobs.json').read_text())
        expected={(p,r['blob']) for r in manifest for p in r['paths']}
        observed=set()
        metadata=(dest/'commits.tsv').read_text().splitlines()
        eligible=[line.split('\t')[0] for line in metadata if int(line.split('\t')[1])<m.CUTOFF]
        all_count=int(m.git(directory,['rev-list','--all','--count']).strip())
        assert all_count==row['all_commits']==len(metadata)
        for commit in eligible:
            if time.monotonic()>=deadline:
                raise TimeoutError('70 minute Stage2 deadline')
            for entry in m.git(directory,['ls-tree','-r','-z',commit]).split(b'\0'):
                if not entry:continue
                meta,path=entry.split(b'\t',1)
                mode,kind,oid=meta.split()
                if kind==b'blob':
                    observed.add((path.decode('utf8',errors='surrogateescape'),oid.decode()))
        assert observed==expected,(name,len(observed-expected),len(expected-observed))
        # Commit messages are supplementary text; they do not inflate file-version counts.
        log=m.git(directory,['log','--all','--format=%H%x00%ct%x00%B%x00'])
        (dest/'commit_messages.txt').write_bytes(log)
        fields=log.decode(errors='replace').split('\0')
        messages=collections.Counter()
        with (dest/'commit_message_hits.jsonl').open('w') as f:
            for i in range(0,len(fields)-2,3):
                oid,date,body=fields[i].strip(),fields[i+1],fields[i+2]
                if int(date)>=m.CUTOFF:continue
                hits=m.text_hits(body,[])
                if hits:
                    f.write(json.dumps({'commit':oid,'text':body,'hits':hits})+'\n')
                    messages.update(h['category'] for h in hits)
        check={'repo':row['repo'],'pass':True,'eligible_snapshots_replayed':len(eligible),
               'path_blob_bindings':len(observed),'commit_message_hit_counts':dict(messages)}
        checks.append(check)
        m.save('coverage_verification.json',{'all_pass':True,'method':'Independent git ls-tree -r -z for EVERY eligible snapshot; exact path/blob-set equality against cached-tree traversal. git rev-list --all --count checks commit enumeration.',
               'repositories':checks})
        m.checkpoint('coverage_repository_verified',**check)
    m.checkpoint('coverage_verification_end',snapshots=sum(x['eligible_snapshots_replayed'] for x in checks))


if __name__=='__main__':
    main()
