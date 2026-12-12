"""Cross-check compact receipts and print normalizations for WORK_W499."""
import hashlib
import json
from pathlib import Path
from collections import Counter
import math
import screen as sc

def load(x):
    return json.loads((sc.OUT/(x+'.json')).read_text())

times = Counter()
totals = Counter()
for w in (24,26):
    for bank in ('A','EN','FI'):
        case = f'{w}-{bank}'
        for prefix in ('','confirm-'):
            x = load(prefix+case)
            a = load('audit-'+prefix+case)
            assert x['digest']==a['sha256']
            p = a['pooled']
            assert a['rates']['one_input']==p['both_input']==0
            assert abs(sum(a['rates'][f'repeats_{i}'] for i in range(5))-a['rates']['perfect'])<1e-12
            times[prefix.rstrip('-') or 'screen'] += x['seconds']
            times['audit'] += a['seconds']
            totals[prefix+'draws'] += a['n']
            totals[prefix+'valid'] += p['den']
            totals[prefix+'hits'] += p['perfect']
            totals[prefix+'rich'] += p['rich_match']
            if prefix:
                b = x['bounds']
                s = a['pairs']
                assert len(s)==136 and len(x['histogram'])>0
                assert sum(n for k,h,n in x['histogram'])==65536
                assert max(b['boot_upper'],b['upper'])<.01
                totals['confirm-redraw'] += x['redrawn']
                print('fresh',case,*(round(100*b[k],5) for k in ('mean','boot_upper','upper')),
                      'pair max',max(row[4] for row in s))
            else:
                assert a['n']==x['draws']
                assert p['den']==x['counts']['valid'] and p['perfect']==x['counts']['hits']
                assert x['aliases']==[] and p['rich_match']==x['counts']['rich']
                totals['redraw'] += x['counts'].get('redrawn',0)
                totals['phases'] += x['counts']['phases']
                b = x['primary']
                print(case,*(round(100*b[k],5) for k in ('mean','boot_upper','upper')),
                      'per million',*(round(a['rates'][f'repeats_{j}']*1e6,2) for j in range(5)),
                      'given',round(a['given_first']*100,5),round(a['given_both']*100,5))
    for prefix in ('','confirm-'):
        print('balanced',w,prefix,sum(load(f'audit-{prefix}{w}-{b}')['rates']['perfect'] for b in ('EN','FI'))/2)
print(totals)
for name in ('fixed','census','exception','geometry','controls','direct','sequential'):
    obj = load(name)
    times[name] = obj['seconds']
    for file,pin in obj.get('files',{}).items():
        z = Path('generated/work_W499',file).read_bytes()
        assert len(z)==pin['bytes'] and hashlib.sha256(z).hexdigest()==pin['sha256']
r = load('controls')['atlas']
assert Counter((x['full'],0 if x['full'] else x['w']) for x in r)=={(True,0):18,(False,24):13,(False,26):7}
print(times)
files = [sc.ATLAS,Path('data/derived/messages.json'),Path('data/derived/trigrams.csv'),
         Path('scripts/work/W060/gate.py'),Path('scripts/work/W060/solver.py'),
         *(p.relative_to(Path.cwd()) for p in sc.gate.EDITIONS.values())]
pins = {str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
(sc.OUT/'summary.json').write_text(json.dumps(dict(totals=totals,seconds=times,inputs=pins),indent=2)+'\n')

# Reconstruct the fresh moments from integer histograms using direct sums.
for width in (24,26):
    for bank in ('A','EN','FI'):
        case = f'{width}-{bank}'
        fresh = load('confirm-'+case)
        b = fresh['bounds']
        n = b['n']
        hist = fresh['histogram']
        mean = math.fsum(count*h/math.comb(k,2) for k,h,count in hist)/n
        var = (math.fsum(count*(h/math.comb(k,2))**2 for k,h,count in hist)-n*mean**2)/(n-1)
        upper = mean+math.sqrt(2*var*math.log(240)/n)+7*math.log(240)/(3*(n-1))
        assert abs(b['upper']-upper)<1e-14
        if bank!='A':
            assert abs(load('direct')[bank][str(width)]['mean']-
                       load('census')[bank][str(width)]['slopes'][0])<1e-14

remaining = {f'{bank}-{p}-{q}' for bank in ('A','EN','FI')
             for p,q,_,_,_,lo,hi in load('fixed')[bank]['pairs'] if lo<=.01<=hi}
precision = load('sequential')
assert remaining==set(precision)-{'toy','seconds'} and len(remaining)==8
for pair in sorted(remaining):
    row = precision[pair]
    assert (row['ratio']>.01)==(row['contrast']>0)
    print(pair,round(row['ratio']*100,6),round(row['lower']*1e6,2),round(row['upper']*1e6,2))
sizes = [p.stat().st_size for p in sc.OUT.glob('*.json')]
assert sum(sizes)<5*2**20 and max(sizes)<2**20
print(len(sizes), sum(sizes), max(sizes))
