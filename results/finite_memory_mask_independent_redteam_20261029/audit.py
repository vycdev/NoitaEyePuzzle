"""Independent certificate/bundle checker. Does not call either counter."""
import csv
import hashlib
import io
import json
from pathlib import Path
import struct
from registers import check_witness

FILES = ['CELLS.json', 'CERTIFICATES.json', 'WITNESSES.json', 'TABLE.csv', 'REPORT.md']

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def manifest(directory):
    d = Path(directory)
    return {f:{'sha256':digest(d/f), 'bytes':(d/f).stat().st_size} for f in FILES}

def check_certificate(spec, cert):
    n,p,k,tm,targ = (spec[x] for x in ('n','prefix','k','timing','target'))
    m = n-p
    # Membership is derived per input and emitted position, independently of
    # the counter's lower/upper-window construction.
    raw = [[j for j in range(m) if p+j+int(tm=='OLD') <= t < p+j+int(tm=='OLD')+k]
           for t in range(n)]
    forbidden = {}
    for t,w in enumerate(raw):
        if not (targ >> t) & 1:
            for j in w:
                forbidden.setdefault(j,t)
    clauses = [{'output':t,'variables':[j for j in raw[t] if j not in forbidden]}
               for t in range(n) if (targ >> t) & 1]
    assert cert['windows'] == raw
    assert cert['forbidden_reasons'] == {str(j):v for j,v in sorted(forbidden.items())}
    assert cert['clauses'] == clauses
    if cert['kind'] == 'empty_clause':
        assert any(c['output']==cert['output'] and c['variables']==[] for c in clauses)
        return [0]*(m+1), [0]*m, [[0]*(m+1) for _ in range(m)]
    assert cert['kind'] == 'deadline_dp' and all(c['variables'] for c in clauses)
    assert len(cert['levels']) == m+1 and len(cert['edges']) == m
    # Independently replay a fully specified proof graph. No edge may be omitted
    # and no extra state or polynomial coefficient is accepted.
    polyfront = {0:[1]+[0]*m}
    incfront = {0:[[0]*(m+1) for _ in range(m)]}
    assert cert['levels'][0] == {'0':polyfront[0]}
    for j in range(m):
        out = {}; outinc = {}; expected = []
        for state,pol in sorted(polyfront.items()):
            for b in [0,1]:
                if b and j in forbidden:
                    continue
                bits = state
                for c,cl in enumerate(clauses):
                    if b and j in cl['variables']:
                        bits |= 1 << c
                valid = True
                for c,cl in enumerate(clauses):
                    if max(cl['variables']) == j:
                        if not (bits >> c) & 1:
                            valid = False; break
                        bits &= ~(1 << c)
                if not valid:
                    continue
                expected.append([state,b,bits])
                v = out.setdefault(bits,[0]*(m+1))
                iv = outinc.setdefault(bits,[[0]*(m+1) for _ in range(m)])
                for e,num in enumerate(pol):
                    if e+b <= m:
                        v[e+b] += num
                        if b:
                            iv[j][e+b] += num
                for q in range(j):
                    for e,num in enumerate(incfront[state][q]):
                        if e+b <= m:
                            iv[q][e+b] += num
        assert cert['edges'][j] == expected
        assert cert['levels'][j+1] == {str(s):v for s,v in sorted(out.items())}
        polyfront,incfront = out,outinc
    assert set(polyfront) == {0}
    return polyfront[0], list(map(sum,incfront[0])), incfront[0]

def canonical_table(cells):
    f = io.StringIO(newline=''); w = csv.writer(f,lineterminator='\n')
    w.writerow(['id','k','timing','status','masks','min','max','polynomial_coefficients','forced','optional','A2','A3','A4'])
    for c in cells:
        w.writerow([c['id'],c['k'],c['timing'],c['status'],c['count'],c['min_edits'],c['max_edits'],
                    json.dumps(c['poly'],separators=(',',':')),json.dumps(c['forced_edits']),json.dumps(c['optional_edits']),
                    *[c['right_strings'][str(A)] for A in (2,3,4)]])
    return f.getvalue()

def canonical_report(cells):
    yes = sum(c['status']=='FEASIBLE' for c in cells)
    return ('# Step292 finite-register exact audit\n\n'
            f'{len(cells)} cells: {yes} feasible, {len(cells)-yes} impossible, 0 UNKNOWN.\n\n'
            'Counts refer to binary input edit masks after the fixed copied input prefix.\n'
            'Tuple labels are injective; OLD decoding requires a final tuple or flush.\n'
            'Right-string counts are conditional on any fixed left string.\n'
            'No readable text was sought or found; no Eye inference or gate credit.\n')

