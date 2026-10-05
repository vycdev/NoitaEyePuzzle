#!/usr/bin/env python3
"""Frozen synthetic natural-text capability calibration; no puzzle input."""
import argparse, hashlib, json, math, os, subprocess, sys, time, unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
SOLVER = ROOT / 'scripts' / 'variable_unit_source_search.py'
PGREADER = ROOT / 'scripts' / 'homophonic_source_screen.py'
REFS = {
    'EN': ('data/reference_texts/kalevala_english_pg5186.txt', 'e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
    'FI': ('data/reference_texts/kalevala_finnish_pg7000.txt', '23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631', 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ'),
}
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
SETTINGS = {
    'schema': 'variable-unit-natural-calibration-started-v1',
    'hypothesis': 'A shared 83-entry variable-unit homophonic key can encode eight independent natural-text spans; unchanged finite-source solver recovers a literal witness from each common 8000-character source window.',
    'recipe': 'NFC, uppercase, retain only the exact language alphabet; fit corpus prefix through floor(0.60*N); overlapping ngram counts; duplicate each singleton letter twice; remaining slots split floor(rem/2) bigrams and remaining trigrams, ranked descending count then lexicographic; fixed 8000-char window at floor(.65*N); body starts offset 257 then previous end + 17; longest matching unit then smallest eligible label, adjacent labels unequal; any block fails construction without adjustment.',
    'lengths': list(LENGTHS), 'dictionary_size': 83, 'singleton_multiplicity': 2,
    'window_length': 8000, 'window_fraction': .65, 'training_fraction': .60,
    'initial_window_offset': 257, 'inter_body_gap': 17,
    'solver': 'scripts/variable_unit_source_search.py::solve unchanged',
    'solver_max_unit_length': 3, 'node_cap': 200000, 'wallclock_cap_seconds_per_language_process': 60,
    'selection': 'one deterministic planted instance per language; no rerolls, no setting changes; preserve solver witness exactly.',
    'decision': 'report MATCHED_FINITE_SOURCE / EXCLUDED_FINITE_SOURCE / UNKNOWN_NODE_CAP / UNKNOWN_TIMEOUT and exact planted-key/text/offset recovery; no pooled p-value or puzzle-origin claim.',
    'references': {k: {'path': v[0], 'sha256_expected': v[1]} for k,v in REFS.items()},
}

def sha(b): return hashlib.sha256(b).hexdigest()
def source_id(p):
    b=p.read_bytes(); return {'path':str(p.relative_to(ROOT)), 'sha256':sha(b), 'bytes':len(b)}
def nfc_letters(text, alphabet):
    t=unicodedata.normalize('NFC', text).upper()
    t=unicodedata.normalize('NFC', t)
    return ''.join(c for c in t if c in alphabet)
def build_dictionary(train, alphabet):
    singles=[c for c in alphabet for _ in range(2)]
    rem=83-len(singles); nb=rem//2; nt=rem-nb
    def ranked(n):
        from collections import Counter
        counts=Counter(train[i:i+n] for i in range(max(0,len(train)-n+1)))
        return sorted(counts, key=lambda u:(-counts[u],u))
    bi=ranked(2)[:nb]; tri=ranked(3)[:nt]
    if len(bi)!=nb or len(tri)!=nt: raise ValueError('insufficient distinct training ngrams')
    units=singles+bi+tri
    if len(units)!=83: raise ValueError('dictionary size mismatch')
    return units, {'singletons':singles,'bigrams':bi,'trigrams':tri}
def plant(window, units):
    bylen={n:{} for n in (1,2,3)}
    for label,u in enumerate(units): bylen[len(u)].setdefault(u,[]).append(label)
    bodies=[]; plain=[]; starts=[]; ends=[]; used=[]; cursor=257; previous_end=None
    for n in LENGTHS:
        if previous_end is not None: cursor=previous_end+17
        p=cursor; codes=[]; chunks=[]; prior=None
        for _ in range(n):
            options=[]
            for width in (3,2,1):
                u=window[p:p+width]
                if len(u)==width and u in bylen[width]:
                    labs=[x for x in bylen[width][u] if x!=prior]
                    if labs: options.append((width,min(labs),u))
            if not options: return {'status':'CALIBRATION_CONSTRUCTION_FAIL','at_offset':p,'body_index':len(bodies),'emitted':len(codes),'target':n}
            width,label,u=max(options,key=lambda x:(x[0],-x[1]))
            codes.append(label); chunks.append(u); p+=width; prior=label
        bodies.append(codes); plain.append(''.join(chunks)); starts.append(cursor); ends.append(p); used.append(sorted(set(codes)))
        previous_end=p
        if p>len(window): raise ValueError('plant crossed fixed window')
    return {'status':'PLANTED','bodies':bodies,'plaintexts':plain,'starts':starts,'ends':ends,'used_labels':used}

def worker(lang):
    marker=HERE/'STARTED.json'; out=HERE/f'{lang}_result.json'
    if not marker.exists() or out.exists(): raise FileExistsError('missing marker or existing language output')
    m=json.loads(marker.read_text(encoding='utf-8'))
    if m['settings']!=SETTINGS: raise ValueError('frozen settings mismatch')
    for p,h in ((Path(__file__),m['sources']['driver']['sha256']),(SOLVER,m['sources']['solver']['sha256']),(PGREADER,m['sources']['pg_reader']['sha256'])):
        if sha(p.read_bytes())!=h: raise ValueError('frozen source changed')
    rel, expected, alphabet=REFS[lang]; blob=(ROOT/rel).read_bytes(); got=sha(blob)
    if got!=expected: raise ValueError('reference SHA mismatch')
    import types
    pg=types.ModuleType('pg_helper'); pg.__file__=str(PGREADER); exec(compile(PGREADER.read_bytes(),str(PGREADER),'exec'),pg.__dict__)
    raw=blob.decode('utf-8',errors='strict'); body=pg.pg_body(raw); normalized=nfc_letters(body,alphabet)
    train_end=math.floor(.60*len(normalized)); window_start=math.floor(.65*len(normalized))
    window=normalized[window_start:window_start+8000]
    if len(window)!=8000: raise ValueError('fixed source window unavailable')
    units,parts=build_dictionary(normalized[:train_end],alphabet)
    planted=plant(window,units)
    common={'language':lang,'reference':{'path':rel,'sha256':got,'bytes':len(blob)},'normalized_length':len(normalized),
            'training_chars':train_end,'window_start_in_normalized_text':window_start,'window_chars':len(window),
            'dictionary_parts':parts,'dictionary':units,'dictionary_sha256':sha(json.dumps(units,ensure_ascii=False,separators=(',',':')).encode()),
            'plant':planted}
    if planted['status']!='PLANTED':
        out.write_text(json.dumps({'status':'CALIBRATION_CONSTRUCTION_FAIL',**common},ensure_ascii=False,indent=2),encoding='utf-8'); return
    sys.path.insert(0,str(ROOT/'scripts'))
    import variable_unit_source_search as solver
    sources=[window]*len(planted['bodies'])
    result=solver.solve(planted['bodies'],sources,max_unit_length=3,node_cap=200000)
    solver.verify(planted['bodies'],sources,result,max_unit_length=3)
    recovered_plain=None if result['key'] is None else [''.join(result['key'][c] for c in b) for b in planted['bodies']]
    keymatch=(result['key'] is not None and all(result['key'].get(c)==units[c] for b in planted['bodies'] for c in set(b)))
    offsetmatch=(result['placements'] is not None and all(result['placements'][i]==[planted['starts'][i],planted['ends'][i]] for i in range(8)))
    common.update({'solver_result':result,'recovered_plaintexts':recovered_plain,'planted_key_exact_on_used_labels':keymatch,
                   'planted_offsets_exact':offsetmatch,'recovered_plaintexts_exact':recovered_plain==planted['plaintexts'],
                   'source_windows_passed':'same fixed 8000-character window independently searchable for each body',
                   'limitations':['conditional capability plant from public text; not evidence that puzzle uses this model','one instance per language; no significance or origin inference']})
    out.write_text(json.dumps(common,ensure_ascii=False,indent=2),encoding='utf-8')

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--language',choices=['EN','FI']); ap.add_argument('--worker',action='store_true'); a=ap.parse_args()
    marker=HERE/'STARTED.json'
    if a.worker:
        worker(a.language); return
    if a.language is not None: ap.error('coordinator runs both fixed languages')
    if marker.exists(): raise FileExistsError('exclusive STARTED already exists; no rerun')
    src={'driver':source_id(Path(__file__)),'solver':source_id(SOLVER),'pg_reader':source_id(PGREADER)}
    payload={'settings':SETTINGS,'sources':src,'created_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'input_read_after_marker':True}
    with marker.open('x',encoding='utf-8') as f: json.dump(payload,f,ensure_ascii=False,indent=2); f.write('\n')
    for lang in ('EN','FI'):
        try:
            cp=subprocess.run([sys.executable,str(Path(__file__)), '--worker','--language',lang],cwd=ROOT,timeout=60,capture_output=True,text=True)
            if cp.returncode!=0:
                (HERE/f'{lang}_worker_error.txt').write_text(f'exit={cp.returncode}\n{cp.stderr[-3000:]}',encoding='utf-8')
        except subprocess.TimeoutExpired:
            (HERE/f'{lang}_result.json').write_text(json.dumps({'status':'UNKNOWN_TIMEOUT','language':lang,'settings':SETTINGS},indent=2),encoding='utf-8')
    print('completed coordinator; inspect only fresh EN_result.json and FI_result.json')
if __name__=='__main__': main()
