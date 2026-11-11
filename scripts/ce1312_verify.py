"""Independent graph and occurrence controls for COPYEND puzzle ties."""
from ce1312_run import *

def reach(edges):
    graph=[set() for _ in CELLS]
    for a,b in edges:
        u,v=OFF[a[0]]+a[1],OFF[b[0]]+b[1];graph[u].add(v);graph[v].add(u)
    seen=set();out=[]
    for u in range(len(CELLS)):
        if u in seen:continue
        todo=[u];seen.add(u);cc=[]
        while todo:
            x=todo.pop();cc.append(list(CELLS[x]))
            for y in graph[x]:
                if y not in seen:seen.add(y);todo.append(y)
        out.append(sorted(cc))
    return sorted(out,key=lambda x:x[0])

def reference(row,fs,rule):
    base=geometry()['S3']['fixed_background'];ee=[]
    if not row.get('historical_unresolved') and not row.get('unresolved'):
        for f in fs:
            w=f['window'];n=w['n']
            if f['forward_passed_tests']<rule.get('min_tests',0):continue
            if rule.get('max_chance') is not None and f['control']['chance_pass_likelihood']>rule['max_chance']:continue
            if f['keep_start']>=f['keep_stop']:continue
            for k in range(n):
                if k<max(0,f['keep_start']-rule.get('keep_untested',0)) or k>=min(n,f['keep_stop']+rule.get('keep_untested',0)):continue
                a=[w['i'],w['s']+k];b=[w['j'],w['t']+k]
                if row['core_labels'][OFF[a[0]]+a[1]]==row['core_labels'][OFF[b[0]]+b[1]]:
                    ee.append((a,b,(w['i'],w['j'],w['t']-w['s'])))
    parts=[reach(base+[[a,b] for a,b,g in ee])]
    if rule.get('redundant_alignment'):
        for excluded in sorted({g for a,b,g in ee}):parts.append(reach(base+[[a,b] for a,b,g in ee if g!=excluded]))
    # Joint reachability signatures implement the intersection independently.
    maps=[]
    for pp in parts:
        dd={tuple(c):tuple(pp[i][0]) for i,g in enumerate(pp) for c in g};maps.append(dd)
    buckets=collections.defaultdict(list)
    for c in CELLS:buckets[tuple(dd[c] for dd in maps)].append(list(c))
    return sorted(buckets.values(),key=lambda g:g[0])

def run():
    clock('verification_before');menu=read(R/'MENU.json')['rules'];fb={r['case']:r['features'] for r in loadlines(G/'dev_features.jsonl')}
    rows=loadlines(DEV)+[dict(eye_row(),case='eye')];fb['eye']=read(G/'eye_features.json')
    tested=0;features_checked=0;graph_generated=0
    for row in rows:
        fs=fb[row['case']]
        if row['case']=='eye':ct=eye()
        else:
            corpus=corpora();solver,_=packet(row['law'],row['language'],row['source'],row['seed'],corpus,row['index']%2,q=.5);ct=solver['ciphertext']
        for f in fs:
            w=f['window'];n=w['n']
            # Glyph identities from regenerated ciphertext, independent of
            # the map-walk implementation. Every accepted arrow must agree.
            x=ct[w['i']][w['s']:w['s']+n];y=ct[w['j']][w['t']:w['t']+n]
            for k in range(n):
                assert f['forward_tested'][k]==(x[k] in x[:k] or y[k] in y[:k])
                assert f['reverse_tested'][k]==(x[k] in x[k+1:] or y[k] in y[k+1:])
                assert f['tested_either'][k]==(x.count(x[k])>1 or y.count(y[k])>1)
                features_checked+=1
        for rule in menu:
            actual=apply(row,fs,rule);assert actual==reference(row,fs,rule),(row['case'],rule)
            assert apply(dict(row,plaintext='no answer',key='no key'),fs,rule)==actual
            atoms=atom_features(row,fs,rule,actual)
            graph_generated+=reach(geometry()['S3']['fixed_background']+[[a['a'],a['b']] for a in atoms])==actual
            tested+=1
    # New/new, repeated arrow, and conflicting arrow tiny controls.
    assert walk([0,1,0],[3,4,3])[0]==[False,False,True]
    assert walk([0,1,0],[3,4,3],True)[0]==[True,False,False]
    assert walk([0,1,0],[3,4,5])[2]==[False,False,True]
    assert not any(walk([0,1,2],[3,4,5])[0])
    pins=read(R/'PRECHECK.json')['input_pins']+read(R/'PINS.json')['inputs']
    assert all(pin(ROOT/p['path'])==p for p in pins)
    dump('VERIFICATION',dict(passed=True,independent_partition_checks=tested,answer_field_invariance=tested,
        occurrence_label_checks=features_checked,direct_window_graphs_equal_final_partition=graph_generated,
        graph_comparisons=tested,hand_controls=4,historical_pins_unchanged=True,
        limitation='This checks development and Eye geometry without fitting any Eye puzzle key. Held-out fresh outcomes are not rerun or tuned.'))
    clock('verification_checkpoint',checks=tested,occurrences=features_checked,graph_generated=graph_generated)

if __name__=='__main__':run()