def validate(directory, expected_specs, raw_paths=None):
    d = Path(directory)
    expected_specs = list(expected_specs)
    assert manifest(d) == json.loads((d/'MANIFEST.json').read_text())
    cells = json.loads((d/'CELLS.json').read_text())
    certs = json.loads((d/'CERTIFICATES.json').read_text())
    witnesses = json.loads((d/'WITNESSES.json').read_text())
    assert len(cells) == len(expected_specs)
    assert [c['id'] for c in cells] == [s['id'] for s in expected_specs]
    assert len({c['id'] for c in cells}) == len(cells)
    assert set(certs) == set(witnesses) == {c['id'] for c in cells}
    totalw = 0
    for c,s in zip(cells,expected_specs):
        assert all(c[x] == s[x] for x in s)
        poly,inc,di = check_certificate(s,certs[c['id']])
        assert c['poly'] == poly and c['incidence'] == inc and c['degree_incidence'] == di
        count = sum(poly); m = c['n']-c['prefix']
        assert c['count'] == count
        assert c['status'] == ('FEASIBLE' if count else 'IMPOSSIBLE')
        nonzero = [e for e,v in enumerate(poly) if v]
        assert c['min_edits'] == (min(nonzero) if nonzero else None)
        assert c['max_edits'] == (max(nonzero) if nonzero else None)
        if count:
            assert c['forced_edits'] == [c['prefix']+j+1 for j,v in enumerate(inc) if v==count]
            assert c['optional_edits'] == [c['prefix']+j+1 for j,v in enumerate(inc) if 0<v<count]
            assert c['forced_agreements'] == list(range(1,c['prefix']+1))+[c['prefix']+j+1 for j,v in enumerate(inc) if v==0]
        else:
            assert c['forced_edits'] is c['optional_edits'] is c['forced_agreements'] is None
        for A in (2,3,4):
            weight = sum(v*(A-1)**e for e,v in enumerate(poly))
            assert c['right_strings'][str(A)] == weight
            assert c['uniform_right'][str(A)] == {'numerator':weight,'denominator':A**m}
        assert c['uniform_masks'] == {'numerator':count,'denominator':2**m}
        assert c['accounting']['candidates'] == 2**m
        assert c['accounting']['tested']+c['accounting']['analytic_rejected'] == 2**m
        assert c['accounting']['accepted'] == count
        if c['accounting']['analytic_rejected']:
            assert not count and certs[c['id']]['kind'] == 'empty_clause'
        ws = witnesses[c['id']]
        assert len(ws) == (3*len({c['min_edits'],c['max_edits']}) if count else 0)
        for A in (2,3,4):
            aw = [w for w in ws if w['A']==A]
            assert {w['mask'].bit_count() for w in aw} == ({min(nonzero),max(nonzero)} if count else set())
            for w in aw:
                check_witness(w,c['n'],c['prefix'],c['k'],c['timing'],c['target']); totalw += 1
        if raw_paths is not None:
            blob = Path(raw_paths[c['id']]).read_bytes()
            assert len(blob) == count*4
            masks = [v[0] for v in struct.iter_unpack('<I',blob)]
            assert masks == sorted(set(masks))
            p2 = [0]*(m+1); i2 = [[0]*(m+1) for _ in range(m)]
            for mask in masks:
                assert 0<=mask<2**m
                for t in range(c['n']):
                    hit = any((mask>>j)&1 for j in certs[c['id']]['windows'][t])
                    assert hit == bool((c['target']>>t)&1)
                e = mask.bit_count(); p2[e]+=1
                for j in range(m):
                    if (mask>>j)&1:i2[j][e]+=1
            assert p2==poly and i2==di
            assert digest(raw_paths[c['id']]) == c['accepted_mask_sha256']
    assert (d/'TABLE.csv').read_text() == canonical_table(cells)
    assert (d/'REPORT.md').read_text() == canonical_report(cells)
    return {'status':'PASS','cells':len(cells),'feasible':sum(c['count']>0 for c in cells),'witnesses':totalw}

def compare(left, right):
    a = json.loads((Path(left)/'CELLS.json').read_text())
    b = json.loads((Path(right)/'CELLS.json').read_text())
    assert a == b
    for f in FILES:
        assert (Path(left)/f).read_bytes() == (Path(right)/f).read_bytes()
    return {'status':'MATCH','cells':len(a),'fields':'all scientific fields and artifact bytes'}

def finalize(directory, expected_specs, raw_paths=None):
    """Delivery gate used unchanged by rehearsal, main, and clean regeneration."""
    receipt = validate(directory, expected_specs, raw_paths)
    assert receipt['cells'] == len(expected_specs)
    assert receipt['status'] == 'PASS'
    return dict(receipt, finalizer='PASS', scientific_manifest_sha256=digest(Path(directory)/'MANIFEST.json'))
