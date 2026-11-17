"""Supplement the table-body heuristic with explicit 26/27 row-size declarations."""
import collections
import hashlib
import json
import re
import oa1347 as m


def main():
    pattern=re.compile(r'\[\s*(?:26|27)\s*\]|\b(?:rows?|height|size|length|count)\s*[:=]\s*(?:26|27)\b',re.I)
    assert pattern.search('char alphabet[27][83];')
    assert pattern.search('rows = 26')
    m.checkpoint('dimension_supplement_start')
    census=json.loads((m.OUT/'repository_census.json').read_text())['repositories']
    summary=[]
    for row in census:
        name=row['repo'].split('/')[1]
        dest=m.BULK/'history'/name
        manifest=json.loads((dest/'blobs.json').read_text())
        objects=m.Objects(m.BULK/'repos'/(name+'.git'))
        count=versions=0
        try:
            with (dest/'dimension_hits.jsonl').open('w') as f:
                for entry in manifest:
                    if entry['encoding']=='binary':continue
                    kind,raw=objects.read(entry['blob'])
                    assert hashlib.sha256(raw).hexdigest()==entry['sha256']
                    text,encoding=m.decode_text(raw)
                    hits=[{'line':n,'text':line[:1500]} for n,line in enumerate(text.splitlines(),1) if pattern.search(line)]
                    if hits:
                        count+=len(hits);versions+=1
                        f.write(json.dumps({**entry,'hits':hits})+'\n')
        finally:
            objects.close()
        summary.append({'repo':row['repo'],'control':row['control'],'matches':count,'versions':versions})
    m.save('dimension_supplement.json',{'pattern':pattern.pattern,'repositories':summary,
             'positive_controls':['char alphabet[27][83]','rows = 26'],
             'meaning':'Potential row dimensions; ordinary code must be reviewed in context. Counts do not add file versions.'})
    m.checkpoint('dimension_supplement_end')


if __name__=='__main__':
    main()
