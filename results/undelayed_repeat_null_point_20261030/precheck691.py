#!/usr/bin/env python3
"""Read-only provenance precheck and independently expressed graph controls.

Does not open Eye data or produce research samples. The census remains gated on
its actual runner and end-to-end controls; this is not a substitute for them.
"""
import collections, datetime, hashlib, itertools, json, pathlib, subprocess

ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')
OUT=pathlib.Path(__file__).resolve().parent
START=datetime.datetime.fromisoformat('2026-10-30T11:51:09+00:00')

def clock(stage):
    now=datetime.datetime.now(datetime.timezone.utc)
    r={'stage':stage,'utc':now.isoformat(),'charged_awake_seconds':(now-START).total_seconds(),'remaining_seconds':10800-(now-START).total_seconds()}
    with (OUT/'CLOCK.jsonl').open('a') as f: f.write(json.dumps(r,sort_keys=True)+'\n')
    if r['remaining_seconds']<=1200: raise TimeoutError('delivery reserve')

def digest(b): return hashlib.sha256(b).hexdigest()
def verify(path,entry):
    b=path.read_bytes()
    return len(b)==entry['bytes'] and digest(b)==entry['sha256']

def provenance():
    clock('authentication_before')
    p661='results/repeat_map_delay_tension_20261030/'
    p644='results/r63_held_out_card_20261030/'
    inputs=[]; errors=[]
    def checked(rel,entry,commit=None):
        p=ROOT/rel
        try:
            good=verify(p,entry)
            if commit:
                old=subprocess.run(['git','-C',str(ROOT),'show',f'{commit}:{rel}'],check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE).stdout
                good=good and digest(old)==entry['sha256'] and len(old)==entry['bytes']
            inputs.append({'path':str(p),'bytes':entry['bytes'],'sha256':entry['sha256'],'commit':commit,'match':good})
            if not good: errors.append(rel+': pin mismatch')
        except (OSError,subprocess.CalledProcessError) as e:
            errors.append(rel+': '+str(e))
            inputs.append({'path':str(p),'match':False,'error':str(e)})
    # Check the explicitly named 661 worker and its frozen pin against 661 commit.
    seal=json.loads((ROOT/p661/'PRE_FRESH_SEAL.json').read_text())
    worker=next(x for x in seal['files'] if x['path']==p661+'worker661.cjs')
    checked(worker['path'],worker,'99caea60')
    # 661 authenticated closure from 644; authenticate each explicitly listed path.
    a=json.loads((ROOT/p661/'AUTHENTICATION.json').read_text())
    for e in a['files']: checked(e['path'],e,'5e91fa8c')
    # 644 authenticated the 632 closure. Do not read its confirmation packets.
    a632=json.loads((ROOT/p644/'AUTHENTICATION.json').read_text())
    for e in a632['code']: checked(e['path'],e,a632['commit'])
    # Only public book entries from the named 632 generated manifest.
    books=[e for e in a632['generated'] if '/generated/public/' in e['path']]
    for e in books: checked(e['path'],e)
    out={'status':'PASS' if not errors else 'INCOMPLETE','inputs':inputs,'errors':errors,'books_checked':len(books),'description':'Pin check only; not yet a verified production factory closure or scored cohort.'}
    (OUT/'INPUTS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
    clock('authentication_checkpoint')
    return out

def uf(n,edges):
    parent=list(range(n))
    def root(i):
        while parent[i]!=i:
            parent[i]=parent[parent[i]]; i=parent[i]
        return i
    for i,j in edges:
        a,b=root(i),root(j)
        if a!=b: parent[a]=b
    sizes=collections.Counter(root(i) for i in range(n)); non=[v for v in sizes.values() if v>1]
    return sum(non),len(non),sum(v-1 for v in non)

def bfs(n,edges):
    adj=[set() for _ in range(n)]
    for i,j in edges: adj[i].add(j);adj[j].add(i)
    unseen=set(range(n)); sizes=[]
    while unseen:
        start=unseen.pop(); stack=[start]; count=0
        while stack:
            i=stack.pop();count+=1
            for j in adj[i]:
                if j in unseen: unseen.remove(j);stack.append(j)
        if count>1: sizes.append(count)
    return sum(sizes),len(sizes),sum(i-1 for i in sizes)

def graphs():
    clock('graph_controls_before')
    pairs=list(itertools.combinations(range(5),2))
    for mask in range(1<<len(pairs)):
        e=[x for i,x in enumerate(pairs) if mask>>i&1]
        assert uf(5,e)==bfs(5,e)
    assert uf(5,[(0,1),(1,2),(0,2)])==(3,1,2)
    assert uf(5,[])==(0,0,0)
    v={'status':'PASS','graphs':1024,'routes':['independent union-find','breadth-first traversal'],'limitations':'Preliminary graph arithmetic only. Does not exercise the canonical detector, passage-edge construction, actual census runner or consumer.'}
    (OUT/'GRAPH_PRECHECK.json').write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
    clock('graph_controls_checkpoint')

if __name__=='__main__':
    provenance();graphs()
