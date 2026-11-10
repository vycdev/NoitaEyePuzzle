"""One frozen public Eye geometry measurement, conditional on detector power."""
from el1287_common import *
def branch_extension(ct,links,br):
    base=br['source_equalities']+br['background']
    lookup={tuple(c):i for i,group in enumerate(partition(L,base)) for c in group}
    # Independent chart closure, not a key fit. This is necessary-only.
    baseline=independent(ct,[],base,detail=True);assert baseline['survives']
    out=[];allnew=set()
    for li,q in enumerate(links):
        ws=link_windows([q]);added=set();known=set();total=set()
        for w in ws:
            for k in range(w['n']):
                a=(w['i'],w['s']+k);b=(w['j'],w['t']+k)
                if lookup[a]!=lookup[b]:added.add((a,b))
            for r in baseline['runs']:
                if (r['i'],r['j'],r['t']-r['s'])==(w['i'],w['j'],w['t']-w['s']) and r['s']<=w['s']<=r['s']+r['n']:
                    for x,y in r['arrows']:known.add((w['i'],w['j'],w['s'],w['t'],x,y))
            for x,y in arrows(ct,w).items():total.add((w['i'],w['j'],w['s'],w['t'],x,y))
        compatible=independent(ct,ws,base)['survives']
        overlap=any((w['i'],w['j'],w['t']-w['s'])==(v['i'],v['j'],v['t']-v['s']) and max(w['s'],v['s'])<min(w['s']+w['n'],v['s']+v['n']) for w in ws for v in br['original_windows'])
        relation='conflict' if not compatible else 'already_implied' if not added else 'extends' if overlap else 'new'
        new=sorted(total-known)
        if compatible:allnew.update(new)
        out.append(dict(link_id=li,relation=relation,compatible=compatible,new_equality_cells=len(added),new_state_qualified_arrows=[list(z) for z in new],new_arrow_count=len(new),windows=ws,guard='selected_source_branch AND optional_link_flag; detection does not authenticate a copy',conflicting_branch_forbids_this_optional_link=not compatible))
    return dict(links=out,new_arrows=len(allnew),new_arrow_definition='Distinct (left body,right body,left state,right state,source glyph,target glyph) DIRECT arrows absent from the existing branch chart closure at that state. Compatible individual optional links only; not a jointly certified extension.',jointly_assertable=False)
