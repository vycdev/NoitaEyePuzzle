"""Synthetic-first, staged batch seal / grading primitives.

Historical failed-control remains binding: no saved input route is offered.
These primitives alone do not constitute the frozen full census protocol.
"""
import hashlib,json
from pathlib import Path
from fractions import Fraction
import audit_route as route
import pipeline

def blob(value):return (json.dumps(value,sort_keys=True,separators=(',',':'))+'\n').encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(path,value):
    p=Path(path);p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(blob(value))
def read(path):return json.loads(Path(path).read_text())
def seal(root,paths,destination):
    root=Path(root);entries=[]
    for name in sorted(paths):
        p=root/name
        if not p.is_file():raise ValueError('seal input missing')
        b=p.read_bytes();entries.append({'path':name,'sha256':sha(b),'bytes':len(b)})
    dump(root/destination,{'entries':entries});return sha((root/destination).read_bytes())
def verify(root,manifest,expected_hash):
    root=Path(root);p=root/manifest
    if sha(p.read_bytes())!=expected_hash:raise ValueError('seal changed')
    entries=read(p)['entries']
    for e in entries:
        b=(root/e['path']).read_bytes()
        if len(b)!=e['bytes'] or sha(b)!=e['sha256']:raise ValueError('sealed file changed')
    return True

def encode_reduced(packet,binary,coefficient=route.tc_mass):
    classes,witnesses=pipeline.enumerate_packet(packet,binary)
    reduced=pipeline.reduce_source(packet,classes,coefficient)
    return {'catalogue':pipeline.serialise(classes,reduced),'witnesses':[witnesses[t] for t in sorted(witnesses)]}

def parse_reduced(catalogue):
    classes={};reduced={}
    for r in catalogue:
        text=tuple(r['plaintext']);counts={tuple(q[:3]):q[3] for q in r['coefficients']}
        if text in classes or route.canonical(text)!=text:raise ValueError('class identity')
        mass=Fraction(r['class_mass']);source=Fraction(r['source_likelihood']);weight=Fraction(r['A_weight'])
        if mass*source!=weight:raise ValueError('rational weight')
        classes[text]=counts;reduced[text]=(mass,source,weight)
    return classes,reduced

def grade_batch(root,seal_name,seal_hash,truths):
    root=Path(root);verify(root,seal_name,seal_hash)
    manifest=read(root/seal_name);records=[]
    for e in manifest['entries']:
        packet=read(root/e['path']);identity=packet['identity']
        if identity not in truths:raise ValueError('missing truth')
        _,red=parse_reduced(packet['catalogue']);g=route.grade(red,truths[identity]);report=route.report(g)
        records.append({'identity':identity,'grade':{k:str(v) if isinstance(v,Fraction) else list(v) if isinstance(v,tuple) else v for k,v in g.items()},'report':report})
    if len(records)!=len(truths):raise ValueError('identity cardinality')
    return records

def historical_comparison(own,historical):
    if set(own)!=set(historical):raise ValueError('identity mismatch')
    for ident in sorted(own):
        ours,ored=parse_reduced(own[ident]);theirs=route.historical_adapter(historical[ident])
        route.compare({ident:ours},{ident:theirs})
        for t in ours:
            expected=route.keymass(ours[t]);
            if ored[t][0]!=expected:raise ValueError(f'mass mismatch {ident}')
    return {'status':'AGREES','identities':len(own),'classes':sum(len(v) for v in own.values())}

def saved_census_authorized():
    # This guard has no override and checks the preserved original receipt.
    pipeline.saved_census_authorized()

def truths_after_seal(root,manifest,expected_hash,case_inputs,books):
    # No historical answer/evaluator reads; only an in-memory source factory.
    # This function checks the catalogue seal before creating any truth.
    verify(root,manifest,expected_hash)
    from source_factory import regenerate
    result={}
    for identity,case in sorted(case_inputs.items()):
        value=regenerate(case['tag'],case['language'],case['params'],books)
        if value['ciphertext']!=case['ciphertext']:raise ValueError(f'regenerated input mismatch {identity}')
        result[identity]=route.canonical(x for body in value['plaintext'] for x in body)
    return result

def compare_historical_profile(ours,historical):
    # Manufactured schema is based on the public 525 calibration writer. Each
    # numeric field and complete width vector is compared, not merely a digest.
    if ours['selected_L']!=historical['selected_L'] or ours['hurdle']!=historical['hurdle']:raise ValueError('selection mismatch')
    a={v['L']:v for v in ours['cells']};b={v['L']:v for v in historical['cells']}
    if set(a)!=set(b):raise ValueError('length identity mismatch')
    keys=('characters','accuracy','of','median_catalogue','catalogue_range','strict_misses','tie_misses','truth_top_ties','material_ties','tie_width_range','tie_widths','Q1','Q2')
    for length in sorted(a):
        for key in keys:
            if a[length][key]!=b[length][key]:raise ValueError(f'profile mismatch L={length} field={key}')
    return True

def summarize_length(length,records):
    import statistics
    if not records:raise ValueError('empty length')
    sizes=[v['classes'] for v in records];grades=[v['grade'] for v in records]
    if any(g['empty'] for g in grades):raise ValueError('empty planted fibre')
    n=len(records); widths=[g['width'] for g in grades]
    out={'L':length,'characters':9*length+8,'accuracy':sum(g['correct'] for g in grades),'of':n,
         'median_catalogue':statistics.median(sizes),'catalogue_range':[min(sizes),max(sizes)],
         'strict_misses':sum(g['strict_miss'] for g in grades),'tie_misses':sum(g['tie_miss'] for g in grades),
         'truth_top_ties':sum(g['truth_top_tie'] for g in grades),'material_ties':sum(g['material'] for g in grades),
         'tie_width_range':[min(widths),max(widths)],'tie_widths':widths}
    out['Q1']=n==32 and out['accuracy']<=16 and out['median_catalogue']>=4
    out['Q2']=n==32 and out['material_ties']>=8
    return out

def select_length(cells):
    ordered=sorted(cells,key=lambda x:x['L'])
    for c in ordered:
        if c['Q1']:return {'selected_L':c['L'],'hurdle':'Q1'}
    for c in ordered:
        if c['Q2']:return {'selected_L':c['L'],'hurdle':'Q2'}
    return {'selected_L':None,'hurdle':None}

def forecast(pilot_seconds,remaining_seconds,reserve=1200):
    # First pilot must include every named stage and exactly four cases.
    keys=('enumeration','source_reduction','serialization','parsing','grading','comparison')
    if len(pilot_seconds)!=4 or any(any(k not in r or r[k]<0 for k in keys) for r in pilot_seconds):raise ValueError('incomplete pilot timing')
    average=sum(sum(r[k] for k in keys) for r in pilot_seconds)/4
    predicted=2*160*average+reserve
    return {'average_case_seconds':average,'double_census_and_rebuild_plus_reserve_seconds':predicted,
            'remaining_seconds':remaining_seconds,'decision':'CONTINUE' if predicted<=remaining_seconds else 'TIME_LIMIT'}
