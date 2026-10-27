"""Retrospective S1 explanation: retain the already published E4/E5 packet."""
import importlib.util, itertools, json, random, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location('m3',ROOT/'scripts/rapid_fire_marathon_3_20261027.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def main():
    before=m.clock('Before retrospective S1 conditioning diagnostic')
    m.write('S1_CONDITIONAL_PROTOCOL.json',dict(clock=before,posthoc=True,
        motivation='S1 winner is E4/E5, BOTH reversed. Its original c57..87/c58..88 span overlaps the already published E4[68:98]/E5[69:99] packet, not an east/west reversal.',
        retained_blocks='Canonical c68..97 inclusive in E4 and c69..98 inclusive in E5; these are zero-based half-open slices of the canonical c0-inclusive arrays in CLASS_XGAK_EVALUATION_20261023.md.',
        null='511 fresh draws. Preserve each stated block exactly. Independently Euler-randomize the left and right intervals including fixed block endpoints, retaining each segment bigram multiset and all original opening prefixes. Other messages use original Euler law. Seed original+10000. This is a retrospective stronger-conditioning sensitivity, not a replacement significance test or independent confirmation.',
        score='Original248-feature max z with unchanged original128 reference scales and east-only reversal. Inclusive upper tail; factor20 reported only for comparison. No score tuning.',source_pin=m.pin(Path(__file__))))
    S=m.read('generated/PACKETS.json')['S'];r=random.Random(m.SEED+10000);blocks={6:(67,97),8:(68,98)};packets=[]
    same=[]
    for (a,b),(c,d) in itertools.combinations(zip(range(57,88),range(58,89)),2):
        if S[6][a-1]==S[6][c-1] and S[8][b-1]==S[8][d-1]:same.append(dict(E4=[a,c],E5=[b,d],inside_old_packet=68<=a<=c<98 and 69<=b<=d<99))
    for _ in range(511):
        out=[]
        for i,s in enumerate(S):
            k=m.CUT[i]-1
            if i in blocks:
                a,b=blocks[i];left=m.Euler(s[k:a+1]).draw(r);right=m.Euler(s[b-1:]).draw(r)
                v=s[:k]+left+s[a+1:b-1]+right
                assert v[a:b]==s[a:b]
            else:v=s[:k]+m.Euler(s[k:]).draw(r)
            assert len(v)==len(s)
            assert m.collections.Counter(zip(v,v[1:]))==m.collections.Counter(zip(s,s[1:]))
            out.append(v)
        packets.append(out)
    m.write('generated/S1_CONDITIONAL_PACKETS.json',dict(nulls=packets))
    code="""
const fs=require('fs'),old=require('./scripts/anomaly_scan_20261025.cjs');
const root='results/rapid_fire_marathon_3_20261027/',read=p=>JSON.parse(fs.readFileSync(root+p,'utf8'));
const orig=read('S1_RESULT.json').statistic,pack=read('generated/S1_CONDITIONAL_PACKETS.json').nulls;
function score(v){return Math.max(...v.map((x,j)=>orig.reference_sd[j]>1e-12?Math.abs((x-orig.reference_mean[j])/orig.reference_sd[j]):Math.abs(x-orig.reference_mean[j])<1e-12?0:1e12));}
let ge=0;for(let S of pack){let z=score(old.features(S.map((s,i)=>i%2===0?s.slice().reverse():s)).values);ge+=z>=orig.score-1e-10;}
fs.writeFileSync(root+'generated/S1_CONDITIONAL_RESULT.json',JSON.stringify({draws:pack.length,tail_ge:ge,p:(ge+1)/(pack.length+1)})+'\\n',{flag:'wx'});
"""
    v=subprocess.run(['node','-e',code],cwd=ROOT,capture_output=True,text=True,timeout=120);assert v.returncode==0,v.stderr
    result=m.read('generated/S1_CONDITIONAL_RESULT.json');now=m.clock('S1 conditioned diagnostic checkpoint');elapsed=now['awake']-m.read('S1_START.json')['clock']['awake'];assert elapsed<600
    m.write('S1_CONDITIONAL_DIAGNOSTIC.json',dict(**result,repeated_pairs=same,old_pair_overlap=sum(x['inside_old_packet'] for x in same),posthoc=True,inclusive_idea_awake_seconds=elapsed,clock=now))
    print(json.dumps(result))
if __name__=='__main__':main()
