"""Final reproducibility checks on exact W780 paths, no new hypothesis tests."""
from collections import Counter
import json
import os
from pathlib import Path
import subprocess
import time

from model import CELLS,INPUT,OUT,TMP,receipt,save
from generate import label


def read(name):
    return json.loads((OUT/(name+'.json')).read_text())


def verify_decisions():
    # Rebuild rank tables with marginal histograms. Do not use any of
    # the test.py p-value or rejection functions.
    t=read('target')
    controls=read('controls')
    tally=Counter()
    for c in CELLS:
        key=label(c)
        sample=json.loads((TMP/(key+'_ref.json')).read_text())
        own=json.loads((TMP/(key+'_own.json')).read_text())
        stats=[Counter(col) for col in list(zip(*sample))[:7]]
        assert len(sample)==10000 and len(own)==500
        ranks=[]
        for i,col in enumerate(stats):
            vals={}
            for value in set(col)|{t['eye'][i]}:
                counts=[sum(n for x,n in col.items() if x<=value),
                        sum(n for x,n in col.items() if x>=value)]
                if value==t['eye'][i]:
                    assert counts==t['cells'][key]['inclusive'][i]
                vals[value]=min(counts)
            ranks.append((vals,col))
        def lower(i,x):
            vals,hist=ranks[i]
            if x not in vals:
                vals[x]=min(sum(n for z,n in hist.items() if z<=x),
                            sum(n for z,n in hist.items() if z>=x))
            return vals[x]
        for rule,indices in [('seven',range(7)),('six',[0,1,2,3,5,6])]:
            def reject(row):
                return min(lower(i,row[i]) for i in indices)<(7 if rule=='seven' else 8)
            tab=controls['cells'][key][rule]
            assert sum(map(reject,own))==tab['own']
            assert sum(map(reject,controls['G8']['P_'+c[1]]))==tab['G8']
            assert sum(map(reject,controls['G8'][label(c[:2])]))==tab['matched']
            assert 99-sum(map(reject,controls['N3']))==tab['N3_accept']
            good=tab['own']<=10 and tab['G8']>=400
            status=('reject' if reject(t['eye']) else 'survive') if good else 'UNKNOWN'
            assert status==t['cells'][key][rule]['status']
            tally[rule+'_'+status]+=1
    return tally


def check_rebuild():
    # Recompile the final shared helper for all four build modes, then
    # byte-compare fresh deterministic prefixes with archived streams.
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    cwd=Path(__file__).parent
    original=read('precision')['cells']['one_EN_100']
    short=read('reduced')['samples']['P_FI_50']
    moving=read('moving')['samples']['four_five_FI_75']
    conditional=read('conditional')['cells']['free_EN_75']
    variants=[(original,'oneEN','EN',100,22),(short,'short_PFI','FI',50,26),
              (moving,'moving_four_five_FI','FI',75,30),
              (conditional,'moving_three_five_EN','EN',75,32)]
    flags=[]
    path=TMP/'verify-helper'
    prefix=TMP/'verify-prefix'
    for i,(r,inp,lang,a,length) in enumerate(variants):
        subprocess.run(['clang++','-std=c++17','-O3',*flags,cwd/'fast.cpp','-o',path],env=env,check=True)
        args=[path,TMP/inp,TMP/lang,str(r['seed']),str(a),'1000',prefix]
        subprocess.run(args+(['0'] if i==3 else []),stdout=subprocess.DEVNULL,check=True)
        with (TMP/r['file']).open('rb') as f:
            assert f.read(length*1000)==prefix.read_bytes()
        flags.append(['-DRELAX','-DOVERLAP','-DCONDITION',''][i])
    path.unlink()
    prefix.unlink()
    return len(variants)*1000


def bulk():
    data={}
    for r in read('generation')['samples'].values():
        data.update(r['files'])
    for name in ['precision','reduced','moving','conditional']:
        report=read(name)
        for group in ('pilot','pilots','cells' if name in ['conditional','precision'] else 'samples'):
            for r in report.get(group,{}).values():
                data[r['file']]={k:r[k] for k in ('bytes','sha256')}
    for name,x in data.items():
        assert receipt(TMP/name)==x
    # Also hash the small helper inputs used to regenerate the bulk.
    aux=['EN','FI']
    for m in ['P','one','five']:
        for l in ['EN','FI']:
            aux.extend([m+l,'short_'+m+l])
            aux.extend(['moving_'+label([v,m,l]) for v in ['base','three','four']])
    for key in aux:
        data[key]=receipt(TMP/key)
    return data


if __name__=='__main__':
    begin=time.monotonic()
    for name,p in INPUT.items():
        assert read('inputs')['inputs'][str(p.relative_to(OUT.parents[2]))]==receipt(p)
    tally=verify_decisions()
    n=check_rebuild()
    data=bulk()
    out=dict(primary=tally,compiled_records=n,bulk=data,bytes=sum(z['bytes'] for z in data.values()),
             elapsed=round(time.monotonic()-begin,3))
    save('verify',out)
    print(tally,n,len(data),out['bytes'])
