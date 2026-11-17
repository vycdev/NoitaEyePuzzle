"""Replay step 1347's cached public histories after the identifier-token correction."""
import json
import shutil
import time
import oa1347 as m


def main():
    m.checkpoint('identifier_scan_correction_start')
    records=[json.loads(x) for x in (m.OUT/'checkpoints.jsonl').read_text().splitlines()]
    deadline=next(x['monotonic'] for x in records if x['stage']=='stage2_start')+4200
    assert any(h['category']=='card_deck_permutation' for h in m.text_hits('CCard m_deck; GetCard();',[]))
    assert any(h['category']=='eye_glyph' for h in m.text_hits('class EyeEncoder {};',[]))
    shutil.copyfile(m.OUT/'repository_census.json',m.OUT/'repository_census_initial.json')
    census=json.loads((m.OUT/'repository_census.json').read_text())
    for row in census['repositories']:
        assert row['status']=='complete'
        name=row['repo'].split('/')[1]
        dest=m.BULK/'history'/name
        for filename in ['hits.jsonl','hit_index.json']:
            shutil.copyfile(dest/filename,dest/('initial_'+filename))
        m.scan_repository(m.BULK/'repos'/(name+'.git'),row,deadline)
        m.save('repository_census.json',census)
    m.save('scan_correction.json',{
        'reason':'Word boundaries missed identifiers including CCard/m_deck. Card/deck/permutation search now includes substrings; all categories also test CamelCase/underscore-split identifiers.',
        'preservation':'Initial census is committed separately; initial per-version hits and the initial runner are retained in ignored bulk.',
        'same_clones_trees_cutoff_and_source_inputs':True,
        'network_requests_during_correction':0,
        'additional_positive_controls':['CCard m_deck GetCard','EyeEncoder'],
        'complete_replays':len(census['repositories'])})
    m.checkpoint('stage2_content_scan_end',complete=len(census['repositories']))


if __name__=='__main__':
    main()
