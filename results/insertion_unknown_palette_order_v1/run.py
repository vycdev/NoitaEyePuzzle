"""Synthetic-only adjacent-swap recovery of both within-side initial orders."""
from datetime import datetime, timezone
import hashlib, json, os, subprocess
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
CONTROLS=ROOT/'results/insertion_fullcoverage_side_v1/CONTROLS.json'
SELECTIONS=ROOT/'results/insertion_fullcoverage_side_v1/SELECTIONS.json'
SEARCH_SOURCE=ROOT/'results/insertion_support_search_v3/search.cpp'
SEARCH_RUN=ROOT/'results/insertion_support_search_v3/run.py'
EXACT_SOLVER=ROOT/'results/fixed_insertion_exact_v2/solver.py'
CLANG=Path(r'C:/Program Files/LLVM/bin/clang++.exe')
IDS=list(range(6)); M=[20,20,26,26,30,30]; SEEDS=[2026100930+i for i in IDS]
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f: json.dump(obj,f,indent=2);f.write('\n')
def preflight():
    # Deterministic generated tiny event set; independently compare proposed incremental
    # adjacent-swap rank/histogram updates with complete rank recomputation.
    import random
    rng=random.Random(2026100929); N=11; pivot=5
    side={x:(x%2) for x in range(N) if x!=pivot}
    orders=[[x for x in range(N) if x!=pivot and side[x]==q] for q in (0,1)]
    ev=[]
    for q in (0,1):
        labs=[x for x in range(N) if x!=pivot and side[x]==q]
        for _ in range(30):
            emitted=set(); seq=labs[:];rng.shuffle(seq)
            for target in seq[:rng.randrange(1,len(seq)+1)]:
                U=[x for x in labs if x not in emitted]
                ev.append((target,q,U));emitted.add(target)
    def ranks():
        pos={x:i for q in (0,1) for i,x in enumerate(orders[q])}
        return [sum(pos[x]<pos[t] for x in U) if q==0 else 82-sum(pos[x]<pos[t] for x in U) for t,q,U in ev]
    before=ranks(); hist=[before.count(x) for x in range(83)]; checks=0
    for q in (0,1):
        for j in range(len(orders[q])-1):
            a,b=orders[q][j:j+2]; old=ranks(); delta={}
            for i,(t,qq,U) in enumerate(ev):
                if qq==q and t in (a,b) and (b if t==a else a) in U:
                    delta[i]=(1 if t==a else -1)*(1 if q==0 else -1)
            for i,d in delta.items():old[i]+=d
            orders[q][j],orders[q][j+1]=orders[q][j+1],orders[q][j]
            fresh=ranks(); assert old==fresh
            h=[fresh.count(x) for x in range(83)];assert sum(h)==len(ev)
            orders[q][j],orders[q][j+1]=orders[q][j+1],orders[q][j]
            checks+=1
    return {'status':'PASS','generated_tiny_N':N,'generated_events':len(ev),'adjacent_swap_checks':checks,'rank_and_histogram_recomputation_match':True}
