"""Supplementary deterministic checks; no new plants or scientific parameter choices."""
import sys
sys.dont_write_bytecode=True
import collections
import hashlib
import itertools
import json
from pathlib import Path
import subprocess
import study as S

def main():
    S.clock('stage2_supplement_before')
    # A no-double clock bank is a stronger failure fixture than the initial
    # unrestricted three-phase fixture. A=1 is sufficient to refute a universal
    # copied-word guarantee; it is not a candidate encoder.
    phase=(0,1,0,2)
    x=[phase[t%4]for t in range(40)];y=[phase[(t+1)%4]for t in range(40)]
    assert all(a!=b for z in (x,y)for a,b in zip(z,z[1:]))
    assert S.predicted_survival(x,y)==S.measured_survival(x,y)==2
    # Enumerate no-double two-chain samples exactly, independently of the
    # k-state transition recurrence used in the analytic length calculation.
    recurrence_checks=0
    for n in (2,3,4):
        ss=S.iid_survival(n,5)
        for length in range(1,6):
            words=[w for w in itertools.product(range(n),repeat=length)if all(a!=b for a,b in zip(w,w[1:]))]
            live=sum(S.measured_survival(a,b)==length for a in words for b in words)
            assert abs(live/len(words)**2-ss[length])<1e-12
            recurrence_checks+=1
    # Verify every saved canonical detector hit list with step172's independently
    # written detector, in a single serial Node process. No historical producer.
    src=S.OUT/'generated/detector_input.jsonl'
    with src.open('w')as f:
        for spec,q in S.selected_packets():f.write(json.dumps(dict(mechanism=spec['mechanism'],trial=q['trial'],S=q['S'],H=q['H']))+'\n')
    js="""const fs=require('fs');const D=require(process.argv[1]);let n=0,hits=0;
const norm=H=>H.map(h=>JSON.stringify([h.i,h.j,h.start,h.end,h.other_start,h.other_end,h.offset,h.length,h.strength,h.distinct,h.literal_equalities,h.arrows.slice().sort((a,b)=>a[0]-b[0])])).sort();
for(const line of fs.readFileSync(process.argv[2],'utf8').trim().split('\\n')){const q=JSON.parse(line),got=D.detect(q.S).H;if(JSON.stringify(norm(got))!==JSON.stringify(norm(q.H)))throw Error(q.mechanism+':'+q.trial);n++;hits+=got.length;}console.log(JSON.stringify({packets:n,hits}));"""
    run=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js,str(S.ROOT/'results/canonical_saved_card_census_20261029/detector.cjs'),str(src)],text=True,capture_output=True,check=True)
    detector=json.loads(run.stdout)
    # Authenticate consumed original files against the original producer manifest,
    # not merely against our own hashes, then check our initial pins again.
    manifests=[]
    for p in json.loads((S.OUT/'INPUTS.json').read_text()):
        file=Path(p['path']);assert S.pin(file)==p
        mf=file.parent.parent/'GENERATED_MANIFEST.json';d=json.loads(mf.read_text())
        entries=d.get('files',d.get('generated',[]))if isinstance(d,dict)else d
        if isinstance(entries,dict):entries=list(entries.values())
        matches=[e for e in entries if isinstance(e,dict)and e.get('sha256')==p['sha256']and e.get('bytes',e.get('size'))==p['bytes']]
        assert matches,('original manifest match',str(file),str(mf))
        manifests.append(S.pin(mf))
    # A concrete no-double source with identical alternating bodies under a
    # static substitution has arbitrarily long true copies, but zero canonical
    # hits (prefix/literal filters) and thus zero noncommuting arrows. This is
    # not a claim about accidental maps of every other substitution/source.
    js2="const D=require(process.argv[1]);const a=Array.from({length:40},(_,i)=>i%2);const H=D.detect(Array.from({length:9},()=>a.slice())).H;if(H.length)throw Error('substitution source counterexample');console.log(H.length);"
    sub=subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e',js2,str(S.ROOT/'results/canonical_saved_card_census_20261029/detector.cjs')],text=True,capture_output=True,check=True)
    assert sub.stdout.strip()=='0'
    S.dump('SUPPLEMENT.json',dict(status='PASS',no_double_failing_fixture=dict(predicted=2,measured=2,symbols=3),iid_recurrence_exhaustive_checks=recurrence_checks,detector=detector,original_manifest_matches=len(manifests),manifest_pins=manifests,definition_code_pins=[S.pin(S.ROOT/'results/canonical_saved_card_census_20261029'/f)for f in ('counters.py','detector.cjs')],static_substitution_counterexample=dict(source='Nine identical alternating two-letter bodies of length40',copies='Arbitrarily extendible under static injective substitution',no_doubles=True,canonical_hits=0,noncommuting=0,conclusion='Preservation alone cannot imply the six floors for every source.'),priority_limitation='nice -n10 was attempted; sandbox reported setpriority Operation not permitted. No setting change was made. Pure stdlib processing is serial; numerical and Node pools limited to one.'))
    S.dump('GENERATED_MANIFEST.json',dict(files=[S.pin(p)for p in sorted((S.OUT/'generated').iterdir())if p.is_file()]))
    S.clock('stage2_supplement_after')

if __name__=='__main__':main()
