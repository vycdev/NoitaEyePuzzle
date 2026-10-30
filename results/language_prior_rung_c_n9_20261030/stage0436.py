"""Step436 stage0: frozen-kernel pins, build, book split and historical replay."""
import json, math, os, subprocess, sys, time
from pathlib import Path
from common import ROOT,REPO,save,clock,digest,history
from language436 import MAP,normalize,train,log2_prob

def main():
    before=time.monotonic();clock('stage0_before')
    pins=json.loads((REPO/'results/idea_marathon_5_20261028/PROTOCOL.json').read_text())['source']['books']
    p=history().parameters(9,4)
    save('SOURCE_DESIGN.json',dict(mapping=MAP,books=pins,packet_parameters=p,
        split='Each normalized book: first60% training;60-75% heldout validation;80-100% plants. No cross-book or split-crossing windows. Gap75-80% unused.',
        source='Same v4 construction, but common background, motif and BE token streams are contiguous mapped book windows from the plant partition. Forks remain uniformly distinct;12% substitutions remain unchanged. Each packet uses one book, uniform among9. No plaintext source window selection by solver score.',
        LM='Orders1-5, add1/2 smoothing, pooled nine-book training. Choose minimum heldout BPC (ties lower order), measured on contiguous52-symbol body0 windows, reset context each window.',
        v4_comparison='Exact v4 marginal for body0 is uniform iid3: background columns independent uniform, forks/BE only replace by independent uniform tokens; body0 has no repeated motif. This is a marginal heldout language gain, not a full-packet likelihood comparison.',
        equalities='Use own349 opening tree, no402 fallback. Only pairwise equality positions t<LCP are cribs; exact fork inequalities remain ArmA source constraints.',
        checkpoint=clock('source_design_before_training')))
    sources=[];training=[];validation=[]
    for row in pins:
        path=REPO/row['path'];assert path.exists(),str(path)
        assert digest(path)==row['sha256'],str(path)
        x=normalize(path.read_bytes());n=len(x);train_end=int(.6*n);valid_end=int(.75*n);plant_start=int(.8*n)
        training.append(x[:train_end]);validation.append(x[train_end:valid_end])
        save(f'generated/evaluator/book{row["book"]}.json',dict(book=row['book'],tokens=x[plant_start:].tolist(),normalized_start=plant_start))
        sources.append(dict(book=row['book'],raw_sha256=digest(path),normalized_symbols=n,training=[0,train_end],heldout=[train_end,valid_end],plants=[plant_start,n]))
    model=train(training);save('generated/language_model.json',model)
    length=p['lengths'][0];bodies=[seq[i:i+length] for seq in validation for i in range(0,len(seq)-length+1,length)]
    L=sum(map(len,bodies));scores=[-log2_prob(model,bodies,n)/L for n in range(1,6)];best=min(range(1,6),key=lambda n:(scores[n-1],n))
    save('LM_ENTROPY.json',dict(orders={str(n):scores[n-1] for n in range(1,6)},best_order=best,best_bits_per_character=scores[best-1],
        v4_bits_per_character=math.log2(3),gain_bits_per_character=math.log2(3)-scores[best-1],precheck='PASS' if math.log2(3)-scores[best-1]>=.1 else 'NO_PRIOR_GAIN',
        heldout_symbols=L,heldout_windows=len(bodies),window_length=length,source_splits=sources,model_sha256=digest(ROOT/'generated/language_model.json'),checkpoint=clock('language_training_checkpoint')))
    assert all(len(ch)<=p['a'] for _,_,ch in p['forks'])
    save('FRAMING.json',dict(status='PASS',alphabet=p['a'],max_fork_arity=max(len(ch) for _,_,ch in p['forks']),forks=p['forks'],lengths=p['lengths'],total=sum(p['lengths']),prefix=p['prefix']))
    cmd=['clang++','-std=c++17','-O3',str(ROOT/'search349.cpp'),'-o',str(ROOT/'generated/search349')]
    built=subprocess.run(cmd,capture_output=True,text=True);assert built.returncode==0,built.stderr
    save('BUILD.json',dict(command=cmd,source_sha256=digest(ROOT/'search349.cpp'),binary_sha256=digest(ROOT/'generated/search349'),stderr=built.stderr))
    packet=json.loads((ROOT/'generated/solver/historical_packet349200000.input.json').read_text())
    expected=json.loads((ROOT/'generated/solver/historical_dev349200000.output.json').read_text())
    ipins=json.loads((REPO/'results/ciphertext_only_n9_v4_20261030/DEVELOPMENT_INPUT_SEAL.json').read_text())['files']
    opins=json.loads((REPO/'results/ciphertext_only_n9_v4_20261030/DEVELOPMENT_OUTPUT_SEAL.json').read_text())['files']
    assert digest(ROOT/'generated/solver/historical_packet349200000.input.json')==ipins['generated/solver/packet349200000.input.json']
    assert digest(ROOT/'generated/solver/historical_dev349200000.output.json')==opins['generated/solver/dev349200000.output.json']
    from solver349 import solve
    solve(packet,'historical_replay436',60,436000001)
    got=json.loads((ROOT/'generated/solver/historical_replay436.output.json').read_text())
    assert got['selected_text']==expected['selected_text'],'historical class replay mismatch'
    save('PRECHECK.json',dict(status='PASS',v4_freeze_pins='V4_PINS.json',historical_packet=349200000,selected_class_match=True,
        replay_seeds=len(got['replicate_stems']),replay_seconds=got['seconds'],source_design_sha256=digest(ROOT/'SOURCE_DESIGN.json'),stage0_seconds=time.monotonic()-before,checkpoint=clock('stage0_checkpoint')))
    print(json.dumps(dict(stage0='PASS',best_order=best,bpc=scores[best-1],v4_bpc=math.log2(3))),flush=True)

if __name__=='__main__':main()
