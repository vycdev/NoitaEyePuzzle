#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 678 authentication, inventory and independent physical fixture replay."""
import collections, hashlib, json, pathlib, shutil, subprocess, time
ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(__file__).resolve().parent
SRC = pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10')
BASE = pathlib.Path('results/r63_fine_strength_sweep_20261030')
ARMS = ['K0'] + [f'R_{i}_3' for i in range(3, 9)]

def digest(p):
    h = hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda: f.read(1048576), b''): h.update(chunk)
    return h.hexdigest()

def codec(k, values, inverse=False):
    deck = k['deck'][:]; queue = [None] * k['d']; last = None; history = []
    result = []; guards = selected = 0
    for value in values:
        if k['kind'] == 'K0': shift = 0
        elif k['kind'] == 'LF4': shift = sum(history)
        else: shift = sum(x + 1 for x in queue if x is not None)
        n = len(k['read'])
        if k['kind'] == 'RAIL': sites = [2*((a+shift) % (len(deck)//2)) for a in range(n)]
        elif k['kind'] == 'LF4': sites = [k['read'][(shift-a) % n] for a in range(n)]
        else: sites = [k['read'][(a+shift) % n] for a in range(n)]
        faces = [deck[x] for x in sites]
        guard = faces.index(last) if k['guard'] and last in faces else -1
        if guard >= 0: faces[guard] = deck[k['spare']]; guards += 1
        if len(set(faces)) != n or (k['guard'] and last in faces): raise ValueError('bad bank')
        a = faces.index(value) if inverse else value
        emitted = faces[a]; result.append(a if inverse else emitted); selected += guard == a
        old = queue.pop(0) if queue else a
        if k['d']: queue.append(a)
        perm = k['S'] if old is None else k['actions'][old]
        deck = [deck[p] for p in perm]
        history = (history + [a])[-3:] if k['kind'] == 'LF4' else []
        last = emitted
    return result, guards, selected

def main():
    started=time.monotonic(); manifest=json.loads((ROOT/BASE/'GENERATED_MANIFEST.json').read_text())
    freeze=json.loads((ROOT/BASE/'INSTRUMENT_FREEZE.json').read_text()); checks=[]
    for x in freeze['files']:
        p=(SRC if '/generated/' in x['path'] else ROOT)/x['path']; checks.append({'path':x['path'],'match':p.is_file() and p.stat().st_size==x['bytes'] and digest(p)==x['sha256']})
    names=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl','generated/pilot/jobs.json','generated/pilot/packets.jsonl','generated/pilot/rows.jsonl','generated/closure/generated/authenticated_fixture/packets.jsonl','generated/discovery_fixtures.json']
    by={x['path']:x for x in manifest['files']}
    for name in names:
        rel=str(BASE/name); x=by[rel]; p=SRC/rel
        ok=p.is_file() and p.stat().st_size==x['bytes'] and digest(p)==x['sha256']
        checks.append({'path':rel,'match':ok})
        if ok:
            target=OUT/'generated'/name.removeprefix('generated/'); target.parent.mkdir(parents=True,exist_ok=True); shutil.copyfile(p,target)
    # Preserve historical freeze mismatch while continuing non-main controls.
    mismatches = [x for x in checks if not x['match']]
    if any(x['path'].endswith(('jobs.json','packets.jsonl','rows.jsonl','discovery_fixtures.json')) for x in mismatches): raise RuntimeError(json.dumps(mismatches))
    groups=collections.defaultdict(list)
    for line in (OUT/'generated/main/packets.jsonl').open():
        p=json.loads(line)
        if not p['control']: groups[p['trial']].append(p)
    inventory=[]
    for trial,ps in sorted(groups.items()):
        assert [p['id'] for p in ps]==ARMS
        p=ps[0]; assert all(q['pt']==p['pt'] and q['key']['deck']==p['key']['deck'] and q['source_hash']==p['source_hash'] for q in ps)
        rails=ps[1:]
        for q in rails:
            k=q['key']; dose=k['dose']; rail=set(k['rail'])
            for tape,order in zip(k['tapes'],k['pair_orders']):
                assert tape==order[:dose] and len(set(sum(tape,[])))==2*dose
                assert sum(a in rail for a,b in tape)==(20*dose*2+41)//82
                assert all((a in rail)==(b in rail) for a,b in tape)
        assert all(a['key']['pair_orders']==b['key']['pair_orders'] for a,b in zip(rails,rails[1:]))
        inventory.append({'trial':trial,'language':p['language'],'book':p['book'],'lengths':[len(x) for x in p['pt']],'arms':[x['id'] for x in ps]})
    assert len(groups)==64
    count=chars=0; kinds=collections.Counter()
    for line in (OUT/'generated/closure/generated/authenticated_fixture/packets.jsonl').open():
        p=json.loads(line)
        if p.get('control') or 'pt' not in p: continue
        k=p['key']; kinds[k['kind']]+=1
        for plain,cipher in zip(p['pt'],p['S']):
            enc,_,_=codec(k,plain); dec,_,_=codec(k,cipher,True)
            assert enc==cipher and dec==plain
            chars+=len(plain)
        count+=1
    receipt={'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'elapsed_seconds':time.monotonic()-started,'checks':checks,'inventory':inventory,'fixture_packets':count,'fixture_characters':chars,'fixture_kinds':dict(kinds)}
    (OUT/'PRECHECK.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps({k:v for k,v in receipt.items() if k not in ('checks','inventory')},indent=2))
if __name__=='__main__': main()
