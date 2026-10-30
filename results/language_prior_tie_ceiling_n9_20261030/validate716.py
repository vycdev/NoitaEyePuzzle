from common import *
import sys,subprocess,collections
sys.set_int_max_str_digits(0)
from fractions import Fraction as F
from census716 import cached
from ideal716 import split,key_coefficient
from independent716 import Independent,key_mass as independently_weighted

def validate_scorers():
    clock('stage2_before_independent_scorers');protocol=read('PROTOCOL.json');records={r['stem']:r for r in read('AUTHENTICATION.json')['records']};rows=[]
    for stem in protocol['validation_ids']:
        record=records[stem];result=cached(record);root=REPO/record['root'];out=json.loads((root/f'generated/solver/{stem}.output.json').read_text());p=json.loads((root/f'generated/solver/{stem}.input.json').read_text())['params'];model=json.loads((root/'generated/language_model.json').read_text());scorer=Independent(model);exact=read(f'generated/exact/{stem}.json');before=time.monotonic();checks=0
        for i,s in exact['source_likelihoods'].items():
            row=out['rows'][int(i)];v=scorer.likelihood(p,split(row['plaintext'],p['lengths']));assert v==F(s),(stem,i,'source')
            w=independently_weighted(p,row);assert w*v==F(exact['weights'][i]),(stem,i,'key')
            checks+=1
        rows.append(dict(stem=stem,n=record['n'],classes=checks,exact_rational_equal=True,seconds=time.monotonic()-before));save('INDEPENDENT_SCORERS_PROGRESS.json',dict(rows=rows));print('independent',stem,checks,rows[-1]['seconds'],flush=True)
    assert len(rows)==16 and sum(r['n']==9 for r in rows)==8 and sum(r['n']==7 for r in rows)==8
    save('INDEPENDENT_SCORERS.json',dict(status='PASS',rows=rows,primary='Forwardinteger DP with early BE mixtures; exact execution-law source/TC prior.',second='Backwardinteger DP with explicit six early BE recipes; independent source emission, geometry, names and key coefficient.',checkpoint=clock('independent_scorers_checkpoint')))

def canonical_catalogue(rows,n):
    result={}
    for text,coeffs in rows.items():
        mass=sum((int(v)*key_coefficient(n,int(s),F(7836693,500000000)) for s,v in coeffs.items()),F(0))
        result[text]=dict(coefficients={str(k):int(v) for k,v in coeffs.items()},class_mass=str(mass))
    return canonical(result)

def rebuild_catalogues():
    clock('validation_before_catalogue_rebuild');binary=ROOT/'generated/enumerate_fast613';proc=subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'enumerate_fast613.cpp'),'-o',str(binary)],capture_output=True,text=True,check=True)
    assert not proc.stderr or 'error:' not in proc.stderr
    records={r['stem']:r for r in read('AUTHENTICATION.json')['records']};rows=[]
    for stem in read('PROTOCOL.json')['catalogue_rebuild_ids']:
        rec=records[stem];root=REPO/rec['root'];native=root/f'generated/solver/{stem}.native';target=ROOT/f'generated/rebuild/{stem}.tsv';target.parent.mkdir(exist_ok=True)
        before=time.monotonic();p=subprocess.run([str(binary),str(native),str(target)],capture_output=True,text=True,check=True,timeout=240);stats=json.loads(p.stderr);assert not stats['capped']
        got=collections.defaultdict(collections.Counter)
        for line in target.read_text().splitlines():
            state,text,count,*_=line.split('\t');got[text][state]+=int(count)
        cat=json.loads((root/f'generated/solver/{stem}.catalogue.json').read_text());want={''.join(map(str,c['plaintext'])):c['coefficients'] for c in cat['classes']}
        actual=canonical_catalogue(got,rec['n']);expected=canonical_catalogue(want,rec['n']);assert actual==expected
        for c in cat['classes']:
            key=''.join(map(str,c['plaintext']));assert json.loads(actual)[key]['class_mass']==c['class_mass']
        rows.append(dict(stem=stem,n=rec['n'],classes=len(want),canonical_sha256=hashlib.sha256(actual.encode()).hexdigest(),equal=True,seconds=time.monotonic()-before,stats=stats));print('catalogue',stem,rows[-1]['seconds'],flush=True)
        save('CATALOGUE_REBUILD_PROGRESS.json',dict(rows=rows))
    save('CATALOGUE_REBUILD.json',dict(status='PASS',rows=rows,comparison='Canonical complete plaintext classes, integer coefficient counts and exact nominal class_mass; witness identity/traversal timings are not catalogue invariants.',checkpoint=clock('catalogue_rebuild_checkpoint')))
if __name__=='__main__':{'scorers':validate_scorers,'catalogues':rebuild_catalogues}[sys.argv[1]]()
