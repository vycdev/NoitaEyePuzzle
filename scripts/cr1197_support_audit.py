"""Finite-source support controls and terminal-window sensitivity audit.

The frozen generator's start menu is range(len(text)-49), reserving one terminal
character. Adding the last possible49-character window can create support only
if a necessary prefix branching threshold is crossed at depth5,9,20or24.
"""
import json,random
from cr1197_common import *
from cr1197_sources import Continuous,normalize,body_text,assert_tree
from cr1197_stat import legal_random_packet

def main():
    clock('stage4_finite_source_support_audit')
    abc='abcdefghijklmnopqrstuvwxyz '
    planted=legal_random_packet(random.Random(1197500950),27)
    strings=[''.join(abc[c] for c in row) for row in planted]
    toy=(' zzxxyyzz '*7).join(strings)+' zzz '*20
    src=Continuous(toy);assert src.support['root_pairs']>0
    for i in range(40):
        p,provenance=src.packet(random.Random(1197501000+i));assert_tree(p)
        assert all(toy[x['continuous_start']:x['continuous_start']+49]==row for row,x in zip(p,provenance))
    panel=json.loads((OUT/'PANEL1197.json').read_text());rows=[]
    for cell in panel['rows']:
        if cell['status']!='EMPTY_SOURCE_SUPPORT':continue
        raw=body_text(cell['book'])
        if cell['role']=='word_list':
            import re
            raw=' '.join(sorted(set(re.findall(r'[a-zåäö]+',raw.lower()))))
        text,_=normalize(raw,cell['alphabet']);last=len(text)-49;threshold_crossings=[];detail=[]
        for depth,threshold in [(5,3),(9,2),(20,3),(24,3)]:
            prefix=text[last:last+depth];next_char=text[last+depth];observed=set();s=text.find(prefix)
            while 0<=s<last:
                observed.add(text[s+depth]);s=text.find(prefix,s+1)
            cross=len(observed)<threshold and len(observed|{next_char})>=threshold
            if cross:threshold_crossings.append(depth)
            detail.append(dict(depth=depth,old_branches=len(observed),new_branches=len(observed|{next_char}),threshold=threshold,crossing=cross))
        # If a threshold does cross, directly build the enlarged start menu by
        # appending one extra sentinel character; the index then includes last.
        enlarged=None
        if threshold_crossings:
            newer=Continuous(text+' ');enlarged=newer.support
            assert newer.support['root_pairs']==0,(cell['id'],newer.support)
        rows.append(dict(id=cell['id'],book=cell['book'],alphabet=cell['alphabet'],role=cell['role'],
                         branch_thresholds=detail,crossings=threshold_crossings,
                         inclusive_end_support=enlarged or 'UNCHANGED_ZERO_BY_THRESHOLD_PROOF'))
    dump('SUPPORT_AUDIT1197',dict(utc=utc(),status='PASS',toy_packets=40,empty_cells=len(rows),rows=rows,
         frozen_offset_menu='range(len(text)-49); one final character reserved',
         inclusive_last_window_result='Every frozen zero-support cell remains zero-support when the final possible49-character window is admitted.',
         note='Support validation only; no band is regraded or extended.'))
    print('SUPPORT_AUDIT PASS',len(rows),flush=True)
if __name__=='__main__':main()
