"""Cross-check raw files against Git blob identities and first-parent metadata."""
import json
from history import R,G,read,API,pin,FILES
from pathlib import Path


def main():
    report=json.loads((R/'source.json').read_text())
    timeline=json.loads((R/'timeline.json').read_text())
    out={}
    for s,record in report['refs'].items():
        par=record['parent']
        if par in timeline['events']:
            date=timeline['events'][par]['date']
        else:
            c=json.loads(read(par[:8]+'.meta',API+'/git/commits/'+par))
            assert c['sha']==par
            date=c['committer']['date']
        print(par,date,s,record['date'],flush=True)
        if s in timeline['events']:
            assert timeline['events'][s]['parents'][0]==par
        changes={name for name in FILES if report['files'][par][name]!=report['files'][s][name]}
        assert changes==set(record['changed'])
        out[s]=dict(parent=par,parent_date=date,commit_date=record['date'],paths=sorted(changes))
    for k,data in timeline['snapshots'].items():
        for f,meta in data.items():
            name=G/(k[:8]+'_'+Path(f).name)
            assert (pin(name.read_bytes()) if name.exists() else None)==meta
    # Check absence against the direct utils directory at both March snapshots.
    absent=[]
    for s in report['files']:
        if not report['files'][s][FILES[-1]]:
            entries=json.loads(read(s[:8]+'.dir',API+'/contents/source/utils?ref='+s))
            assert entries and 'random' in {e['name'] for e in entries}
            assert 'vector_utils' not in {e['name'] for e in entries}
            absent.append(s)
    (R/'parents.json').write_text(json.dumps(dict(pairs=out,absent_dirs=absent),indent=2)+'\n')


if __name__=='__main__':
    main()
