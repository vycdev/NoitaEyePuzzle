"""Post-freeze comparison of independently computed geometry and exact roots."""
from cr1242_io import *
from cr1242_stage0 import dump
from cr1242_skeleton import load_raw,signature,census
from cr1242_ties import DSU
from cr1242_model import packet
import itertools

def partition(lengths,edges):
    d=DSU(lengths)
    for x,y in edges:d.add(x,y)
    return d

def pairs(groups):
    return {tuple(sorted((tuple(x),tuple(y)))) for row in groups for x,y in itertools.combinations(row,2)}

def matching(dom):
    owner={}
    def aug(x,seen):
        for y in sorted(dom[x]):
            if y in seen:continue
            seen.add(y)
            if y not in owner or aug(owner[y],seen):owner[y]=x;return True
        return False
    return all(aug(x,set()) for x in sorted(dom,key=lambda x:len(dom[x])))

def root(ct,sites,actions,opening,mask,windows=None,bridge=False):
    n=max(map(len,ct));reach=[set(sites)]
    for t in range(n-1):reach.append({a[x] for a in actions for x in reach[-1]})
    dom={g:set(range(83)) for g in range(83)}
    for row in ct:
        for t,g in enumerate(row):dom[g]&=reach[t]
    if not matching(dom):return dict(status='UNSAT',reason='exact unrestricted image Hall matching')
    d=partition(list(map(len,ct)),opening+mask)
    prefix={};outgoing={}
    for b,row in enumerate(ct):
        word=[]
        for t,g in enumerate(row):
            z=d.find((b,t));state=tuple(word);edge=(state,z)
            if edge in prefix and prefix[edge]!=g:return dict(status='UNSAT',reason='identical known class-prefix word and letter emit different glyphs',cell=[b,t])
            prefix[edge]=g;outgoing.setdefault(state,set()).add(g);word.append(z)
            if len(outgoing[state])>27:return dict(status='UNSAT',reason='more than27distinct emissions at common prefix')
    if any(x==y for row in ct for x,y in zip(row,row[1:])):return dict(status='UNSAT',reason='immediate repeat impossible under fixed law')
    if windows is not None:
        for i,w in enumerate(windows):
            b,s=w['left'];c,t=w['right'];k=w['length']
            if signature(ct[b][s:s+k])!=signature(ct[c][t:t+k]):return dict(status='UNSAT',reason='nonbijective copied action word',window=i)
    if bridge and ct[5][54]!=ct[7][58]:return dict(status='UNSAT',reason='equal full prefix products and inner entry must emit equal glyphs')
    return dict(status='SURVIVES',reachable_sizes=[len(v) for v in reach[:10]],naming_matching=True,
                qualification='exact necessary relaxation, no full-key or full-plaintext SAT claim')

