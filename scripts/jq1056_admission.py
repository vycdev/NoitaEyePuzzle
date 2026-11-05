"""Frozen1021 menu admission and BLK4 transport for the1050 runner copy."""
from jq1056_common import ROOT, OUT, G, sha, read
import hashlib
import importlib.util
import json

ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
SHAPE = [30,30,30,6,11,6,25,25,25]

def require(test, reason):
    if not test: raise ValueError('REFUSED1056: '+reason)

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def mapped(row):
    return [a for i in range(0,len(row),4) for a in reversed(row[i:i+4])]

def transport(prefixes):
    rows = []
    for text,n,length in zip(prefixes,SHAPE,L):
        original = [ABC.index(c) for c in text[:n]]+[-1]*(length-n)
        row = mapped(original)
        while row and row[-1] < 0: row.pop()
        rows.append(row)
    return rows

def validate_packet(raw,A,parse):
    p = parse(raw)
    require(A == p['A'] == p['WA'] == 27 and p['N'] == 83 and p['B'] == 9,'framing/alphabet')
    require(p['cap'] == 60 and p['limit'] == 1 and p['mode'] == 0 and p['fault'] == 0 and
            p['skip'] == -1 and p['e'] == 1 and p['orth'] == 1,'cap/limit/e/orthography')
    require(p['domains'] == [list(range(27)),list(range(27)),[0],[0]] and
            p['fixed'] == [-1]*83,'keyword domain/naming')
    require(list(map(len,p['ct'])) == L and list(map(len,p['crib'])) == [32,32,32,8,12,8,28,28,28],
            'body/transported crib lengths')
    require(all(type(c) is int and 0 <= c < 83 for r in p['ct'] for c in r) and
            all(-1 <= c < 27 for r in p['crib'] for c in r),'symbol range')
    mask = transport(['a'*n for n in SHAPE])
    require([[a < 0 for a in r] for r in p['crib']] == [[a < 0 for a in r] for r in mask],
            'BLK4 wildcard placement')
    return p

def physical_module():
    path = ROOT/'scripts/wm1021_physical.py'
    gate = read(ROOT/'results/whole_message_1021_20261104/GATE1021.json')
    require(sha(path) == gate['files']['scripts/wm1021_physical.py'],'independent physical checker hash')
    spec = importlib.util.spec_from_file_location('physical1056',path)
    m = importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    return m

def preflight():
    package = read(OUT/'PACKAGE1056.json')
    require(read(OUT/'PINS1056.json')['status'] == 'PASS','pin stage failed')
    for path,expected in package['metadata'].items():
        require(sha(ROOT/path) == expected,'metadata hash '+path)
    for path,expected in package['payload_hashes'].items():
        require(sha(ROOT/path) == expected,'payload/menu hash '+path)
    paths = package['paths'];meta = ROOT/'results/whole_message_1021_20261104'
    gate = read(meta/'GATE1021.json');gr = read(meta/'GATE_RESULT1021.json')
    proto = read(meta/'EYE_RUN1021.json');draft = read(meta/'REQUEST_DRAFT_1021.json')
    nulls = read(OUT/'HISTORICAL_NULLS1056.json')
    require(gr['passed'] and gr['plant_passes'] == 4 and gr['negative_caps'] == 0 and
            gr['negative_keys'] == 0 and gr['negative_calls'] == 8,'gate admission')
    require(nulls['status'] == 'PASS' and nulls['calls'] == 400 and nulls['all_exhaustive_empty'],
            'Eye-parent null validation')
    require(sha(ROOT/paths['gated']) == gate['binary_sha256'] and
            sha(ROOT/paths['tables/A27.actions']) == gate['table_sha256'],'engine/table pin')
    require(gate['cap'] == 60 and gate['limit'] == 1 and gate['e'] == 1 and gate['orth'] and
            proto['A'] == 27 and proto['design']['id'] == 'BLK4_reverse','frozen settings')
    original = read(ROOT/paths['original_menu']);menu = read(ROOT/paths['EYE_MENU1021.json'])
    flat = [(k,i,e) for k in ['real','D1','D2'] for i,e in enumerate(original[k],1)]
    require(len(menu) == len(flat) == 4200,'menu length')
    for rank,(mapped_entry,(kind,index,entry)) in enumerate(zip(menu,flat),1):
        require(mapped_entry == dict(rank=rank,local_rank=index,kind=kind,id=entry['id'],
                                     crib=transport(entry['prefixes'])),'BLK4 menu transport')
    full = read(ROOT/paths['REQUEST_DRAFT_1021.json'])
    require(not full['capped'] and len(full['remaining']) == draft['remaining'] == 3562,'remaining/caps')
    jobs = []
    for item in full['remaining']:
        e = menu[item['rank']-1]
        require(e['rank'] > 638 and item == dict(rank=e['rank'],kind=e['kind'],id=e['id'],
                crib_sha256=digest(e['crib'])),'pending rank/ID/crib')
        jobs.append(dict(name=f'EYE1021_BLK4_r{e["rank"]:05d}',A=27,arm='BLK4_A27',kind=e['kind'],
                         rank=e['rank'],entry_id=e['id']))
    require([j['rank'] for j in jobs] == list(range(639,4201)),'pending order')
    return package,jobs

def production_plan(packet):
    package,jobs = preflight()
    controls = read(OUT/'RUNNER_CONTROLS1056.json')
    require(controls['status'] == 'PASS' and controls['request_allowed'],'FAILED_CONTROL')
    require(controls['runner_sha256'] == sha(ROOT/'scripts/jq1056_runner.py'),'untested runner')
    for path,expected in controls['receipts'].items():
        require(sha(ROOT/path) == expected,'control receipt hash '+path)
    menu = read(ROOT/package['paths']['EYE_MENU1021.json'])
    ct = read(ROOT/package['paths']['EYE_INPUT1021.json'])['ciphertext']
    for j in jobs:j['raw_input'] = packet(27,ct,menu[j['rank']-1]['crib'])
    return jobs

def replay_plan(path,validate):
    package,_ = preflight()
    spec = read(path)
    require(spec.get('mode') == 'COMPLETED1021_REPLAY','historical replay only')
    journal = {r['tag']:r for r in map(json.loads,(ROOT/package['paths']['calls1021.jsonl']).read_text().splitlines())}
    jobs = [];eyes = set()
    for i,item in enumerate(spec['calls']):
        name = item['source_name'];old = journal[name]
        require(name.startswith(('GATE_p','EYE_PARENT_')),'not an admitted historical call')
        require(sha(ROOT/item['input_path']) == item['input_sha256'] == old['input_sha256'] and
                sha(ROOT/item['output_path']) == item['output_sha256'] == old['output_sha256'],'replay source hash')
        raw = (ROOT/item['input_path']).read_text();validate(raw,27)
        if name.startswith('EYE'):eyes.add(name)
        jobs.append(dict(name=f'replay_{i:06d}_{name}',source_name=name,A=27,kind='replay',arm='REPLAY',
                         raw_input=raw,reference_output_path=item['output_path'],reference_output_sha256=item['output_sha256']))
    require(len(eyes) <= 12,'at most12 historical Eye calls')
    return jobs
