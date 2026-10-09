"""Summarize the predeclared randomization counts; no new search."""
import hashlib
import json
import math
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/selection_phase_v1'


def wilson(h,n):
    z=1.959963984540054; q=h/n; den=1+z*z/n
    mid=(q+z*z/(2*n))/den
    half=z*math.sqrt(q*(1-q)/n+z*z/(4*n*n))/den
    return [max(0,mid-half),min(1,mid+half)]


def main():
    run=json.loads((OUT/'RUN.json').read_text())
    rows=[]
    for family,name in enumerate(['SMALL','MEDIUM','LARGE']):
        for modulus,policy in enumerate(['all_2_to_257','primes_2_to_257','fixed_101']):
            cells=[]
            for label in range(2):
                n=run['completed'][label]; h=run['hits'][label][3*family+modulus]
                cells.append({'label_policy':['unrestricted','markers_fixed'][label],
                              'exceedances':h,'trials':n,'p_add_one':(h+1)/(n+1),
                              'wilson_95':wilson(h,n) if n else None,
                              'observed_max_score':run['observed_maxima'][label][3*family+modulus]})
            verdict='UNDETERMINED'
            if run['complete']:
                if all(x['wilson_95'][1]<0.05 for x in cells): verdict='SURVIVES'
                elif all(x['wilson_95'][0]>0.05 for x in cells): verdict='DOES NOT SURVIVE'
            rows.append({'family':name,'modulus_policy':policy,'results':cells,'verdict':verdict})
    overall='UNDETERMINED'
    if rows[6]['verdict']=='SURVIVES': overall='SURVIVES'
    elif rows[8]['verdict']=='DOES NOT SURVIVE': overall='DOES NOT SURVIVE'
    for label in range(2):
        for mod in range(3):
            assert all(run['hits'][label][i*3+mod]<=run['hits'][label][(i+1)*3+mod] for i in range(2))
        for f in range(3):
            assert run['hits'][label][f*3]>=run['hits'][label][f*3+1]>=run['hits'][label][f*3+2]
    paths=['scripts/selection_phase.py','scripts/selection_phase.cpp','scripts/selection_phase_report.py',
           'notes/SELECTION_PHASE.md','results/selection_phase_v1/FROZEN.json',
           'results/selection_phase_v1/CONTROLS.json','results/selection_phase_v1/PACKET.json',
           'results/selection_phase_v1/RUN.json','results/selection_phase_v1/generated/packet.txt',
           'results/selection_phase_v1/generated/selection_phase.exe']
    manifest=[]
    for name in paths:
        p=ROOT/name
        manifest.append({'path':name,'size':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
    result={'overall_verdict':overall,'complete':run['complete'],'target_score':run['target_score'],
            'comparisons':rows,'manifest':manifest,
            'limits':'Conditional numerical-label randomization and explicit selection families. '
                     'The ranking score is not an independence-based p-value. Fixed101 is a favorable '
                     'prior sensitivity, not proof of author intent. Historical choices outside these '
                     'families and choice of the orthodox alphabet are not corrected.',
            'reproduction':['powershell -File scripts/reproduce_selection_phase.ps1',
              'The wrapper copies only the allowlisted frozen sources/input into a new retained replay directory.',
              'Its exact underlying commands are:',
              'python scripts/selection_phase.py freeze',
              'clang++ -O3 -std=c++17 scripts/selection_phase.cpp -o results/selection_phase_v1/generated/selection_phase.exe',
              'python scripts/selection_phase.py controls',
              'python scripts/selection_phase.py prepare',
              'Run generated/selection_phase.exe generated/packet.txt run and capture stdout to RUN.json.',
              'python scripts/selection_phase_report.py'],
            'dependencies':'Python >=3.10 standard library; C++17 standard library; no new packages.'}
    with (OUT/'RESULT.json').open('x',encoding='utf-8',newline='\n') as f:
        json.dump(result,f,indent=2); f.write('\n')
    print(json.dumps({'verdict':overall,'comparisons':rows},indent=2))


if __name__=='__main__': main()