def main():
    pins={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in [Path(__file__),OUT/'search.cpp',CONTROLS,SELECTIONS,SEARCH_SOURCE,SEARCH_RUN,EXACT_SOLVER]}
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'allowed_inputs_and_sources_sha256':pins,'menu':{'case_indices':IDS,'N':83,'k':41,'m':M,'seeds':SEEDS,'restarts':8,'proposals_per_restart':100000,'temperature':'6*(1/120)^(step/99999)','move':'uniform random adjacent swap within a single supplied-side label order','objective':'event_count - sum of m largest rank-bin frequencies + 0.01 * occupied rank bins'},'scope':'Fresh synthetic-only method development on six reused positive controls. The supplied side-bit selections are fixed inputs; no planted deck, rank key, or plaintext is passed to the search executable. Inputs are not blinded and calibrations are reused. Failure or capped/nonmatch output is UNKNOWN, never exclusion. No actual, corpus, scratch, ninth, or private input.'})
    save('PREFLIGHT.json',preflight())
    # Access only ciphertext, m, and the separately saved selected bits until all optimizer selections exist.
    controls=json.loads(CONTROLS.read_text(encoding='utf-8')); sels=json.loads(SELECTIONS.read_text(encoding='utf-8'))['selections']; bits_by={x['index']:x['bits'] for x in sels}
    compiler_tmp=OUT/'compiler_tmp'; compiler_tmp.mkdir(exist_ok=True)
    env=dict(os.environ,TEMP=str(compiler_tmp),TMP=str(compiler_tmp))
    cp=subprocess.run([str(CLANG),'-std=c++17','-O2',str(OUT/'search.cpp'),'-o',str(OUT/'search.exe')],capture_output=True,text=True,env=env)
    save('COMPILE.json',{'returncode':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr})
    if cp.returncode: raise RuntimeError('compile failed; preserve attempt')
    save('EXECUTION.json',{'utc':datetime.now(timezone.utc).isoformat(),'pins':pins,'executable_sha256':sha(OUT/'search.exe'),'allowed_read_inputs':['CONTROLS.json[ciphers,index,m]','SELECTIONS.json[selections[index].bits]'],'truth_fields_read_before_selection_saved':False})
    rows=[]
    for ix,m,seed in zip(IDS,M,SEEDS):
        c=controls[ix]; ciphers=c['ciphers']; bits=bits_by[ix]; assert c['m']==m and len(bits)==82 and sum(bits)==41
        pivot=ciphers[0][0]; labels=[x for x in range(83) if x!=pivot]; side={lab:bits[j] for j,lab in enumerate(labels)}
        events=[]
        for cipher in ciphers:
            assert cipher[0]==pivot
            emitted={pivot}
            for target in cipher[1:]:
                if target not in emitted:
                    q=side[target]; U=[x for x in labels if side[x]==q and x not in emitted]
                    events.append((target,q,U))
                    emitted.add(target)
        inp=OUT/f'case_{ix}_input.txt'
        with inp.open('x',encoding='ascii',newline='\n') as f:
            f.write(f'83 41 {m} {len(events)} {pivot}\n')
            for target,q,U in events:f.write(f'{target} {q} {len(U)} '+' '.join(map(str,U))+'\n')
        output=OUT/f'case_{ix}_selection.json'
        cp=subprocess.run([str(OUT/'search.exe'),str(inp),str(seed),str(output),'8'],capture_output=True,text=True)
        if cp.returncode: save(f'case_{ix}_FAILURE.json',{'returncode':cp.returncode,'stdout':cp.stdout,'stderr':cp.stderr});raise RuntimeError(f'optimizer failed {ix}')
        selection=json.loads(output.read_text()); selection['case_index']=ix; selection['seed']=seed; selection['m']=m; selection['event_count']=len(events); selection['input_sha256']=sha(inp); selection['search_output_sha256']=sha(output)
        selection['scope']='Selected side-bit relaxation plus searched within-side orders; full witness replay evaluated after this file was saved.'
        # Save selection separately first, then and only then inspect planted truth fields.
        save(f'case_{ix}_selection_frozen.json',selection)
        # Literal replay from searched postfirst order. Right vector is outer-to-inner, so reverse for physical deck order.
        left=selection['left_order']; right=selection['right_outer_to_inner_order']; post=left+[pivot]+list(reversed(right))
        ranks=[]; first_event_ranks=[]
        for cipher in ciphers:
            deck=post[:]; emitted={pivot}
            for ti,target in enumerate(cipher):
                r=deck.index(target); ranks.append(r)
                if ti>0 and target not in emitted:first_event_ranks.append(r);emitted.add(target)
                card=deck.pop(r);deck.insert(41,card);assert card==target
        literal_hist=[first_event_ranks.count(r) for r in range(83)]
        assert literal_hist==selection['rank_histogram'], 'incremental optimizer histogram disagrees with literal replay'
        used=sorted(set(ranks)); support=len(used); first_rank=used[0] if len(set(first_event_ranks))<=m else used[0]
        initial=post[:]; initial.remove(pivot); initial.insert(first_rank,pivot)
        # Re-encode literal rank sequence and ensure it reproduces every output ciphertext.
        encoded=[]; rankseq=[]
        for cipher in ciphers:
            replaydeck=initial[:]; out=[]
            for target in cipher:
                r=replaydeck.index(target); rankseq.append(r); card=replaydeck.pop(r);replaydeck.insert(41,card);out.append(card)
            encoded.append(out)
        assert encoded==ciphers
        record={'case_index':ix,'m':m,'event_count':len(events),'optimized_objective':selection['objective'],'support':support,'selected_rank_histogram':{str(r):ranks.count(r) for r in used},'initial_first_output_rank_used':first_rank,'postfirst_deck':post,'candidate_initial_deck':initial,'literal_cipher_replay_matches':True,'rank_sequence_length':len(rankseq),'no_plaintext_claim':'anonymous occurrence-by-occurrence rank sequence only'}
        # Truth access strictly follows frozen selection output.
        truth=controls[ix]['deck']; truthkey=controls[ix]['key']; truepivot=ciphers[0][0]
        # Truth side/order comparison using the post-first physical orientation after pivot move.
        truth_post=truth[:]; truth_first=truthkey['A']; pivot_out=truth_post[truth_first]; truth_post.pop(truth_first);truth_post.insert(41,pivot_out)
        true_left=[x for x in truth_post[:41]]; true_right_outer=list(reversed(truth_post[42:]))
        mirror_left=list(reversed(true_left)); mirror_right=list(reversed(true_right_outer))
        # Report best total label agreement between each searched side order and truth, allowing global mirror.
        agree=sum(a==b for a,b in zip(left,true_left))+sum(a==b for a,b in zip(right,true_right_outer))
        mirror=sum(a==b for a,b in zip(left,mirror_left))+sum(a==b for a,b in zip(right,mirror_right))
        record.update({'order_agreement_up_to_global_mirror':max(agree,mirror),'max_order_agreement_labels':82,'truth_access_after_selection_saved':True,'calibration_disclosure':'positive controls reused from existing generated source; side-bit selections and search objective are reused calibration, not blinded data'})
        record['truth_support']=len(set(truthkey.values()))
        rows.append(record); print(json.dumps(record),flush=True)
    save('RESULT.json',{'status':'COMPLETED_SYNTHETIC_ONLY','cases':rows,'decision':'Report complete postfirst-order deck witnesses with literal ciphertext replay. This does not recover Noita-language plaintext and is not evidence of performance on actual inputs.'})
if __name__=='__main__': main()
