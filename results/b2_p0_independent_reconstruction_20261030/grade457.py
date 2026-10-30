"""Independent replay, input pin checks and uncertified accuracy diagnostics."""
import hashlib,itertools,json,math,time,os
from pathlib import Path
from replay457 import replay,book,DESIGN
from pipeline457 import sha
p=Path(os.environ.get('STEP457_STORAGE',Path(__file__).resolve().parent/'generated'))
e=json.loads((p/'export.json').read_text()); scores=json.loads((p/'scores.json').read_text());seal=json.loads((p/'scores.seal.json').read_text())
assert sha(scores)==seal['sha256'] and scores['input_sha256']==sha(e)
d=json.loads(DESIGN.read_text()); books={r['book']:book(r) for r in d['books']}

def canonical(seq):
    labels={};return [labels.setdefault(x,len(labels)) for x in seq]
def align(cand,truth):
    if cand is None:return None
    return max(sum(a==perm[b] for a,b in zip(truth,cand)) for perm in itertools.permutations(range(3)))/len(truth)
results=[]
for c,s in zip(e['cases'],scores['cases']):
    saved=c['packet']; tag=saved['tag']; assert tag==s['tag']
    packet,text=replay(tag,saved['params'],d,books)
    serialized=(json.dumps(packet,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
    assert packet==saved
    base='language_prior_rung_c_n9_20261030' if tag<448000000 else 'language_prior_rung_c_v2_n9_20261030'
    manifest=json.loads((Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results')/base/'GENERATED_MANIFEST.json').read_text())
    entry=next(x for x in manifest['files'] if x['path']==f'generated/solver/packet{tag}.input.json')
    h=hashlib.sha256(serialized).hexdigest();assert h==entry['sha256']
    truth=canonical([x for body in text for x in body]);posterior=s['posterior']; tr=next((r for r in posterior['rows'] if r['candidate']==truth),None)
    if tr:
        from fractions import Fraction
        pa=Fraction(tr['A']) if tr['A'] is not None else 0;pb=tr['B'] or 0
        gain=math.log2(pb/float(pa)) if pa and pb else None
    else:gain=None
    r={'tag':tag,'replay_sha256':h,'truth_present':bool(tr),'A_rank':tr['A_rank'] if tr else None,'B2_rank':tr['B_rank'] if tr else None,'gain':gain,
       'A_alignment':align(posterior['A_selection'],truth),'B2_alignment':align(posterior['B_selection'],truth),
       'independent_98_percent_certification':'NOT AVAILABLE: selected legal-key witness and residual equivalence not independently verified'}
    results.append(r)
finite=[r['gain'] for r in results if r['gain'] is not None]
summary={'cases':results,'finite_mean':sum(finite)/len(finite) if finite else None,'ten_case_mean':sum(finite)/10 if len(finite)==10 else None,
         'positive_count':sum(x>0 for x in finite),'fresh_finite_mean':sum(r['gain'] for r in results if r['tag']>=448000000 and r['gain'] is not None)/sum(r['tag']>=448000000 and r['gain'] is not None for r in results),
         'decision':'P0 FAIL: absent truth makes ten-case gain undefined', 'success_flags':'uncertified; shared producer metadata only'}
(p/'replay_grade.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n');(p/'replay_grade.seal.json').write_text(json.dumps({'sha256':sha(summary)},indent=2)+'\n');print(json.dumps(summary,indent=2))