if __name__=='__main__':
    checkpoint('stage1_comparison_stage2_roots')
    old=json.loads(read('results/coreskel3_1225_20261109/SKELETON1225.json','post-freeze S3 data comparison'))
    new=json.loads(read(OUT/'SKELETON_FREEZE1242.json','own pushed skeleton'))
    ct=load_raw('Eye');lengths=list(map(len,ct));d=DSU(lengths)
    opening=[];mask=[];copy=[]
    for edge in new['opening']:
        if d.add(*edge):opening.append(edge)
    # Rebuild the declared S3 contract after comparison: its mask is the
    # 17body0/body1returns, not every incidental triple-return equality.
    for t in range(24,49):
        if ct[0][t]==ct[1][t] and d.add((0,t),(1,t)):mask.append([[0,t],[1,t]])
    windows=[dict(left=[w['i'],w['start']],right=[w['j'],w['other_start']],length=w['length']) for w in old['windows']]
    for i,w in enumerate(windows):
        b,s=w['left'];c,t=w['right']
        for off in range(w['length']):
            if d.add((b,s+off),(c,t+off)):copy.append(dict(left=[b,s+off],right=[c,t+off],window=i,offset=off))
    old_pairs=pairs(old['classes']);replica_pairs=pairs(d.groups());new_pairs=pairs(new['classes'])
    assert old_pairs==replica_pairs
    assert (len(opening),len(mask),len(copy))==(109,17,252)
    allscan=json.loads(read(OUT/'SKELETON_CENSUS1242.json','own frozen span census'))
    def tag(w):return (*w['left'],*w['right'],w['length'])
    selected={tag(w) for w in new['windows']};original={tag(w) for w in windows}
    allrows={tag(w) for w in allscan['packets']['Eye']['all_maximal_spans']}
    window_comparison=[dict(**w,in_independent_all_maximal=tag(w) in allrows,in_independent_selected=tag(w) in selected) for w in windows]
    assert all(v['in_independent_all_maximal'] for v in window_comparison)
    extra_mask=[e for e in new['mask'] if tuple(sorted(map(tuple,e))) not in pairs(partition(lengths,opening+mask).groups())]
    diff=dict(utc=utc(),verdict='DIFFERENT',contract_replay='REPLICATED: all378independent S3ties, all18maximal windows;109+17+252 exactly',
        distinction='The independently selected hypothesis has109+32+263=404ties and25windows; this is an expanded discovery/selection rule, not a corrected S3 contract. Never silently replace S3 with it.',
        independent_counts=dict(opening=109,mask=32,copy=263,total=404,windows=25),S3_counts=old['tie_counts'],
        windows=window_comparison,selected_missing_original=sorted(original-selected),selected_extra=sorted(selected-original),
        extra_mask_basis=extra_mask,all_missing_equality_pairs=sorted(old_pairs-new_pairs),all_extra_equality_pairs=sorted(new_pairs-old_pairs),
        bridge=dict(left=[5,54],right=[7,58],literal=True,glyph=ct[5][54],is_a_S3_window_start=False),
        effect_scope={'1228':'Historical S2/S2c or source-specific deaths must retain their original tie contract; extra discovered ties cannot be used to strengthen an old exclusion.',
                     '1230':'S3source hosts use the378tie contract. New404tie hypothesis has added and removed equalities, so affected necessary roots are reported separately in the tail.',
                     '1233':'Actual18window/fullbridge model and corrected survival unaffected by exact contract replay; full discovery set is a different source prior.',
                     '1238':'ACTDECuses S3plusbridge: numeric data agree with the reconstructed contract; no beam source opened.',
                     '1239':'Finite naming census uses the physical law without additional S3source restrictions, so expanded source hypotheses cannot invalidate its empty physical key census.'})
    dump('SKELETON_DIFF1242.json',diff)
    dump('S3_CONTRACT_REPLAY1242.json',dict(utc=utc(),opening=opening,mask=mask,copy=copy,windows=windows,classes=d.groups(),counts=dict(opening=109,mask=17,copy=252,total=378),partition_exact=True))
    p=packet(0);rows=[]
    for label in ['Eye']+[f'parent{i}' for i in range(8)]:
        a=load_raw(label)
        rows.append(dict(packet=label,R=root(a,p['sites'],p['actions'],opening,mask),
                         own=root(a,p['sites'],p['actions'],opening,mask,windows,True),
                         discovery_R=root(a,p['sites'],p['actions'],new['opening'],new['mask']),
                         discovery_own=root(a,p['sites'],p['actions'],new['opening'],new['mask'],new['windows'],True),
                         S3_isomorphs=sum(signature(a[w['left'][0]][w['left'][1]:w['left'][1]+w['length']])==signature(a[w['right'][0]][w['right'][1]:w['right'][1]+w['length']]) for w in windows),
                         S3_window_entry_equal=sum(a[w['left'][0]][w['left'][1]]==a[w['right'][0]][w['right'][1]] for w in windows),
                         bridge_equal=a[5][54]==a[7][58]))
    assert all(v['R']['status']==v['own']['status']=='SURVIVES' for v in rows)
    dump('MODEL_ROOTS1242.json',dict(utc=utc(),rows=rows,R_survivors=9,own_survivors=9,unknown_key_fit=False))
    dump('MODEL_DIFF1242.json',dict(utc=utc(),chronology_difference=None,known_packets='28/28exact,28756characters',
        serialization_fixes=['site/action rows interleaved, not sites followed by rows','output values indexed by shared class, expanded to cells'],
        numeric_spec='Both notes give the general update equation but omit fixed numeric table entries; the expressly allowed known-key data supply them. Six fixed-table variants independently replay.',
        geometry_terminology='All18S3window starts differ, while(5,54)/(7,58)is a separate legacy entrance comparison. Do not call it one of the18S3window starts. The legal full-prefix-product bridge is explicit in both notes and the serialized controls, so no model change is required.',
        resolved=True,stage3_allowed=True,source_contract='Use the replicated378tie S3contract plus one anchor equality and full prefix-product equality; do not substitute the404tie discovery hypothesis.'))
    print('DIFFERENT discovery; exact S3contract378/378; all18windows rediscovered; selected shared',len(original&selected),'missing',len(original-selected),'extra',len(selected-original))
    print('R9/9,own9/9, independent discovery own',sum(v['discovery_own']['status']=='SURVIVES' for v in rows))
    checkpoint('stage1_and_stage2_complete')
