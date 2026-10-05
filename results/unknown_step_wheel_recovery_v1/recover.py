import json, math, random, time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent
M=83
RESTARTS=2
SWAPS_PER_RESTART=30000
OPTIMIZER_SEED=314159265
T_START=4.0
T_END=0.2


def edge_weights(streams):
    counts=Counter((u,v) for body in streams for u,v in zip(body,body[1:]))
    return list(counts.items())


def objective(hist,k,total):
    return total-sum(sorted(hist[1:],reverse=True)[:k])


def fit(streams,k):
    """Swap annealer. Inputs are training streams and fixed k only."""
    weights=edge_weights(streams)
    total=sum(c for _,c in weights)
    incident=[[] for _ in range(M)]
    for i,((u,v),_) in enumerate(weights):
        incident[u].append(i);incident[v].append(i)
    rng=random.Random(OPTIMIZER_SEED)
    best_score=total;best_x=None;best_initial=None;accepted=0;proposed=0
    for restart in range(RESTARTS):
        x=list(range(M));rng.shuffle(x)
        hist=[0]*M
        for (u,v),count in weights:hist[(x[v]-x[u])%M]+=count
        score=objective(hist,k,total)
        initial=score
        if best_initial is None or initial<best_initial:best_initial=initial
        if score<best_score:best_score=score;best_x=x.copy()
        for step in range(SWAPS_PER_RESTART):
            fraction=step/max(1,SWAPS_PER_RESTART-1)
            temp=T_START*((T_END/T_START)**fraction)
            a=rng.randrange(M);b=rng.randrange(M-1)
            if b>=a:b+=1
            affected=set(incident[a]);affected.update(incident[b])
            cand=hist.copy()
            xa,xb=x[a],x[b]
            for idx in affected:
                (u,v),count=weights[idx]
                old=(x[v]-x[u])%M
                xu=xb if u==a else xa if u==b else x[u]
                xv=xb if v==a else xa if v==b else x[v]
                new=(xv-xu)%M
                if old!=new:cand[old]-=count;cand[new]+=count
            new_score=objective(cand,k,total)
            proposed+=1
            delta=new_score-score
            if delta<=0 or rng.random()<math.exp(-delta/temp):
                x[a],x[b]=xb,xa;hist=cand;score=new_score;accepted+=1
                if score<best_score:best_score=score;best_x=x.copy()
    return {'key':best_x,'training_uncovered':best_score,'best_random_start_uncovered':best_initial,'accepted_swaps':accepted,'proposed_swaps':proposed,'fixed_restart_count':RESTARTS,'fixed_swaps_per_restart':SWAPS_PER_RESTART}


def cyclic_interval(q,m=83):
    if len(q)==m:return True
    return any(all((a+j)%m in q for j in range(len(q))) and len(q)==sum((a+j)%m in q for j in range(len(q))) for a in range(m))


def draw_plant(seed):
    rng=random.Random(seed)
    x=list(range(M));rng.shuffle(x)
    q=set(rng.sample(range(1,M),27))
    assert len(q)==27 and not cyclic_interval(q)
    at={coord:label for label,coord in enumerate(x)}
    lengths=[115,115]+[114]*6
    training=[]
    for length in lengths:
        coord=rng.randrange(M);body=[at[coord]]
        for _ in range(length-1):coord=(coord+rng.choice(tuple(sorted(q))))%M;body.append(at[coord])
        training.append(body)
    # A separate stream with an independent body start. It is not passed to fit.
    coord=rng.randrange(M);withheld=[at[coord]]
    for _ in range(113):coord=(coord+rng.choice(tuple(sorted(q))))%M;withheld.append(at[coord])
    return {'seed':seed,'planted_x':x,'planted_Q':sorted(q),'training_streams':training,'withheld_stream':withheld,'event_count':sum(map(len,training)),'training_edge_events':sum(len(b)-1 for b in training)}


def affine_equivalent(candidate,planted):
    for alpha in range(1,M):
        beta=(candidate[0]-alpha*planted[0])%M
        if all(candidate[c]==(alpha*planted[c]+beta)%M for c in range(M)):
            return {'equivalent':True,'alpha':alpha,'beta':beta}
    return {'equivalent':False,'alpha':None,'beta':None}


def learned_steps(candidate,streams,k):
    hist=[0]*M
    for body in streams:
        for u,v in zip(body,body[1:]):hist[(candidate[v]-candidate[u])%M]+=1
    return set(sorted(range(1,M),key=lambda d:(-hist[d],d))[:k])


def edge_coverage(key,steps,streams):
    edges=[(u,v) for body in streams for u,v in zip(body,body[1:])]
    passed=sum((key[v]-key[u])%M in steps for u,v in edges)
    return {'covered':passed,'total':len(edges),'fraction':passed/len(edges) if edges else 1.0}


def main():
    t0=time.monotonic();summaries=[];optimizer_inputs=[];truth=[]
    for case_seed in (2026100517,2026100529):
        plant=draw_plant(case_seed)
        train=[list(b) for b in plant['training_streams']]
        # This is the only fit call: exactly the eight public training streams and k.
        fitted=fit(train,27)
        key=fitted.pop('key')
        steps=learned_steps(key,train,27)
        held=edge_coverage(key,steps,[plant['withheld_stream']])
        truth_key=affine_equivalent(key,plant['planted_x'])
        planted_train=edge_coverage(plant['planted_x'],set(plant['planted_Q']),train)
        planted_hold=edge_coverage(plant['planted_x'],set(plant['planted_Q']),[plant['withheld_stream']])
        summaries.append({'seed':case_seed,'body_count':8,'event_count':plant['event_count'],'training_edge_events':plant['training_edge_events'],'Q_size':27,'Q_noninterval':True,'optimizer_training_uncovered':fitted['training_uncovered'],'optimizer_best_initial_uncovered':fitted['best_random_start_uncovered'],'affine_equivalent_key_recovered':truth_key,'learned_key_holdout_step_coverage':held,'planted_control_training_coverage':planted_train,'planted_control_withheld_coverage':planted_hold,'optimizer_budget':{k:fitted[k] for k in ('accepted_swaps','proposed_swaps','fixed_restart_count','fixed_swaps_per_restart')}})
        optimizer_inputs.append({'seed_label':case_seed,'k':27,'training_streams':train})
        truth.append({'seed':case_seed,'planted_x':plant['planted_x'],'planted_Q':plant['planted_Q'],'withheld_stream':plant['withheld_stream']})
    result={'status':'COMPLETED_SYNTHETIC_CALIBRATION','scope':'synthetic only; optimizer fit receives eight training bodies and k=27; planted x/Q and withheld stream are used only after fit for evaluation','optimizer_interface':'fit(streams,k)','optimizer_constants':{'restarts':RESTARTS,'swaps_per_restart':SWAPS_PER_RESTART,'seed':OPTIMIZER_SEED,'temperature_start':T_START,'temperature_end':T_END},'cases':summaries,'elapsed_seconds':round(time.monotonic()-t0,3),'interpretation':'A failure to recover is heuristic UNKNOWN; it does not exclude the arbitrary-Q model.'}
    (HERE/'optimizer_inputs.json').write_text(json.dumps(optimizer_inputs,indent=2)+'\n',encoding='utf-8')
    (HERE/'truth_and_withheld.json').write_text(json.dumps(truth,indent=2)+'\n',encoding='utf-8')
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()

