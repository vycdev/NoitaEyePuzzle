"""Compact receipts from step 1347's owned public-source history cache only."""
import collections
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BULK = ROOT/'generated/oa1347'
OUT = ROOT/'results/outside_asr_1347_20261117'


def main():
    census=json.loads((OUT/'repository_census.json').read_text())['repositories']
    groups={}
    for control,label in [(False,'23 new histories'),(True,'6 previously walked controls')]:
        rows=[r for r in census if r['control']==control and r.get('status')=='complete']
        hits,versions=collections.Counter(),collections.Counter()
        for r in rows:
            hits.update(r['hit_lines']);versions.update(r['hit_versions'])
        groups[label]={'repositories':len(rows),'all_commits':sum(r['all_commits'] for r in rows),
            'selected_commits':sum(r['selected_commits'] for r in rows),
            'blobs':sum(r['historical_blob_versions'] for r in rows),
            'text_versions':sum(r['text_versions'] for r in rows),
            'text_bytes':sum(r['text_bytes'] for r in rows),
            'hit_lines':dict(hits),'hit_versions':dict(versions),
            'deleted_events':sum(r['path_events'].get('D',0) for r in rows),
            'rename_events':sum(r['path_events'].get('R',0) for r in rows)}
    (OUT/'hit_summary.json').write_text(json.dumps(groups,indent=2)+'\n')
    lines=['# Historical text scan counts','',
        'Counts include bundled libraries. A hit is a screening match, not an Eye lead. ',
        'Versions count once per repository/category; line counts retain repeated historical revisions.',
        'Commits are reachable through the cloned advertised refs; cutoff is before 2020-11-01 UTC.',
        '', '| Repository | Role | Eligible/all commits | Text/blob versions | Eye/glyph | Secret/message | Card/permutation | 83 | Prose |',
        '|---|---|---:|---:|---:|---:|---:|---:|---:|']
    for r in census:
        h=r.get('hit_lines',{})
        lines.append('| '+r['repo'].split('/')[1]+' | '+('control' if r['control'] else 'new')+' | '+
           str(r.get('selected_commits','?'))+'/'+str(r.get('all_commits','?'))+' | '+
           str(r.get('text_versions','?'))+'/'+str(r.get('historical_blob_versions','?'))+' | '+
           ' | '.join(str(h.get(k,0)) for k in ('eye_glyph','cipher_secret_message','card_deck_permutation','number83','long_prose'))+' |')
    lines += ['','| Screening category | New: matches / versions | Controls: matches / versions |',
              '|---|---:|---:|']
    new,ctrl=list(groups.values())
    for k in sorted(set(new['hit_lines'])|set(ctrl['hit_lines'])|{'table_83','literal_alphabet_83','literal_alphabet_27'}):
        lines.append('| '+k+' | '+str(new['hit_lines'].get(k,0))+' / '+str(new['hit_versions'].get(k,0))+
                     ' | '+str(ctrl['hit_lines'].get(k,0))+' / '+str(ctrl['hit_versions'].get(k,0))+' |')
    (OUT/'hit_tables.md').write_text('\n'.join(lines)+'\n')
    # Lossless deduplication of scanner excerpts, preserving every source location.
    focus,prose= {},{}
    for r in census:
        if r.get('status')!='complete': continue
        name=r['repo'].split('/')[1]
        for line in (BULK/'history'/name/'hits.jsonl').read_text().splitlines():
            record=json.loads(line)
            for h in record['hits']:
                target=prose if h['category']=='long_prose' else focus
                key=(r['repo'],tuple(record['paths']),h['category'],h['text'])
                if key not in target:
                    target[key]={'repo':r['repo'],'paths':record['paths'],**h,'locations':[]}
                target[key]['locations'].append({'blob':record['blob'],'line':h['line'],
                    'commit':record['example_commit']})
    (BULK/'review_focus.json').write_text(json.dumps(list(focus.values()),ensure_ascii=True)+'\n')
    (BULK/'review_prose.json').write_text(json.dumps(list(prose.values()),ensure_ascii=True)+'\n')
    print(json.dumps(groups,indent=2))
    print('Deduplicated focus excerpts:',len(focus),'prose excerpts:',len(prose))


if __name__=='__main__':
    main()