def run():
    clock('stage3_before')
    stage2=read(R/'STAGE2.json');assert stage2['primary_powered'],'STOP_UNPOWERED'
    p=read(R/'PROTOCOL.json')
    for z in p['code']:assert pin(ROOT/z['path'])==z,'FROZEN_CODE_CHANGED'
    # First and only Eye input read in this task. All-nine previous facts were
    # already exposed; this is a calibrated geometry question, not a holdout.
    path=ROOT/'data/derived/messages.json';raw=read(path)['messages']
    ct=[raw[k]['values'][1:] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]
    assert list(map(len,ct))==L
    dump('EYE_INPUT',dict(input=pin(path),previously_exposed='All nine geometry, S3/U branches and1286 direct agreements7/12,10/27 were known before freeze.',new_measurement='Frozen edit-linked run detector counts only; no text or names or key fitting.'))
    cs=candidates(ct);base=discover(ct);arms={};detailed={}
    selections=read(ROOT/'results/editcells_1267_20261110/REPAIRED_CONTRACT.json')['selections']
    for arm,setting in p['settings'].items():
        ls=scored(cs,**setting);met,bits=metrics(ct,base,ls)
        descriptions=[]
        for q in ls:
            a,b=link_windows([q]);f=arrows(ct,a);g=arrows(ct,b);d,domains,targets=drift(f,g)
            descriptions.append(dict(**q,message_pair=[NAMES[q['i']],NAMES[q['j']]],left_offsets=[a['s'],a['t']],right_offsets=[b['s'],b['t']],left_length=a['n'],right_length=b['n'],new_direct_arrows=[[x,y] for x,y in sorted(g.items())],disagreement_cards=domains,disagreement_targets=targets,minimum_completion_support=d))
        arms[arm]=dict(metrics=met,links=descriptions,wrong_offset_links=len(scored(wrong_offset(cs),**setting)))
        detailed[arm]=ls
    refs=read(G/'FRESH_INDEX.json');comparisons=[]
    for arm in ('2','4'):
        for lang in ('en','fi'):
            rr=[z['arms'][arm] for z in refs if z['phase']=='reference' and z['language']==lang]
            for stat in ('links','linked_direct_arrows'):
                obs=arms[arm]['metrics'][stat];vals=[z[stat] for z in rr]
                comparisons.append(dict(arm=arm,language=lang,statistic=stat,eye=obs,reference_spread=spread(vals),upper_plusone=(1+sum(v>=obs for v in vals))/(len(vals)+1),lower_plusone=(1+sum(v<=obs for v in vals))/(len(vals)+1),interpretation='Conditional finite-prior placement; primary count inferential only for primary arm; no width ceiling.'))
    nullrows=[]
    for i in range(200):
        if i%10==0:clock('stage3_nulls_before',completed=i)
        nc=null_shuffle(ct,1287400000000+i);ns=candidates(nc)
        nullrows.append({arm:dict(links=len(scored(ns,**setting))) for arm,setting in p['settings'].items()})
    contract=dict(version='el1287-v1',optional=True,necessary_only=True,protocol=pin(R/'PROTOCOL.json'),coordinates='Body0..8 in E1,W1,E2,W2,E3,W3,E4,W4,E5; position0=original c1. State offset refers to before emission at that position.',primary_arm='2',branches={tag:branch_extension(ct,detailed['2'],br) for tag,br in selections.items()},rule='Choose ONE source branch. Every accepted link is a separate optional literal-copy hypothesis for its two intervals; gaps impose no named plaintext. Forbid a locally conflicting link under that branch. Compatible individual links have NOT been certified jointly; recompute source/chart closure for every jointly selected extension. No forced plaintext, move-width cut or Eye recovery permission.')
    dump('LINKED_CONTRACT',contract)
    _,bits=metrics(ct,base,detailed['2']);agreement_test={}
    for target in (12,27):
        powered=stage2['agreement_powered'][str(target)]
        value=sum(random.Random(1287500000000+target).sample(bits,target))/target if len(bits)>=target else None
        placement=[]
        for lang in ('en','fi'):
            values=[z['arms']['2']['samples'][str(target)] for z in refs if z['phase']=='reference' and z['language']==lang]
            values=[v for v in values if v is not None]
            upper=(1+sum(v>=value for v in values))/(len(values)+1) if value is not None and values else None
            placement.append(dict(language=lang,valid_references=len(values),upper_plusone=upper,bonferroni4=min(1,4*upper) if upper is not None else None))
        excess=powered and value is not None and all(v['bonferroni4']<.05 for v in placement)
        agreement_test[str(target)]=dict(powered=powered,available_cards=len(bits),sample=value,placement=placement,verdict='No verdict: unpowered.' if not powered else 'No verdict: insufficient Eye cards.' if value is None else 'Conditional small-drift agreement excess.' if excess else 'No calibrated small-drift agreement excess.',U_faithful_source_power=False)
    dump('STAGE3',dict(status='COMPLETE',arms=arms,comparisons=comparisons,shuffle_packets=200,shuffle_counts=nullrows,shuffle_summary={arm:dict(spread=spread([z[arm]['links'] for z in nullrows]),upper_plusone=(1+sum(z[arm]['links']>=arms[arm]['metrics']['links'] for z in nullrows))/201) for arm in ('2','4')},agreement_test=agreement_test,new_arrows={tag:br['new_arrows'] for tag,br in contract['branches'].items()}))
    clock('stage3_checkpoint',eye_links={a:v['metrics']['links'] for a,v in arms.items()},new_arrows={tag:br['new_arrows'] for tag,br in contract['branches'].items()})
if __name__=='__main__':run()
