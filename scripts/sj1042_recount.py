"""Independent scalar decisions and streaming counts from sealed score rows."""
from sj1042_common import *
def scalar(row,rule):
    c=rule['contrast'][str(row['length'])]
    z=[(v-m)/s for v,m,s in zip(row['features'],c['mean'],c['scale'])]
    if rule['family']=='long_only':z=z[:8]
    elif rule['family']=='long_interactions':z=z+[z[i]*z[j] for i in range(8) for j in range(i,8)]
    assert len(z)==len(rule['weights'])
    return math.fsum(v*w for v,w in zip(z,rule['weights']))+rule['intercept']
def decision(value,threshold,rank,closed):
    return closed>=8 and value is not None and value>=threshold and rank<=3/65
def main():
    clock('closeout_independent_recount_begin');checks=[];scorechecks=0;maxerr=0.;boundary=0
    for phase in ['pilot','reference']:
        for A in [27,30]:
            seal=read(R/f'{phase.upper()}_A{A}_INPUT_SEAL1042.json');p=Path(seal['packet']['path']);assert sha(p)==seal['packet']['sha256']
            rows=[json.loads(l) for l in p.open()];counter=collections.Counter((r['kind'],r['length']) for r in rows)
            assert len(rows)==768 and len({r['id'] for r in rows})==768 and set(counter.values())=={32}
            assert all(len(r['text'])==r['length'] and set(r['text'])<=set(ABC[A]) for r in rows)
            checks.append(dict(phase=phase,A=A,rows=len(rows),classes=len(counter),status='PASS'))
    legacy=read(R/'V3_ANATOMY1042.json');tables={(r['A'],r['length'],r['kind']):(r['accepted'],r['n']) for r in legacy['summaries']}
    base={27:(-2007.5453470565105,2076.646370214399,-2.5039815487179156,.07380952380952381,.6561797752808989),30:(-1987.1203090223626,1860.125972130717,-2.5761521789367476,.13333333333333333,.6909090909090909)}
    legacy_counts=collections.defaultdict(lambda:[0,0])
    for A in [27,30]:
        p=G/f'v3_A{A}_scores.jsonl';assert sha(p)==next(x['sha256'] for x in legacy['score_seals'] if x['path']==str(p))
        for r in map(json.loads,p.open()):
            f=r['v3'];b=base[A];ok=f['character']>=b[0] and f['word_cost']<=b[1] and f['llr']>=b[2] and f['repeat']<=b[3] and f['ascending']<=b[4]
            assert ok==f['accepted'];key=(A,r['length'],r['kind']);legacy_counts[key][0]+=ok;legacy_counts[key][1]+=1;scorechecks+=1
    assert {k:tuple(v) for k,v in legacy_counts.items()}==tables
    selected_counts={};pilot_rows=0
    for A in [27,30]:
        f=read(R/f'FREEZE_A{A}_1042.json');rule=f['rule'];meta=read(R/f'PILOT_A{A}_1042.json');seal=read(R/f'PILOT_A{A}_OUTPUT_SEAL1042.json')
        assert sha(seal['scores']['path'])==seal['scores']['sha256'] and sha(R/f'FREEZE_A{A}_1042.json')==seal['freeze']['sha256']
        inp={r['id']:r for r in map(json.loads,Path(meta['pilot_features']['path']).open())};counter=collections.defaultdict(lambda:[0,0])
        for r in map(json.loads,Path(seal['scores']['path']).open()):
            x=inp[r['id']];value=scalar(x,rule);err=abs(value-r['score']);assert err<1e-8;maxerr=max(maxerr,err)
            c=rule['contrast'][str(r['length'])];rank=(1+sum(v>=r['score'] for v in c['reference_decoder_scores']))/(len(c['reference_decoder_scores'])+1)
            assert rank==r['decoder_salad_tail_rank'];ok=decision(r['score'],rule['thresholds'][str(r['length'])],rank,x['closed_tokens'])
            assert ok==r['accepted'];boundary+=abs(value-rule['thresholds'][str(r['length'])])<1e-8
            counter[(r['length'],r['kind'])][0]+=ok;counter[(r['length'],r['kind'])][1]+=1;scorechecks+=1;pilot_rows+=1
        expected={(r['length'],r['kind']):(r['accepted'],r['n']) for r in meta['summaries']};assert {k:tuple(v) for k,v in counter.items()}==expected
        selected_counts[str(A)]=[dict(length=N,kind=k,accepted=v[0],n=v[1]) for (N,k),v in sorted(counter.items())]
        for g in meta['grid']:
            counts=g['pilot1027'];passed=counts['P']>=30 and all(counts[k]<=1 for k in ['S1','S2','S3','S4','S5','S6']);assert passed==g['passes']
        assert not any(g['passes'] for g in meta['grid']) and not f['pilot_pass']
        h=read(R/f'HELDOUT_A{A}_1042.json');assert h['heldout_judge_scores']==0 and h['heldout_samples_generated']==0
        for p in f['code']+[f['model']]:assert sha(p['path'])==p['sha256']
    retained=read(R/'RETAINED1042.json');assert not any(retained['adoption_eligible'].values());full=[]
    p=Path(retained['complete_scores']['path']);assert sha(p)==retained['complete_scores']['sha256']
    for r in map(json.loads,p.open()):
        rule=read(R/f'FREEZE_A{r["A"]}_1042.json')['rule'];N=r['reference_length'];row=dict(length=N,features=r['features']);v=scalar(row,rule);err=abs(v-r['contrast_score']);assert err<1e-8;maxerr=max(maxerr,err)
        assert r['accepted'] is None and r['null_clause_pass'] is None and not r['certification_eligible'];full.append(r);scorechecks+=1
    disagree=[r['id'] for r in full if r['expected_readable']!=r['diagnostic_acceptance']];assert disagree==[r['id'] for r in retained['disagreements']]
    p=Path(retained['beam_scores']['path']);assert sha(p)==retained['beam_scores']['sha256'];beam=collections.defaultdict(lambda:[0,0]);beam_rows=0
    for r in map(json.loads,p.open()):
        ok=decision(r['contrast_score'],r['threshold'],r['decoder_salad_tail_rank'],r['closed_tokens']);assert ok==r['diagnostic_acceptance'] and not r['certification_eligible']
        step,name,seq=r['id'].split(':');key=(int(step),name);beam[key][0]+=1;beam[key][1]+=ok;assert int(seq)==beam[key][0];beam_rows+=1;scorechecks+=1
    for group in retained['beam_groups']:assert beam[(group['step'],group['name'])]==[group['frontier_codes'],group['diagnostic_accepted']]
    preserved=[]
    for row in read(R/'PINS1042.json')['files']:
        if row.get('missing'):continue
        ok=sha(row['path'])==row['sha256'];preserved.append(dict(path=row['path'],unchanged=ok));assert ok
    write(R/'RECOUNT1042.json',dict(status='PASS',input_checks=checks,legacy_decisions=1536,pilot_decisions=pilot_rows,
       retained_complete_decisions=len(full),retained_beam_decisions=beam_rows,total_decisions=scorechecks,
       maximum_independent_scalar_score_error=maxerr,threshold_boundary_rows=boundary,
       boundary_policy='Independent scalar score agrees within1e-8. Decisions use the sealed Float64 score at exact frozen thresholds; rounding is not a reason to regrade a boundary row.',
       selected_counts=selected_counts,complete_disagreements=disagree,preserved=preserved,
       heldout_scores=0,new_rule_fits=0))
    clock('closeout_independent_recount_complete',decisions=scorechecks)
if __name__=='__main__':main()
