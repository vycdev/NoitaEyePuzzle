"""Compare newly saved fractionation results; never opens ciphertext."""
from collections import Counter,defaultdict
import csv
import hashlib
import json
from pathlib import Path

OUT=Path('results/fractionation_gap_independent_v1')
PHASE=Path('scratch/fractionation_carried_phase_v1')
AXES=Path('scratch/fractionation_cipher_axes_v1')
FILES=[OUT/'result.json',PHASE/'result.json',PHASE/'support_rows.csv',AXES/'actual_worker_result.json']


def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2)
        f.write('\n')


save(OUT/'comparison_STARTED.json',{'source_sha256':hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    'input_paths':[str(p) for p in FILES],
    'criterion':'Exact1360 per-case axes support equality; exact carried-phase histogram equality independently for each direction and finite/long menu; complete unique producer CSV menu; zero survivors.',
    'actual_ciphertext_access':False})
authority={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in FILES}
ind=json.loads(FILES[0].read_text())
phase=json.loads(FILES[1].read_text())
axes=json.loads(FILES[3].read_text())
a={(tuple(c['permutation']),c['reverse'],c['period']):c['support'] for c in ind['cipher_axes']['cases']}
b={(tuple(c['permutation']),c['direction']=='reverse_full_digit_stream',c['period']):c['full_support'] for c in axes['cases']}
if a!=b or len(a)!=1360:raise ValueError('axes per-case disagreement')
if ind['cipher_axes']['histogram']!=axes['full_support_histogram']:raise ValueError('axes histogram')
hist=defaultdict(Counter)
covered={}
long_seen=defaultdict(set)
count=0
with FILES[2].open(newline='') as f:
    for row in csv.DictReader(f):
        direction=row['direction']
        if direction not in ('forward','reverse'):raise ValueError('direction')
        long=row['period']=='>914'
        if long:
            cut=row['phase_or_cut']
            if cut in long_seen[direction]:raise ValueError('duplicate long representative')
            long_seen[direction].add(cut)
        else:
            period=int(row['period']);initial=int(row['phase_or_cut'])
            if not 1<=period<=914 or not 0<=initial<period:raise ValueError('phase range')
            key=direction,period
            prior=covered.get(key,0)
            if prior&(1<<initial):raise ValueError('duplicate finite phase')
            covered[key]=prior|(1<<initial)
        hist[direction,long][int(row['support'])]+=1
        count+=1
for direction in ('forward','reverse'):
    if len(long_seen[direction])!=907:raise ValueError('long count')
    for period in range(1,915):
        if covered.get((direction,period))!=(1<<period)-1:raise ValueError('finite coverage')
for row in ind['carried_phase']:
    direction='reverse' if row['reverse'] else 'forward'
    for long,key in ((False,'finite_histogram'),(True,'long_histogram')):
        if hist[direction,long]!=Counter({int(k):v for k,v in row[key].items()}):raise ValueError('phase histogram mismatch')
total=sum(hist.values(),Counter())
if dict(total)!={int(k):v for k,v in phase['full_support_histogram'].items()} or count!=838124:
    raise ValueError('producer total')
if min(total)!=83 or any(c['compatible_cases'] for c in ind['carried_phase']):raise ValueError('scope summary')
result={'status':'PASS','input_sha256':authority,'axes_per_case_comparisons':1360,
        'carried_phase_rows_independently_enumerated':838124,
        'carried_phase_unique_csv_rows_checked':count,
        'phase_histograms_compared':4,'minimum_support_both_menus':83,
        'limits':'Phase replay compares complete enumeration histograms, not a per-setting support join. The two model variations are separate, not combined. No untouched data or plaintext recovered.'}
save(OUT/'comparison.json',result)
print(json.dumps({k:v for k,v in result.items() if k!='input_sha256'}))
