"""Independent graph controls for blind synthetic copy trimming."""
from ce1312_legacy_run import *

def reachability(edges):
    graph=[set() for _ in CELLS]
    for a,b in edges:
        u,v=OFF[a[0]]+a[1],OFF[b[0]]+b[1]
        graph[u].add(v);graph[v].add(u)
    seen=set();groups=[]
    for u in range(len(CELLS)):
        if u in seen:continue
        stack=[u];seen.add(u);cc=[]
        while stack:
            x=stack.pop();cc.append(list(CELLS[x]))
            for y in graph[x]:
                if y not in seen:seen.add(y);stack.append(y)
        groups.append(sorted(cc))
    return sorted(groups,key=lambda g:g[0])

def reference(row,rule):
    base=geometry()['S3']['fixed_background']
    if row.get('historical_unresolved'):return reachability(base)
    windows=row['windows'];edits=set(map(tuple,row['selected_edits']));atoms=[]
    for w in windows:
        if w['n']<rule.get('min_length',0):continue
        incident=any((w['i'],w['s']+k) in edits or (w['j'],w['t']+k) in edits for k in range(w['n']))
        if incident and rule.get('drop_punctured_window'):continue
        for k in range(w['n']):
            if k<rule['trim'] or w['n']-1-k<rule['trim']:continue
            a=[w['i'],w['s']+k];b=[w['j'],w['t']+k]
            if row['core_labels'][OFF[a[0]]+a[1]]==row['core_labels'][OFF[b[0]]+b[1]]:
                atoms.append((a,b,(w['i'],w['j'],w['t']-w['s'])))
    partitions=[reachability(base+[[a,b] for a,b,g in atoms])]
    if rule.get('redundant_alignment'):
        for gg in set(g for a,b,g in atoms):
            partitions.append(reachability(base+[[a,b] for a,b,g in atoms if g!=gg]))
    signatures=list(zip(*(labels(p) for p in partitions)));buckets=collections.defaultdict(list)
    for c,sig in zip(CELLS,signatures):buckets[sig].append(list(c))
    out=sorted(buckets.values(),key=lambda g:g[0])
    if rule.get('max_copy_class'):
        edges=base+[[a,b] for g in out if len(g)<=rule['max_copy_class'] for a,b in itertools.combinations(g,2)]
        out=reachability(edges)
    return out

def run():
    clock('trim_controls_before');rules=read(R/'MENU.json')['rules'];base=geometry()['S3']['fixed_background'];basegroups=partition(L,base)
    tests=[]
    def fixture(ws,edits=()):
        return dict(windows=ws,selected_edits=edits,core_labels=labels(build(ws,base,())))
    w=lambda i,j,s=40,n=24:dict(id=0,i=i,j=j,s=s,t=s,n=n)
    single=fixture([w(3,5)])
    assert trim(single,dict(trim=4,redundant_alignment=True))==basegroups
    nested=fixture([w(3,5),w(3,5,42)])
    assert trim(nested,dict(trim=4,redundant_alignment=True))==basegroups
    triangle=fixture([w(3,4),w(3,5),w(4,5)])
    assert summary(trim(triangle,dict(trim=4,redundant_alignment=True)))['independent_ties']==126+32
    assert trim(single,dict(trim=12))==basegroups
    assert trim(fixture([w(3,5)],[(3,50)]),dict(trim=4,drop_punctured_window=True))==basegroups
    assert trim(triangle,dict(trim=4,max_copy_class=2))==basegroups
    fixtures=[single,nested,triangle,fixture([w(3,5)],[(3,50)]),dict(historical_unresolved=True)]
    for ri,row in enumerate(fixtures+[eye_row()]+loadlines(G/'dev.jsonl')):
        for rule in rules:
            actual=trim(row,rule);expected=reference(row,rule)
            assert actual==expected,('TRIM_REFERENCE_MISMATCH',ri,rule['name'])
            # A hidden answer field cannot alter any blind feature or tie.
            assert trim(dict(row,plaintext='unavailable',key='unavailable'),rule)==actual
            tests.append((ri,rule['name']))
    dump('TRIM_CONTROLS',dict(passed=True,hand_fixtures=6,reference_partition_checks=len(tests),
        answer_field_invariance_checks=len(tests),reference='Independent BFS reachability and joint partition signatures; no Union, meet or trimming implementation reused.',
        hand_controls=['single support removed','nested same-alignment hits count once','three-body triangle retains32 independent ties',
            'empty central interval','window incident to blind puncture removed','class-size cap removes triangle']))
    clock('trim_controls_checkpoint',checks=len(tests))

if __name__=='__main__':run()
